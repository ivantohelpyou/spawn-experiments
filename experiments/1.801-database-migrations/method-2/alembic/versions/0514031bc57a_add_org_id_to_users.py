"""add_org_id_to_users

Migration 2 of 3: Add Multi-Tenancy to Users Table

This migration adds organization membership to users, transforming the
single-tenant blog system into a multi-tenant system. This is the most
complex migration due to:
1. Need to preserve all existing user data
2. SQLite's limited ALTER TABLE support requiring table recreation
3. Changing unique constraints from global to org-scoped

Strategy: Add nullable column → Create default org → Populate data →
          Make non-nullable → Add constraints (safe sequencing)

Revision ID: 0514031bc57a
Revises: 0eecc916ec87
Create Date: 2025-10-29 22:56:21.563286

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import text


# revision identifiers, used by Alembic.
revision: str = '0514031bc57a'
down_revision: Union[str, None] = '0eecc916ec87'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Add organization membership to users with data preservation.

    This migration transforms users from globally unique to org-scoped unique.
    Each user belongs to exactly one organization, and usernames are unique
    within that organization (but can be duplicated across organizations).

    Changes:
        1. Add org_id column (nullable initially)
        2. Create default organization for existing users
        3. Populate org_id for all existing users
        4. Make org_id non-nullable
        5. Add foreign key constraint to organizations
        6. Change username uniqueness from global to org-scoped
        7. Add index on org_id for query performance

    Data Safety Measures:
        - Column added as nullable first (existing rows have NULL initially)
        - Default organization created before assignment
        - All users assigned to default org (no data loss)
        - Validation check ensures no NULL org_id before making non-nullable
        - Uses batch operations for SQLite compatibility

    SQLite Workarounds:
        - Uses batch_alter_table with recreate='always' to handle:
            * Making column non-nullable (ALTER COLUMN not supported)
            * Adding foreign key to existing column
            * Changing unique constraints
        - Alembic handles table recreation automatically
    """

    # ========================================================================
    # STEP 1: Add nullable org_id column to users
    # ========================================================================
    # We add it as nullable first because existing users don't have an org yet
    # This is the safe way: add nullable → populate → make non-nullable
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('org_id', sa.Integer(), nullable=True)
        )

    # ========================================================================
    # STEP 2: Create default organization for existing users
    # ========================================================================
    # All existing users will be assigned to this organization
    # This preserves the current single-tenant behavior
    op.execute(
        text("""
            INSERT INTO organizations (name, slug, created_at, updated_at)
            VALUES ('Default Organization', 'default', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """)
    )

    # ========================================================================
    # STEP 3: Populate org_id for all existing users
    # ========================================================================
    # Assign all existing users to the default organization
    # This ensures no user has NULL org_id before we make it non-nullable
    op.execute(
        text("""
            UPDATE users
            SET org_id = (SELECT id FROM organizations WHERE slug = 'default')
            WHERE org_id IS NULL
        """)
    )

    # ========================================================================
    # STEP 4: Validation check - ensure no NULL org_id values remain
    # ========================================================================
    # Safety check before making column non-nullable
    # If this fails, it means data migration didn't work correctly
    conn = op.get_bind()
    result = conn.execute(text("SELECT COUNT(*) FROM users WHERE org_id IS NULL"))
    null_count = result.scalar()
    if null_count > 0:
        raise Exception(
            f"Data integrity error: {null_count} users still have NULL org_id. "
            "Cannot proceed with making org_id non-nullable."
        )

    # ========================================================================
    # STEP 5: Make org_id non-nullable and add constraints
    # ========================================================================
    # SQLite doesn't support ALTER COLUMN, so we use batch operations
    # which recreate the table with the new schema
    #
    # This single batch operation:
    # 1. Makes org_id non-nullable
    # 2. Adds foreign key to organizations
    # 3. Drops old global username constraint
    # 4. Adds new org-scoped username constraint
    with op.batch_alter_table('users', schema=None, recreate='always') as batch_op:
        # Make org_id non-nullable (now safe because all rows have values)
        batch_op.alter_column(
            'org_id',
            existing_type=sa.Integer(),
            nullable=False
        )

        # Add foreign key constraint to organizations table
        # This enforces referential integrity: users must belong to valid orgs
        batch_op.create_foreign_key(
            'fk_users_org_id',
            'organizations',
            ['org_id'],
            ['id'],
            ondelete='RESTRICT'  # Cannot delete org if it has users
        )

        # Drop the old global username unique constraint
        # Username was globally unique in single-tenant system
        batch_op.drop_constraint('users_username_key', type_='unique')

        # Add new org-scoped username unique constraint
        # Allows same username in different orgs (multi-tenant isolation)
        batch_op.create_unique_constraint(
            'uq_users_org_username',
            ['org_id', 'username']
        )

    # ========================================================================
    # STEP 6: Create index on org_id for query performance
    # ========================================================================
    # Common query pattern: "Get all users in organization X"
    # This index makes that query fast
    op.create_index(
        'ix_users_org_id',
        'users',
        ['org_id'],
        unique=False
    )


def downgrade() -> None:
    """
    Remove organization membership from users, restoring single-tenant schema.

    This reverses all changes from the upgrade, restoring the original schema
    where usernames are globally unique and there's no organization concept.

    Changes:
        1. Drop org_id index
        2. Remove org-scoped username constraint
        3. Restore global username constraint
        4. Drop foreign key to organizations
        5. Remove org_id column
        6. Delete default organization (if no other migrations depend on it)

    Data Preservation:
        - All user profile data preserved (username, email, etc.)
        - Only organizational association is removed
        - If username conflicts exist across orgs, downgrade will fail
          (this is expected - data must be cleaned up first)

    Warning:
        If multiple organizations exist with duplicate usernames,
        this downgrade will fail due to unique constraint violation.
        You must resolve conflicts first by renaming or deleting users.
    """

    # ========================================================================
    # STEP 1: Drop the org_id index
    # ========================================================================
    op.drop_index('ix_users_org_id', table_name='users')

    # ========================================================================
    # STEP 2: Restore original schema without org_id
    # ========================================================================
    # Use batch operations to:
    # 1. Remove org-scoped username constraint
    # 2. Restore global username constraint
    # 3. Drop foreign key
    # 4. Remove org_id column
    with op.batch_alter_table('users', schema=None, recreate='always') as batch_op:
        # Remove the org-scoped username constraint
        batch_op.drop_constraint('uq_users_org_username', type_='unique')

        # Restore global username uniqueness
        # This will FAIL if duplicate usernames exist across orgs
        # That's intentional - data must be cleaned up first
        batch_op.create_unique_constraint(
            'users_username_key',
            ['username']
        )

        # Drop the foreign key to organizations
        batch_op.drop_constraint('fk_users_org_id', type_='foreignkey')

        # Remove the org_id column
        batch_op.drop_column('org_id')

    # ========================================================================
    # STEP 3: Delete the default organization
    # ========================================================================
    # Only safe if no other tables reference it (Migrations 2 and 3 must be
    # downgraded first)
    #
    # Note: We don't check for other organizations because downgrading
    # Migration 2 implies you're rolling back to single-tenant mode
    op.execute(
        text("DELETE FROM organizations WHERE slug = 'default'")
    )

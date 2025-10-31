"""add_org_id_to_users

Revision ID: ad294af1af82
Revises: 5f1cf03c9f5e
Create Date: 2025-10-29 22:56:14.065001

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ad294af1af82'
down_revision: Union[str, None] = '5f1cf03c9f5e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Add org_id to users table and migrate existing users to default organization.

    Strategy for SQLite compatibility:
    1. Add org_id column as nullable
    2. Create default organization
    3. Populate org_id for existing users
    4. Add foreign key constraint using batch mode
    5. Change unique constraint from username to (org_id, username)
    """
    # Step 1: Add org_id column (nullable initially)
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('org_id', sa.Integer(), nullable=True))

    # Step 2: Create default organization for existing users
    op.execute(
        """
        INSERT INTO organizations (name, slug, created_at, updated_at)
        VALUES ('Default Organization', 'default', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """
    )

    # Step 3: Update existing users to belong to default organization
    op.execute(
        """
        UPDATE users
        SET org_id = (SELECT id FROM organizations WHERE slug = 'default')
        WHERE org_id IS NULL
        """
    )

    # Step 4: Use batch mode to recreate table with proper constraints (SQLite limitation)
    # This handles: making org_id NOT NULL, adding FK, changing unique constraint
    # Note: batch_alter_table recreates the table, so we need to redefine all unique constraints
    with op.batch_alter_table('users', schema=None, recreate='always') as batch_op:
        # Make org_id non-nullable
        batch_op.alter_column('org_id', nullable=False)

        # Add foreign key constraint to organizations
        batch_op.create_foreign_key('fk_users_org_id', 'organizations', ['org_id'], ['id'])

        # In batch recreate mode, we redefine constraints instead of dropping
        # Create new org-scoped username unique constraint (replaces old global one)
        batch_op.create_unique_constraint('uq_users_org_username', ['org_id', 'username'])

        # Keep email unique globally
        batch_op.create_unique_constraint('uq_users_email', ['email'])


def downgrade() -> None:
    """
    Remove org_id from users table and restore global username uniqueness.

    Reverses the multi-tenancy changes to users table.
    """
    with op.batch_alter_table('users', schema=None, recreate='always') as batch_op:
        # Drop org_id column
        batch_op.drop_column('org_id')

        # Restore original unique constraints
        batch_op.create_unique_constraint('uq_users_username', ['username'])
        batch_op.create_unique_constraint('uq_users_email', ['email'])

    # Delete default organization
    op.execute("DELETE FROM organizations WHERE slug = 'default'")

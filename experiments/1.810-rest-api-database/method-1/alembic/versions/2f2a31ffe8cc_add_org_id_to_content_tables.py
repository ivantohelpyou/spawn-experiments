"""add_org_id_to_content_tables

Revision ID: 2f2a31ffe8cc
Revises: ad294af1af82
Create Date: 2025-10-29 22:56:49.741964

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2f2a31ffe8cc'
down_revision: Union[str, None] = 'ad294af1af82'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Add org_id to posts, comments, and tags tables for complete multi-tenancy.

    Strategy:
    1. Add org_id columns (nullable initially)
    2. Populate org_id from related tables (posts from users, comments from posts, tags from default org)
    3. Make org_id NOT NULL and add foreign key constraints
    4. Change unique constraints to be org-scoped (posts.slug, tags.slug)
    """

    # =========================================================================
    # POSTS TABLE
    # =========================================================================

    # Step 1: Add org_id column (nullable initially)
    with op.batch_alter_table('posts', schema=None) as batch_op:
        batch_op.add_column(sa.Column('org_id', sa.Integer(), nullable=True))

    # Step 2: Populate org_id from author's organization
    op.execute(
        """
        UPDATE posts
        SET org_id = (SELECT org_id FROM users WHERE users.id = posts.author_id)
        WHERE org_id IS NULL
        """
    )

    # Step 3: Make org_id NOT NULL, add FK, change unique constraint
    with op.batch_alter_table('posts', schema=None, recreate='always') as batch_op:
        # Make org_id non-nullable
        batch_op.alter_column('org_id', nullable=False)

        # Add foreign key constraint to organizations
        batch_op.create_foreign_key('fk_posts_org_id', 'organizations', ['org_id'], ['id'])

        # Create new org-scoped slug unique constraint (replaces old global one)
        batch_op.create_unique_constraint('uq_posts_org_slug', ['org_id', 'slug'])

    # =========================================================================
    # COMMENTS TABLE
    # =========================================================================

    # Step 1: Add org_id column (nullable initially)
    with op.batch_alter_table('comments', schema=None) as batch_op:
        batch_op.add_column(sa.Column('org_id', sa.Integer(), nullable=True))

    # Step 2: Populate org_id from post's organization
    op.execute(
        """
        UPDATE comments
        SET org_id = (SELECT org_id FROM posts WHERE posts.id = comments.post_id)
        WHERE org_id IS NULL
        """
    )

    # Step 3: Make org_id NOT NULL and add FK
    with op.batch_alter_table('comments', schema=None, recreate='always') as batch_op:
        # Make org_id non-nullable
        batch_op.alter_column('org_id', nullable=False)

        # Add foreign key constraint to organizations
        batch_op.create_foreign_key('fk_comments_org_id', 'organizations', ['org_id'], ['id'])

    # =========================================================================
    # TAGS TABLE
    # =========================================================================

    # Step 1: Add org_id column (nullable initially)
    with op.batch_alter_table('tags', schema=None) as batch_op:
        batch_op.add_column(sa.Column('org_id', sa.Integer(), nullable=True))

    # Step 2: Populate org_id - assign to default organization
    op.execute(
        """
        UPDATE tags
        SET org_id = (SELECT id FROM organizations WHERE slug = 'default')
        WHERE org_id IS NULL
        """
    )

    # Step 3: Make org_id NOT NULL, add FK, change unique constraint
    with op.batch_alter_table('tags', schema=None, recreate='always') as batch_op:
        # Make org_id non-nullable
        batch_op.alter_column('org_id', nullable=False)

        # Add foreign key constraint to organizations
        batch_op.create_foreign_key('fk_tags_org_id', 'organizations', ['org_id'], ['id'])

        # Create new org-scoped slug unique constraint (replaces old global one)
        batch_op.create_unique_constraint('uq_tags_org_slug', ['org_id', 'slug'])

        # Keep name unique constraint (tags also have unique names)
        batch_op.create_unique_constraint('uq_tags_org_name', ['org_id', 'name'])


def downgrade() -> None:
    """
    Remove org_id from posts, comments, and tags tables.

    Reverses the multi-tenancy changes to content tables.
    """

    # =========================================================================
    # TAGS TABLE
    # =========================================================================

    with op.batch_alter_table('tags', schema=None, recreate='always') as batch_op:
        # Drop org_id column
        batch_op.drop_column('org_id')

        # Recreate global unique constraints
        batch_op.create_unique_constraint('uq_tags_name', ['name'])
        batch_op.create_unique_constraint('uq_tags_slug', ['slug'])

    # =========================================================================
    # COMMENTS TABLE
    # =========================================================================

    with op.batch_alter_table('comments', schema=None, recreate='always') as batch_op:
        # Drop org_id column
        batch_op.drop_column('org_id')

    # =========================================================================
    # POSTS TABLE
    # =========================================================================

    with op.batch_alter_table('posts', schema=None, recreate='always') as batch_op:
        # Drop org_id column
        batch_op.drop_column('org_id')

        # Recreate global slug unique constraint
        batch_op.create_unique_constraint('uq_posts_slug', ['slug'])

"""add_organizations_table

Revision ID: 5f1cf03c9f5e
Revises: 
Create Date: 2025-10-29 22:55:40.539272

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5f1cf03c9f5e'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create the organizations table to support multi-tenancy.

    This table stores organization/tenant information that will be referenced
    by users, posts, comments, and tags in subsequent migrations.
    """
    # Create organizations table
    op.create_table(
        'organizations',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id')
    )

    # Create unique indexes on name and slug
    op.create_index('uq_organizations_name', 'organizations', ['name'], unique=True)
    op.create_index('uq_organizations_slug', 'organizations', ['slug'], unique=True)


def downgrade() -> None:
    """
    Remove the organizations table.

    This reverses the multi-tenancy setup, removing the organizations table.
    Note: This should only be done if no foreign key constraints reference this table.
    """
    # Drop indexes first
    op.drop_index('uq_organizations_slug', table_name='organizations')
    op.drop_index('uq_organizations_name', table_name='organizations')

    # Drop table
    op.drop_table('organizations')

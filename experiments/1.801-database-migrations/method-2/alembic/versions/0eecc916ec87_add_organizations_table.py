"""add_organizations_table

Migration 1 of 3: Create Organizations Table for Multi-Tenancy

This migration creates the foundational organizations table that will be the
parent entity for all multi-tenant data. Organizations are isolated containers
that will own users, posts, comments, and tags.

Revision ID: 0eecc916ec87
Revises:
Create Date: 2025-10-29 22:56:21.563286

"""
from typing import Sequence, Union
from datetime import datetime

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0eecc916ec87'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create the organizations table with all necessary constraints.

    This table serves as the foundation for multi-tenancy. Each organization
    represents an isolated tenant with its own users, content, and settings.

    Table Structure:
        - id: Auto-incrementing primary key
        - name: Human-readable organization name (unique across system)
        - slug: URL-safe identifier (unique, lowercase, hyphens only)
        - created_at: Creation timestamp (UTC)
        - updated_at: Last modification timestamp (UTC)

    Constraints:
        - name must be unique (UNIQUE constraint)
        - slug must be unique (UNIQUE constraint)
        - Both name and slug are required (NOT NULL)

    Indexes:
        - ix_organizations_slug: Unique index for fast slug lookups
        - ix_organizations_name: Unique index for fast name lookups

    Data Safety:
        - No existing data affected (new table, no dependencies yet)
        - Clean rollback available (no foreign keys established yet)
    """
    # Create organizations table
    # This is the parent table for all multi-tenant data
    op.create_table(
        'organizations',

        # Primary key - auto-incrementing integer
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True, autoincrement=True),

        # Organization name - human-readable, must be unique globally
        sa.Column('name', sa.String(length=100), nullable=False),

        # Organization slug - URL-safe identifier, must be unique globally
        # Format: lowercase letters, numbers, and hyphens only
        sa.Column('slug', sa.String(length=100), nullable=False),

        # Timestamp tracking - creation time (UTC)
        sa.Column(
            'created_at',
            sa.DateTime(),
            nullable=False,
            server_default=sa.text('CURRENT_TIMESTAMP')
        ),

        # Timestamp tracking - last update time (UTC)
        sa.Column(
            'updated_at',
            sa.DateTime(),
            nullable=False,
            server_default=sa.text('CURRENT_TIMESTAMP')
        ),

        # Primary key constraint
        sa.PrimaryKeyConstraint('id', name='pk_organizations'),

        # Unique constraints to prevent duplicate organizations
        sa.UniqueConstraint('name', name='uq_organizations_name'),
        sa.UniqueConstraint('slug', name='uq_organizations_slug'),
    )

    # Create indexes for fast lookups
    # These support common query patterns (find by slug, find by name)
    op.create_index(
        'ix_organizations_slug',
        'organizations',
        ['slug'],
        unique=True
    )
    op.create_index(
        'ix_organizations_name',
        'organizations',
        ['name'],
        unique=True
    )


def downgrade() -> None:
    """
    Remove the organizations table.

    This reverses the upgrade by dropping the organizations table completely.
    Safe to run because this is Migration 1 - no foreign keys exist yet that
    would reference this table.

    Warning:
        In a production scenario, if migrations 2 and 3 have been run, you must
        downgrade those first before downgrading this migration. Otherwise,
        foreign key constraints will prevent table deletion.
    """
    # Drop indexes first (best practice: drop dependent objects before parent)
    op.drop_index('ix_organizations_name', table_name='organizations')
    op.drop_index('ix_organizations_slug', table_name='organizations')

    # Drop the organizations table
    # This will fail if foreign keys reference this table (from migrations 2/3)
    op.drop_table('organizations')

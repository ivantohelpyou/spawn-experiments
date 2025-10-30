"""add_org_id_to_content_tables

Revision ID: 2d205a02409f
Revises: 0514031bc57a
Create Date: 2025-10-29 22:58:18.650584

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2d205a02409f'
down_revision: Union[str, None] = '0514031bc57a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass

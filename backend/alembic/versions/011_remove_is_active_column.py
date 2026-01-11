"""Remove is_active column from api_keys table

Revision ID: 011
Revises: 010
Create Date: 2025-09-11 13:45:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '011'
down_revision = '010'
branch_labels = None
depends_on = None


def upgrade():
    # Remove is_active column from api_keys table
    op.drop_column('api_keys', 'is_active')


def downgrade():
    # Add back is_active column
    op.add_column('api_keys', sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'))

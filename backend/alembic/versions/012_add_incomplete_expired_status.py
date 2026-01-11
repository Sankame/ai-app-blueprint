"""Add incomplete_expired status for SCA

Revision ID: 012
Revises: 011
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '012'
down_revision = '011'
branch_labels = None
depends_on = None

def upgrade():
    # Add new enum value for incomplete_expired
    op.execute("ALTER TYPE subscriptionstatus ADD VALUE 'incomplete_expired'")

def downgrade():
    # Note: PostgreSQL doesn't support removing enum values directly
    # This would require recreating the enum type
    pass

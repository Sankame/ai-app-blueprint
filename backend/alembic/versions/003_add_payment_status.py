"""add payment status to users

Revision ID: 003
Revises: 
Create Date: 2025-08-28 17:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '003'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Add payment_status column to users table
    op.add_column('users', sa.Column('payment_status', sa.String(20), nullable=False, server_default='unpaid'))

def downgrade():
    # Remove payment_status column from users table
    op.drop_column('users', 'payment_status')

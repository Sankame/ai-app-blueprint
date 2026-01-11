"""Add stripe_customer_id to users table

Revision ID: 008
Revises: 007
Create Date: 2024-09-02 09:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '008'
down_revision = '007'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('users', sa.Column('stripe_customer_id', sa.String(length=100), nullable=True))
    op.create_index(op.f('ix_users_stripe_customer_id'), 'users', ['stripe_customer_id'], unique=False)

def downgrade():
    op.drop_index(op.f('ix_users_stripe_customer_id'), table_name='users')
    op.drop_column('users', 'stripe_customer_id')

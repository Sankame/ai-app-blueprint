"""Add Stripe subscription fields to users table

Revision ID: 009
Revises: 008
Create Date: 2024-12-19 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '009'
down_revision = '008'
branch_labels = None
depends_on = None

def upgrade():
    # Add Stripe subscription fields to match Stripe object exactly
    op.add_column('users', sa.Column('cancel_at_period_end', sa.Boolean(), nullable=False, server_default='false'))
    op.add_column('users', sa.Column('current_period_start', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('current_period_end', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('canceled_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('trial_start', sa.DateTime(timezone=True), nullable=True))
    op.add_column('users', sa.Column('trial_end', sa.DateTime(timezone=True), nullable=True))
    
    # Add indexes for performance
    op.create_index(op.f('ix_users_cancel_at_period_end'), 'users', ['cancel_at_period_end'], unique=False)
    op.create_index(op.f('ix_users_current_period_end'), 'users', ['current_period_end'], unique=False)

def downgrade():
    # Remove indexes
    op.drop_index(op.f('ix_users_current_period_end'), table_name='users')
    op.drop_index(op.f('ix_users_cancel_at_period_end'), table_name='users')
    
    # Remove columns
    op.drop_column('users', 'trial_end')
    op.drop_column('users', 'trial_start')
    op.drop_column('users', 'canceled_at')
    op.drop_column('users', 'current_period_end')
    op.drop_column('users', 'current_period_start')
    op.drop_column('users', 'cancel_at_period_end')

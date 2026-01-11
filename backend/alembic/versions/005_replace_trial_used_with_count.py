"""replace trial_used with authenticated_trial_count

Revision ID: 005
Revises: 004
Create Date: 2025-01-27 13:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None

def upgrade():
    # Add authenticated_trial_count column
    op.add_column('users', sa.Column('authenticated_trial_count', sa.Integer, nullable=False, server_default='0'))
    
    # Remove trial_used column
    op.drop_column('users', 'trial_used')

def downgrade():
    # Add back trial_used column
    op.add_column('users', sa.Column('trial_used', sa.Boolean, nullable=False, server_default='false'))
    
    # Remove authenticated_trial_count column
    op.drop_column('users', 'authenticated_trial_count')

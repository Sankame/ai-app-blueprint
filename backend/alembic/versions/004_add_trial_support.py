"""add trial support

Revision ID: 004
Revises: 003
Create Date: 2025-01-27 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None

def upgrade():
    # Make user_id nullable for trial sessions
    op.alter_column('chat_sessions', 'user_id', nullable=True)
    
    # Add session_token for trial identification
    op.add_column('chat_sessions', sa.Column('session_token', sa.String(64), nullable=True, index=True))
    
    # Add trial_used flag to users
    op.add_column('users', sa.Column('trial_used', sa.Boolean, nullable=False, server_default='false'))

def downgrade():
    op.drop_column('users', 'trial_used')
    op.drop_column('chat_sessions', 'session_token')
    op.alter_column('chat_sessions', 'user_id', nullable=False)

"""Add stripe webhook logs table

Revision ID: 007
Revises: 006
Create Date: 2024-09-02 08:36:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '007'
down_revision = '006'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('stripe_webhook_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('event_id', sa.String(length=255), nullable=True),
        sa.Column('event_type', sa.String(length=100), nullable=False),
        sa.Column('raw_payload', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('signature_header', sa.String(length=500), nullable=True),
        sa.Column('processing_status', sa.String(length=20), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('processed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_stripe_webhook_logs_id'), 'stripe_webhook_logs', ['id'], unique=False)
    op.create_index(op.f('ix_stripe_webhook_logs_event_id'), 'stripe_webhook_logs', ['event_id'], unique=False)
    op.create_index(op.f('ix_stripe_webhook_logs_event_type'), 'stripe_webhook_logs', ['event_type'], unique=False)

def downgrade():
    op.drop_index(op.f('ix_stripe_webhook_logs_event_type'), table_name='stripe_webhook_logs')
    op.drop_index(op.f('ix_stripe_webhook_logs_event_id'), table_name='stripe_webhook_logs')
    op.drop_index(op.f('ix_stripe_webhook_logs_id'), table_name='stripe_webhook_logs')
    op.drop_table('stripe_webhook_logs')

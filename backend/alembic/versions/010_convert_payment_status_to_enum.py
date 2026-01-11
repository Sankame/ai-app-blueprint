"""Convert payment_status to Stripe-compatible enum

Revision ID: 010
Revises: 009
Create Date: 2024-12-19 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '010'
down_revision = '009'
branch_labels = None
depends_on = None

def upgrade():
    # 1. Create enum type
    subscription_status_enum = sa.Enum(
        'active', 'canceled', 'incomplete', 'past_due', 'trialing', 'unpaid',
        name='subscription_status'
    )
    subscription_status_enum.create(op.get_bind())
    
    # 2. Add new column with enum type
    op.add_column('users', sa.Column('payment_status_new', subscription_status_enum, nullable=True))
    
    # 3. Migrate existing data
    op.execute("""
        UPDATE users SET payment_status_new = CASE 
            WHEN payment_status = 'subscribed' THEN 'active'::subscription_status
            WHEN payment_status = 'cancelled' THEN 'canceled'::subscription_status
            WHEN payment_status = 'paid' THEN 'active'::subscription_status
            WHEN payment_status = 'pending' THEN 'incomplete'::subscription_status
            ELSE 'unpaid'::subscription_status
        END
    """)
    
    # 4. Make new column non-nullable with default
    op.alter_column('users', 'payment_status_new', nullable=False, server_default='unpaid')
    
    # 5. Drop old column and rename new one
    op.drop_column('users', 'payment_status')
    op.alter_column('users', 'payment_status_new', new_column_name='payment_status')

def downgrade():
    # 1. Add old string column
    op.add_column('users', sa.Column('payment_status_old', sa.String(20), nullable=True))
    
    # 2. Convert enum back to string
    op.execute("""
        UPDATE users SET payment_status_old = CASE 
            WHEN payment_status = 'active' THEN 'subscribed'
            WHEN payment_status = 'canceled' THEN 'cancelled'
            WHEN payment_status = 'incomplete' THEN 'pending'
            ELSE payment_status::text
        END
    """)
    
    # 3. Make old column non-nullable with default
    op.alter_column('users', 'payment_status_old', nullable=False, server_default='unpaid')
    
    # 4. Drop enum column and rename old one
    op.drop_column('users', 'payment_status')
    op.alter_column('users', 'payment_status_old', new_column_name='payment_status')
    
    # 5. Drop enum type
    sa.Enum(name='subscription_status').drop(op.get_bind())

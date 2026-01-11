from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, JSON, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base
import enum

class SubscriptionStatus(enum.Enum):
    active = "active"
    canceled = "canceled"
    incomplete = "incomplete"
    incomplete_expired = "incomplete_expired"  # SCA認証失敗
    past_due = "past_due"
    trialing = "trialing"
    unpaid = "unpaid"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    google_id = Column(String, unique=True, index=True)
    avatar_url = Column(String)
    payment_status = Column(Enum(SubscriptionStatus), nullable=False, default=SubscriptionStatus.unpaid)
    authenticated_trial_count = Column(Integer, nullable=False, default=0)
    stripe_customer_id = Column(String(100), nullable=True, index=True)  # Stripe顧客ID
    
    # Stripe subscription fields (exact match with Stripe object)
    cancel_at_period_end = Column(Boolean, nullable=False, default=False, index=True)
    current_period_start = Column(DateTime(timezone=True), nullable=True)
    current_period_end = Column(DateTime(timezone=True), nullable=True, index=True)
    canceled_at = Column(DateTime(timezone=True), nullable=True)
    trial_start = Column(DateTime(timezone=True), nullable=True)
    trial_end = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # リレーション
    chat_sessions = relationship("ChatSession", back_populates="user")

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Trial用にnullable
    session_token = Column(String(64), nullable=True, index=True)  # Trial識別用
    title = Column(String, nullable=False, default="新しいチャット")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # リレーション
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("Message", back_populates="session")

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    role = Column(String, nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    model_used = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # リレーション
    session = relationship("ChatSession", back_populates="messages")

class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    key_hash = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    last_used = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # リレーション
    user = relationship("User", backref="api_keys")

# 後方互換性のため残しておく
class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    message = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    model_used = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class StripeWebhookLog(Base):
    __tablename__ = "stripe_webhook_logs"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(String(255), index=True)  # Stripe Event ID
    event_type = Column(String(100), nullable=False, index=True)
    raw_payload = Column(JSON, nullable=False)  # 全JSONデータ
    signature_header = Column(String(500))
    processing_status = Column(String(20), nullable=False, default="pending")  # pending/success/failed
    error_message = Column(Text)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # 関連ユーザー
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True))

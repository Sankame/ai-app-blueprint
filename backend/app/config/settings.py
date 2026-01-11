"""
アプリケーション設定管理
.envファイルから自動読み込みし、型安全性と検証を提供
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict, Field
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class Settings(BaseSettings):
    """アプリケーション設定（.envから自動読み込み）"""
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False,
        protected_namespaces=()  # model_usedフィールドの警告を回避
    )
    
    # データベース設定
    database_url: str
    
    # セキュリティ設定
    secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    
    # OAuth設定
    google_client_id: Optional[str] = None
    google_client_secret: Optional[str] = None
    
    # Stripe設定
    stripe_secret_key: Optional[str] = None
    stripe_publishable_key: Optional[str] = None
    stripe_webhook_secret: Optional[str] = None
    webhook_signature_verification: bool = False
    stripe_price_id: str = Field(env="STRIPE_PRICE_ID")
    
    # LLM設定
    ollama_base_url: str = "http://ollama:11434"
    default_model: str = "phi3:mini"
    max_completion_tokens: int = 1000
    
    # モデルエイリアス設定（Cursor等のクライアント互換性のため）
    # OpenAI互換モデル名 → 実際のOllamaモデル名
    model_alias_mapping: dict = {
        # GPT-4シリーズ
        "gpt-4": "qwen2.5:7b",
        "gpt-4-turbo": "qwen2.5:7b",
        "gpt-4-turbo-preview": "qwen2.5:7b",
        "gpt-3.5-turbo": "qwen2.5:7b",
        
        # GPT-5シリーズ（Cursorのツール対応モデル）
        "gpt-5": "qwen2.5:7b",
        "gpt-5-fast": "qwen2.5:7b",
        "gpt-5-codex": "qwen2.5:7b",
        
        # Claude（Cursorのツール対応モデル）
        "claude-4.1-opus": "qwen2.5:7b",
        "claude-4.5-sonnet": "qwen2.5:7b",
        
        # Gemini（Cursorのツール対応モデル）
        "gemini-2.5-pro": "qwen2.5:7b",
        
        # Grok（Cursorのツール対応モデル）
        "grok-code": "qwen2.5:7b",
    }
    
    # Redis設定
    redis_url: str = "redis://redis:6379"
    
    # URL設定
    oauth_redirect_uri: str = "http://localhost:9000/auth/callback"
    frontend_success_url: str = "http://localhost:4000/auth/success"
    frontend_error_url: str = "http://localhost:4000/auth/error"
    
    # CORS設定
    allowed_origins: List[str] = ["http://localhost:4000", "http://localhost:3000"]
    
    # API設定
    default_chat_history_limit: int = 50
    
    # Trial設定
    trial_message_limit: int = Field(env="TRIAL_MESSAGE_LIMIT")
    trial_message_limit_authenticated: int = 1  # ログイン後（可変）
    
    # Maintenance設定
    show_maintenance_popup: bool = Field(default=False, env="SHOW_MAINTENANCE_POPUP")
    
    # 検証機能（Pydantic V2対応）
    @field_validator('secret_key')
    @classmethod
    def validate_secret_key(cls, v):
        if not v or len(v) < 16:
            raise ValueError('SECRET_KEY must be at least 16 characters long')
        return v
    
    @field_validator('database_url')
    @classmethod
    def validate_database_url(cls, v):
        if not v.startswith('postgresql://'):
            raise ValueError('DATABASE_URL must start with postgresql://')
        return v
    
    @field_validator('google_client_id')
    @classmethod
    def validate_google_client_id(cls, v):
        if v and not v.strip():
            return None  # 空文字列はNoneに変換
        return v
    
    @field_validator('google_client_secret')
    @classmethod
    def validate_google_client_secret(cls, v):
        if v and not v.strip():
            return None  # 空文字列はNoneに変換
        return v
    
    @field_validator('jwt_access_token_expire_minutes')
    @classmethod
    def validate_jwt_expire_minutes(cls, v):
        if v <= 0:
            raise ValueError('JWT_ACCESS_TOKEN_EXPIRE_MINUTES must be positive')
        return v
    
    @field_validator('max_completion_tokens')
    @classmethod
    def validate_max_completion_tokens(cls, v):
        if v <= 0:
            raise ValueError('MAX_COMPLETION_TOKENS must be positive')
        return v
    
    @field_validator('stripe_price_id')
    @classmethod
    def validate_stripe_price_id(cls, v):
        if not v or not v.startswith('price_'):
            raise ValueError('STRIPE_PRICE_ID must start with price_')
        return v
    
    @field_validator('default_chat_history_limit')
    @classmethod
    def validate_chat_history_limit(cls, v):
        if v <= 0:
            raise ValueError('DEFAULT_CHAT_HISTORY_LIMIT must be positive')
        return v
        
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        logger.info("Application settings loaded successfully")
        logger.debug(f"Database URL: {self.database_url[:20]}...")
        logger.debug(f"Ollama URL: {self.ollama_base_url}")
        
        # OAuth設定の警告
        if not self.google_client_id or not self.google_client_secret:
            logger.warning("Google OAuth credentials not configured. OAuth login will not work.")

# シングルトンインスタンス
try:
    settings = Settings()
    logger.info("Application settings loaded successfully")
except Exception as e:
    logger.error(f"Failed to load settings: {str(e)}")
    raise

def get_settings() -> Settings:
    """設定インスタンスを取得"""
    return settings

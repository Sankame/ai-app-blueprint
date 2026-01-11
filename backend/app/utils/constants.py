"""
アプリケーション全体で使用される共通定数
注意: このファイルは非推奨です。新しいコードでは app.config.settings を使用してください。
"""
import warnings
from ..config import settings

# 非推奨警告
warnings.warn(
    "app.utils.constants is deprecated. Use app.config.settings instead.",
    DeprecationWarning,
    stacklevel=2
)

# 後方互換性のための委譲
JWT_SECRET_KEY = settings.secret_key
JWT_ALGORITHM = settings.jwt_algorithm
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = settings.jwt_access_token_expire_minutes

# OAuth関連定数
GOOGLE_CLIENT_ID = settings.google_client_id
GOOGLE_CLIENT_SECRET = settings.google_client_secret

# URL関連定数
OAUTH_REDIRECT_URI = settings.oauth_redirect_uri
FRONTEND_SUCCESS_URL = settings.frontend_success_url
FRONTEND_ERROR_URL = settings.frontend_error_url

# API関連定数
DEFAULT_MODEL = settings.default_model
MAX_COMPLETION_TOKENS = settings.max_completion_tokens
DEFAULT_CHAT_HISTORY_LIMIT = settings.default_chat_history_limit

# エラーメッセージ定数（設定ではないのでそのまま保持）
ERROR_MESSAGES = {
    "NOT_AUTHENTICATED": "Not authenticated",
    "INVALID_TOKEN": "Invalid token",
    "TOKEN_EXPIRED_LOGIN_REQUIRED": "Session expired. Please log in again.",
    "USER_NOT_FOUND": "User not found",
    "SESSION_NOT_FOUND": "Session not found",
    "OAUTH_CONFIG_ERROR": "OAuth configuration error",
    "DATABASE_ERROR": "Database error",
    "INTERNAL_SERVER_ERROR": "Internal server error",
    "PROMPT_GUARD_ERROR": "Prompt validation failed",
    "MODEL_NOT_AVAILABLE": "Model not available",
}

# HTTP ステータスコード（設定ではないのでそのまま保持）
HTTP_STATUS = {
    "OK": 200,
    "CREATED": 201,
    "BAD_REQUEST": 400,
    "UNAUTHORIZED": 401,
    "FORBIDDEN": 403,
    "NOT_FOUND": 404,
    "INTERNAL_SERVER_ERROR": 500,
}

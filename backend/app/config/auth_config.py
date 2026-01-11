"""
認証関連の設定を統合管理（新しいconstants.pyに委譲）
後方互換性のために残しているが、新しいコードでは utils.constants を使用すること
"""
from ..utils.constants import (
    JWT_SECRET_KEY as SECRET_KEY,
    JWT_ALGORITHM as ALGORITHM,
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES as ACCESS_TOKEN_EXPIRE_MINUTES,
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
    OAUTH_REDIRECT_URI,
    FRONTEND_SUCCESS_URL,
    FRONTEND_ERROR_URL
)

# 後方互換性のための警告（将来的に削除予定）
import warnings
warnings.warn(
    "app.config.auth_config is deprecated. Use app.utils.constants instead.",
    DeprecationWarning,
    stacklevel=2
)

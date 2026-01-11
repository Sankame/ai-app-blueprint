"""
JWT処理の低レベルユーティリティ
"""
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from jose import JWTError, jwt
from fastapi import HTTPException
from .constants import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_ACCESS_TOKEN_EXPIRE_MINUTES, ERROR_MESSAGES, HTTP_STATUS
import logging

logger = logging.getLogger(__name__)

class JWTUtils:
    """JWT処理のユーティリティクラス"""
    
    def __init__(self):
        self.secret_key = JWT_SECRET_KEY
        self.algorithm = JWT_ALGORITHM
        self.expire_minutes = JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    
    def create_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """
        JWTトークンを作成
        
        Args:
            data: トークンに含めるデータ
            expires_delta: 有効期限（指定しない場合はデフォルト値を使用）
            
        Returns:
            str: JWTトークン
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.expire_minutes)
        
        to_encode.update({"exp": expire})
        
        try:
            encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
            logger.debug(f"JWT token created for data: {data.get('email', 'unknown')}")
            return encoded_jwt
        except Exception as e:
            logger.error(f"Failed to create JWT token: {str(e)}")
            raise HTTPException(
                status_code=HTTP_STATUS["INTERNAL_SERVER_ERROR"],
                detail="Failed to create access token"
            )
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        JWTトークンを検証してペイロードを返す
        
        Args:
            token: 検証するJWTトークン
            
        Returns:
            Dict[str, Any]: トークンのペイロード
            
        Raises:
            HTTPException: トークンが無効な場合
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id = payload.get("sub")
            if user_id is None:
                raise HTTPException(
                    status_code=HTTP_STATUS["UNAUTHORIZED"],
                    detail=ERROR_MESSAGES["INVALID_TOKEN"]
                )
            return payload
        except JWTError as e:
            logger.warning(f"JWT validation failed: {str(e)}")
            # 期限切れかどうかを判定
            if "expired" in str(e).lower():
                raise HTTPException(
                    status_code=HTTP_STATUS["UNAUTHORIZED"],
                    detail=ERROR_MESSAGES["TOKEN_EXPIRED_LOGIN_REQUIRED"]
                )
            else:
                raise HTTPException(
                    status_code=HTTP_STATUS["UNAUTHORIZED"],
                    detail=ERROR_MESSAGES["INVALID_TOKEN"]
                )
        except Exception as e:
            logger.error(f"Unexpected error during token verification: {str(e)}")
            raise HTTPException(
                status_code=HTTP_STATUS["INTERNAL_SERVER_ERROR"],
                detail="Token verification failed"
            )
    
    def decode_token_unsafe(self, token: str) -> Optional[Dict[str, Any]]:
        """
        JWTトークンを検証なしでデコード（デバッグ用）
        
        Args:
            token: デコードするJWTトークン
            
        Returns:
            Optional[Dict[str, Any]]: トークンのペイロード（失敗時はNone）
        """
        try:
            # 検証なしでデコード（options={"verify_signature": False}）
            payload = jwt.decode(token, options={"verify_signature": False})
            return payload
        except Exception as e:
            logger.warning(f"Failed to decode token: {str(e)}")
            return None
    
    def is_token_expired(self, token: str) -> bool:
        """
        トークンが期限切れかどうかを確認
        
        Args:
            token: 確認するJWTトークン
            
        Returns:
            bool: 期限切れの場合True
        """
        try:
            payload = self.decode_token_unsafe(token)
            if not payload:
                return True
            
            exp = payload.get("exp")
            if not exp:
                return True
            
            return datetime.utcnow().timestamp() > exp
        except Exception:
            return True
    
    def extract_user_id(self, token: str) -> Optional[int]:
        """
        トークンからユーザーIDを抽出
        
        Args:
            token: JWTトークン
            
        Returns:
            Optional[int]: ユーザーID（失敗時はNone）
        """
        try:
            payload = self.verify_token(token)
            user_id = payload.get("sub")
            return int(user_id) if user_id else None
        except Exception:
            return None

# シングルトンインスタンス
jwt_utils = JWTUtils()

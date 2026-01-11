"""
認証サービス - JWT処理、トークン検証、認証ロジック
"""
from typing import Dict, Any
from fastapi import HTTPException, Request
from ..utils.jwt_utils import jwt_utils
from ..utils.auth_utils import auth_utils
from ..utils.constants import ERROR_MESSAGES, HTTP_STATUS
import logging

logger = logging.getLogger(__name__)

class AuthService:
    """認証関連の処理を担当するサービスクラス"""
    
    def __init__(self):
        # 新しいユーティリティクラスを使用
        self.jwt_utils = jwt_utils
        self.auth_utils = auth_utils
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """
        JWTアクセストークンを作成（新しいユーティリティに委譲）
        
        Args:
            data: トークンに含めるデータ
            
        Returns:
            str: JWTトークン
        """
        return self.jwt_utils.create_token(data)
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        JWTトークンを検証してペイロードを返す（新しいユーティリティに委譲）
        
        Args:
            token: 検証するJWTトークン
            
        Returns:
            Dict[str, Any]: トークンのペイロード
        """
        return self.jwt_utils.verify_token(token)
    
    def extract_token_from_request(self, request: Request) -> str:
        """
        リクエストからBearerトークンを抽出（新しいユーティリティに委譲）
        
        Args:
            request: FastAPIリクエストオブジェクト
            
        Returns:
            str: 抽出されたトークン
            
        Raises:
            HTTPException: トークンが見つからない場合
        """
        token = self.auth_utils.extract_token_from_request(request)
        if not token:
            raise HTTPException(
                status_code=HTTP_STATUS["UNAUTHORIZED"],
                detail=ERROR_MESSAGES["NOT_AUTHENTICATED"]
            )
        return token
    
    def get_user_id_from_token(self, token: str) -> int:
        """
        トークンからユーザーIDを取得（新しいユーティリティに委譲）
        
        Args:
            token: JWTトークン
            
        Returns:
            int: ユーザーID
        """
        user_id = self.jwt_utils.extract_user_id(token)
        if not user_id:
            raise HTTPException(
                status_code=HTTP_STATUS["UNAUTHORIZED"],
                detail=ERROR_MESSAGES["INVALID_TOKEN"]
            )
        return user_id
    
    def get_user_id_from_request(self, request: Request) -> int:
        """
        リクエストからユーザーIDを取得（新しいユーティリティに委譲）
        
        Args:
            request: FastAPIリクエストオブジェクト
            
        Returns:
            int: ユーザーID
        """
        return self.auth_utils.get_user_id_from_request(request)
    
    # 後方互換性のためのプロパティ
    @property
    def secret_key(self):
        """後方互換性のためのプロパティ"""
        from ..utils.constants import JWT_SECRET_KEY
        return JWT_SECRET_KEY
    
    @property
    def algorithm(self):
        """後方互換性のためのプロパティ"""
        from ..utils.constants import JWT_ALGORITHM
        return JWT_ALGORITHM
    
    @property
    def access_token_expire_minutes(self):
        """後方互換性のためのプロパティ"""
        from ..utils.constants import JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        return JWT_ACCESS_TOKEN_EXPIRE_MINUTES

# シングルトンインスタンス
auth_service = AuthService()

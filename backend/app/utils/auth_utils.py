"""
認証処理の高レベルユーティリティ
"""
from typing import Optional
from fastapi import Request, Depends, HTTPException
from sqlalchemy.orm import Session
from .jwt_utils import jwt_utils
from .constants import ERROR_MESSAGES, HTTP_STATUS
from ..database import get_db
from ..models import User
import logging

logger = logging.getLogger(__name__)

class AuthUtils:
    """認証処理のユーティリティクラス"""
    
    def extract_token_from_request(self, request: Request) -> Optional[str]:
        """
        リクエストからBearerトークンを抽出
        
        Args:
            request: FastAPIリクエストオブジェクト
            
        Returns:
            Optional[str]: 抽出されたトークン（見つからない場合はNone）
        """
        authorization = request.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            return None
        
        token = authorization.split(" ")[1]
        return token if token else None
    
    def get_user_from_token_required(self, request: Request, db: Session) -> User:
        """
        トークンからユーザー情報を取得（認証必須）
        
        Args:
            request: FastAPIリクエストオブジェクト
            db: データベースセッション
            
        Returns:
            User: ユーザーオブジェクト
            
        Raises:
            HTTPException: 認証に失敗した場合
        """
        token = self.extract_token_from_request(request)
        if not token:
            raise HTTPException(
                status_code=HTTP_STATUS["UNAUTHORIZED"],
                detail=ERROR_MESSAGES["NOT_AUTHENTICATED"]
            )
        
        try:
            # JWTトークンを検証してユーザーIDを取得
            user_id = jwt_utils.extract_user_id(token)
            if not user_id:
                raise HTTPException(
                    status_code=HTTP_STATUS["UNAUTHORIZED"],
                    detail=ERROR_MESSAGES["INVALID_TOKEN"]
                )
            
            # データベースからユーザーを取得
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(
                    status_code=HTTP_STATUS["NOT_FOUND"],
                    detail=ERROR_MESSAGES["USER_NOT_FOUND"]
                )
            
            logger.debug(f"User authenticated: {user.email}")
            return user
            
        except HTTPException:
            # HTTPExceptionはそのまま再発生
            raise
        except Exception as e:
            logger.error(f"Unexpected error in user authentication: {str(e)}")
            raise HTTPException(
                status_code=HTTP_STATUS["INTERNAL_SERVER_ERROR"],
                detail=ERROR_MESSAGES["INTERNAL_SERVER_ERROR"]
            )
    
    def get_user_from_token_optional(self, request: Request, db: Session) -> Optional[User]:
        """
        トークンからユーザー情報を取得（認証オプショナル）
        
        Args:
            request: FastAPIリクエストオブジェクト
            db: データベースセッション
            
        Returns:
            Optional[User]: ユーザーオブジェクト（認証失敗時はNone）
        """
        try:
            return self.get_user_from_token_required(request, db)
        except HTTPException:
            # 認証エラーの場合はNoneを返す
            return None
        except Exception as e:
            logger.warning(f"Optional authentication failed: {str(e)}")
            return None
    
    def get_user_id_from_request(self, request: Request) -> int:
        """
        リクエストからユーザーIDを取得（認証必須）
        
        Args:
            request: FastAPIリクエストオブジェクト
            
        Returns:
            int: ユーザーID
            
        Raises:
            HTTPException: 認証に失敗した場合
        """
        token = self.extract_token_from_request(request)
        if not token:
            raise HTTPException(
                status_code=HTTP_STATUS["UNAUTHORIZED"],
                detail=ERROR_MESSAGES["NOT_AUTHENTICATED"]
            )
        
        user_id = jwt_utils.extract_user_id(token)
        if not user_id:
            raise HTTPException(
                status_code=HTTP_STATUS["UNAUTHORIZED"],
                detail=ERROR_MESSAGES["INVALID_TOKEN"]
            )
        
        return user_id

# シングルトンインスタンス
auth_utils = AuthUtils()

# FastAPI依存関数（後方互換性のため）
def get_user_from_token_required_dependency(
    request: Request, 
    db: Session = Depends(get_db)
) -> User:
    """認証必須のユーザー取得依存関数"""
    return auth_utils.get_user_from_token_required(request, db)

def get_user_from_token_optional_dependency(
    request: Request, 
    db: Session = Depends(get_db)
) -> Optional[User]:
    """認証オプショナルのユーザー取得依存関数"""
    return auth_utils.get_user_from_token_optional(request, db)

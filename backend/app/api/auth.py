from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from ..database import get_db
from ..auth.oauth import oauth
from ..services.auth_service import auth_service
from ..services.user_service import user_service
from ..services.session_migration_service import session_migration_service
from ..config.auth_config import OAUTH_REDIRECT_URI, FRONTEND_SUCCESS_URL, FRONTEND_ERROR_URL
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class LoginRequest(BaseModel):
    session_token: Optional[str] = None  # Trial移行用

# 後方互換性のための関数（新しいサービスに委譲）
def create_access_token(data: dict):
    """後方互換性のための関数（新しいサービスに委譲）"""
    return auth_service.create_access_token(data)

@router.get("/login")
async def login(request: Request):
    try:
        logger.info(f"Starting OAuth login with redirect_uri: {OAUTH_REDIRECT_URI}")
        return await oauth.google.authorize_redirect(request, OAUTH_REDIRECT_URI)
    except Exception as e:
        logger.error(f"OAuth login error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"OAuth configuration error: {str(e)}")

@router.get("/callback")
async def callback(request: Request, db: Session = Depends(get_db)):
    try:
        logger.info("Processing OAuth callback")
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')
        
        if not user_info:
            logger.error("Failed to get user info from OAuth token")
            raise HTTPException(status_code=400, detail="Failed to get user info")
        
        logger.info(f"User info received: {user_info.get('email')}")
        
        # 新しいユーザーサービスを使用
        user = user_service.get_or_create_user(db, user_info)
        
        # 新しい認証サービスを使用してJWTトークンを作成
        access_token = auth_service.create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )
        
        # フロントエンドにリダイレクト（トークンをクエリパラメータで渡す）
        return RedirectResponse(
            url=f"{FRONTEND_SUCCESS_URL}?token={access_token}"
        )
        
    except Exception as e:
        logger.error(f"OAuth callback error: {str(e)}")
        return RedirectResponse(
            url=f"{FRONTEND_ERROR_URL}?message={str(e)}"
        )

@router.get("/me")
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    try:
        # 新しい認証サービスを使用してユーザーIDを取得
        user_id = auth_service.get_user_id_from_request(request)
        
        # 新しいユーザーサービスを使用してユーザー情報を取得
        user = user_service.get_user_by_id_or_404(db, user_id)
        
        return user_service.get_user_info_dict(user)
        
    except HTTPException:
        # HTTPExceptionはそのまま再発生
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_current_user: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/migrate-session")
async def migrate_trial_session(
    request: LoginRequest,
    http_request: Request,
    db: Session = Depends(get_db)
):
    """Trial セッションをログイン後のアカウントに移行"""
    try:
        # 認証チェック
        user_id = auth_service.get_user_id_from_request(http_request)
        user = user_service.get_user_by_id_or_404(db, user_id)
        
        if not request.session_token:
            raise HTTPException(status_code=400, detail="Session token required")
        
        # セッション移行
        new_session_id = session_migration_service.migrate_trial_to_user(
            request.session_token, user, db
        )
        
        if not new_session_id:
            raise HTTPException(status_code=404, detail="Trial session not found or empty")
        
        return {
            "message": "Session migrated successfully",
            "session_id": new_session_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Session migration error: {str(e)}")
        raise HTTPException(status_code=500, detail="Migration failed")

@router.get("/plan")
async def get_user_plan(request: Request, db: Session = Depends(get_db)):
    user_id = auth_service.get_user_id_from_request(request)
    user = user_service.get_user_by_id_or_404(db, user_id)
    
    return {
        "user": user_service.get_user_info_dict(user),
        "plan": {
            "status": user.payment_status,
            "trial_count": user.authenticated_trial_count,
            "stripe_customer_id": user.stripe_customer_id,
            "cancel_at_period_end": user.cancel_at_period_end,
            "current_period_end": user.current_period_end.isoformat() if user.current_period_end else None,
            "canceled_at": user.canceled_at.isoformat() if user.canceled_at else None
        }
    }

@router.post("/logout")
async def logout():
    # JWTトークンはステートレスなので、クライアント側で削除するだけ
    return {"message": "Logged out successfully"}

# 新しいサービスを使用した依存関数（auth_v2.py から統合）
def get_current_user_dependency(request: Request, db: Session = Depends(get_db)):
    """
    新しいサービスを使用した認証依存関数
    他のエンドポイントで使用可能
    """
    user_id = auth_service.get_user_id_from_request(request)
    return user_service.get_user_by_id_or_404(db, user_id)

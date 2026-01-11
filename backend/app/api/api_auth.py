from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional

from ..database import get_db
from ..models import User, SubscriptionStatus
from ..utils.api_key_utils import verify_api_key

security = HTTPBearer()

async def get_user_from_api_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """APIキーからユーザーを取得（開発者API用）"""
    if not credentials.credentials.startswith("api_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key format"
        )
    
    user = verify_api_key(db, credentials.credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API key"
        )
    
    # サブスクリプション確認
    if user.payment_status not in [SubscriptionStatus.active, SubscriptionStatus.trialing]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API access requires active subscription"
        )
    
    return user

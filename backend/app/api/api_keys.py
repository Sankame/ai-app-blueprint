from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Optional, Any

from ..database import get_db
from ..models import User, APIKey, SubscriptionStatus
from ..api.auth import get_current_user_dependency
from ..utils.api_key_utils import generate_api_key

router = APIRouter()

class CreateAPIKeyRequest(BaseModel):
    name: str

class APIKeyResponse(BaseModel):
    id: int
    name: str
    key_preview: str
    created_at: str
    last_used: Optional[str] = None

class CreateAPIKeyResponse(BaseModel):
    id: int
    name: str
    api_key: str  # 作成時のみ返す
    created_at: str

@router.post("", response_model=CreateAPIKeyResponse)
async def create_api_key(
    request: CreateAPIKeyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency)
):
    """APIキーを作成"""
    # サブスクリプション確認
    if current_user.payment_status not in [SubscriptionStatus.active, SubscriptionStatus.trialing]:
        raise HTTPException(status_code=403, detail="API access requires active subscription")
    
    # APIキー生成
    raw_key, key_hash = generate_api_key()
    
    # DB保存
    api_key = APIKey(
        user_id=current_user.id,
        key_hash=key_hash,
        name=request.name
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    
    return CreateAPIKeyResponse(
        id=api_key.id,
        name=api_key.name,
        api_key=raw_key,
        created_at=api_key.created_at.isoformat()
    )

@router.get("", response_model=List[APIKeyResponse])
async def list_api_keys(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency)
):
    """APIキー一覧取得"""
    api_keys = db.query(APIKey).filter(APIKey.user_id == current_user.id).all()
    
    return [
        APIKeyResponse(
            id=key.id,
            name=key.name,
            key_preview=f"api_...{key.key_hash[-8:]}",
            created_at=key.created_at.isoformat(),
            last_used=key.last_used.isoformat() if key.last_used else None
        )
        for key in api_keys
    ]

@router.delete("/{key_id}")
async def delete_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency)
):
    """APIキーを削除"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    db.delete(api_key)
    db.commit()
    
    return {"message": "API key deleted"}

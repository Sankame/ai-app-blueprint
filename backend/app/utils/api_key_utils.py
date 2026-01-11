import secrets
import hashlib
from typing import Optional
from sqlalchemy.orm import Session
from ..models import APIKey, User

def generate_api_key() -> tuple[str, str]:
    """APIキーを生成し、(raw_key, hash)を返す"""
    raw_key = f"api_{secrets.token_urlsafe(32)}"
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    return raw_key, key_hash

def verify_api_key(db: Session, raw_key: str) -> Optional[User]:
    """APIキーを検証し、有効な場合はユーザーを返す"""
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    
    api_key = db.query(APIKey).filter(
        APIKey.key_hash == key_hash
    ).first()
    
    if not api_key:
        return None
    
    # 最終使用日時を更新
    from sqlalchemy.sql import func
    api_key.last_used = func.now()
    db.commit()
    
    return api_key.user

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from ..database import get_db
from ..services.auth_service import auth_service
from ..services.session_service import session_service
# 新しいユーティリティを使用
from ..utils.auth_utils import get_user_from_token_required_dependency
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class SessionCreate(BaseModel):
    title: Optional[str] = "新しいチャット"

class SessionResponse(BaseModel):
    id: int
    title: str
    created_at: str
    updated_at: str
    message_count: int

class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    model_used: Optional[str]
    created_at: str

class TitleUpdate(BaseModel):
    title: str

# 後方互換性のための関数（新しいユーティリティに委譲）
def get_user_from_token(request: Request, db: Session = Depends(get_db)):
    """後方互換性のための関数（新しいユーティリティに委譲）"""
    return get_user_from_token_required_dependency(request, db)

def get_authenticated_user_id(request: Request) -> int:
    """認証されたユーザーIDを取得（sessions_v2.py から統合）"""
    return auth_service.get_user_id_from_request(request)

@router.get("/sessions", response_model=List[SessionResponse])
async def get_user_sessions(
    request: Request,
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db),
    user: object = Depends(get_user_from_token_required_dependency)
):
    """ユーザーのチャットセッション一覧を取得（ページネーション対応）"""
    try:
        # 新しいセッションサービスを使用
        sessions = session_service.get_user_sessions(db, user.id, limit=limit, offset=offset)
        
        result = []
        for session in sessions:
            message_count = session_service.get_message_count(db, session.id)
            result.append(SessionResponse(
                id=session.id,
                title=session.title,
                created_at=session.created_at.isoformat(),
                updated_at=session.updated_at.isoformat() if session.updated_at else session.created_at.isoformat(),
                message_count=message_count
            ))
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_user_sessions: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/sessions", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: object = Depends(get_user_from_token_required_dependency)
):
    """新しいチャットセッションを作成"""
    try:
        # 新しいセッションサービスを使用
        session = session_service.create_session(db, user.id, session_data.title)
        
        return SessionResponse(
            id=session.id,
            title=session.title,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat() if session.updated_at else session.created_at.isoformat(),
            message_count=0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in create_session: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_session_messages(
    session_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: object = Depends(get_user_from_token_required_dependency)
):
    """特定のセッションのメッセージ履歴を取得"""
    try:
        # 新しいセッションサービスを使用（所有者確認も含む）
        messages = session_service.get_session_messages(db, session_id, user.id)
        
        return [MessageResponse(
            id=message.id,
            role=message.role,
            content=message.content,
            model_used=message.model_used,
            created_at=message.created_at.isoformat()
        ) for message in messages]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_session_messages: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: object = Depends(get_user_from_token_required_dependency)
):
    """チャットセッションを削除"""
    try:
        # 新しいセッションサービスを使用（所有者確認も含む）
        session_service.delete_session(db, session_id, user.id)
        
        return {"message": "Session deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in delete_session: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/sessions/{session_id}/title")
async def update_session_title(
    session_id: int,
    title_data: dict,
    request: Request,
    db: Session = Depends(get_db),
    user: object = Depends(get_user_from_token_required_dependency)
):
    """セッションのタイトルを更新"""
    try:
        # 新しいセッションサービスを使用（所有者確認も含む）
        session_service.update_session_title(db, session_id, user.id, title_data.get("title", ""))
        
        return {"message": "Title updated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in update_session_title: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

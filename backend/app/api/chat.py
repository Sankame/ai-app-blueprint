from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import json

from ..database import get_db
from ..models import User, ChatSession, Message
from ..security.prompt_guard import PromptGuard
from ..llm.ollama_client import OllamaClient
from ..api.auth import get_current_user_dependency as get_current_user
# 新しいサービス層をインポート（段階的移行用）
from ..services.chat_service import ChatService
from ..services.trial_service import trial_service
# 新しいユーティリティを使用
from ..utils.auth_utils import get_user_from_token_optional_dependency, get_user_from_token_required_dependency

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    model: Optional[str] = None
    stream: Optional[bool] = False
    session_id: Optional[int] = None
    session_token: Optional[str] = None  # Trial用

class ChatResponse(BaseModel):
    response: str
    model_used: str
    session_id: Optional[int] = None
    session_token: Optional[str] = None  # Trial用
    trial_messages_remaining: Optional[int] = None  # Trial用

class CompletionRequest(BaseModel):
    prompt: str
    model: Optional[str] = None

# インスタンス作成
prompt_guard = PromptGuard()
ollama_client = OllamaClient()
# 新しいサービスインスタンス（段階的移行用）
chat_service = ChatService()

@router.post("/chat/authenticated", response_model=ChatResponse)
async def authenticated_chat(
    request: ChatRequest,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user_from_token_required_dependency)
):
    """認証必須チャット API"""
    try:
        # 認証済みユーザー専用処理（既存ロジックを再利用）
        result = await chat_service.process_chat_message(
            message=request.message,
            model=request.model,
            session_id=request.session_id,
            session_token=None,  # 認証済みユーザーはsession_token不要
            current_user=current_user,
            trial_session_id=None,  # 認証済みユーザーは不要
            db=db
        )
        
        return ChatResponse(
            response=result["response"],
            model_used=result["model_used"],
            session_id=result.get("session_id"),
            session_token=None,  # 認証済みユーザーは返さない
            trial_messages_remaining=None  # 認証済みユーザーは無制限
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat/authenticated/stream")
async def authenticated_chat_stream(
    request: ChatRequest,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user_from_token_required_dependency)
):
    """認証必須ストリーミングチャット API"""
    try:
        async def generate_stream():
            async for chunk in chat_service.process_streaming_chat(
                message=request.message,
                model=request.model,
                session_id=request.session_id,
                current_user=current_user,
                trial_session_id=None,
                db=db
            ):
                yield chunk
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_user_from_token_optional_dependency)
):
    """チャット API（Trial対応 - 認証オプショナル）"""
    try:
        from fastapi import Response
        
        # Trialセッション処理（未ログインユーザーのみ）
        trial_session_id = None
        if not current_user:
            trial_session_id = http_request.cookies.get("trial_session_id")
            if not trial_session_id:
                trial_session_id = trial_service.generate_session_id()
        
        # 新しいサービス経由で処理（Trial対応）
        result = await chat_service.process_chat_message(
            message=request.message,
            model=request.model,
            session_id=request.session_id,
            session_token=request.session_token,
            current_user=current_user,
            trial_session_id=trial_session_id,
            db=db
        )
        
        response_data = ChatResponse(
            response=result["response"],
            model_used=result["model_used"],
            session_id=result.get("session_id"),
            session_token=result.get("session_token"),
            trial_messages_remaining=result.get("trial_messages_remaining")
        )
        
        # 新規Trialセッションの場合はCookieをセット
        if not current_user and not http_request.cookies.get("trial_session_id"):
            response = Response(
                content=response_data.model_dump_json(),
                media_type="application/json"
            )
            response.set_cookie(
                key="trial_session_id",
                value=trial_session_id,
                max_age=7 * 24 * 60 * 60,  # 7日
                httponly=True,
                samesite="lax"
            )
            return response
        
        return response_data
        
    except ValueError as e:
        # プロンプトガードエラーまたは制限エラー
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_user_from_token_optional_dependency)
):
    """ストリーミングチャット API（Trial対応 - 認証オプショナル）"""
    try:
        # Trial セッションID取得
        trial_session_id = None
        if not current_user:
            trial_session_id = http_request.cookies.get("trial_session_id")
            if not trial_session_id:
                trial_session_id = trial_service.generate_session_id()
        
        async def generate_stream():
            async for chunk in chat_service.process_streaming_chat(
                message=request.message,
                model=request.model,
                session_id=request.session_id,
                current_user=current_user,
                trial_session_id=trial_session_id,
                db=db
            ):
                yield chunk
        
        response = StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
        
        # 新規Trialセッションの場合はCookie設定
        if not current_user and not http_request.cookies.get("trial_session_id"):
            response.set_cookie(
                key="trial_session_id",
                value=trial_session_id,
                max_age=7 * 24 * 60 * 60,
                httponly=True,
                samesite="lax"
            )
        
        return response
        
    except ValueError as e:
        # プロンプトガードエラー
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/completion")
async def completion(
    request: CompletionRequest,
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_user_from_token_optional_dependency)
):
    """テキスト補完 API"""
    try:
        # 新しいサービス経由で処理（段階的移行）
        result = await chat_service.process_completion(
            prompt=request.prompt,
            model=request.model
        )
        return result
        
    except ValueError as e:
        # プロンプトガードエラー
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models")
async def list_models():
    """利用可能なモデル一覧"""
    try:
        # 新しいサービス経由で取得（段階的移行）
        models = chat_service.get_available_models()
        from ..config import settings
        return {
            "models": models,
            "default_model": settings.default_model
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/trial/start")
async def start_trial():
    """Trial セッション開始"""
    try:
        session_token = trial_service.create_session()
        return {
            "session_token": session_token,
            "messages_remaining": 30
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trial/status/{session_token}")
async def get_trial_status(session_token: str):
    """Trial セッション状態確認（廃止予定）"""
    try:
        session_data = trial_service.get_session(session_token)
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "messages_used": session_data["message_count"],
            "messages_remaining": 30 - session_data["message_count"],
            "limit_reached": session_data["message_count"] >= 30
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trial/messages")
async def get_trial_messages(http_request: Request):
    """セッションIDベースTrial履歴取得"""
    try:
        from fastapi import Response
        
        # Cookieからセッションを取得または生成
        session_id = http_request.cookies.get("trial_session_id")
        if not session_id:
            session_id = trial_service.generate_session_id()
        
        messages = trial_service.get_messages(session_id)
        remaining = trial_service.get_remaining_messages(session_id)
        
        response_data = {
            "messages": messages,
            "messages_remaining": remaining,
            "limit_reached": remaining <= 0
        }
        
        # 新規セッションの場合はCookieをセット
        if not http_request.cookies.get("trial_session_id"):
            response = Response(content=json.dumps(response_data), media_type="application/json")
            response.set_cookie(
                key="trial_session_id",
                value=session_id,
                max_age=7 * 24 * 60 * 60,  # 7日
                httponly=True,
                samesite="lax"
            )
            return response
        
        return response_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/trial/migrate")
async def migrate_trial_to_session(
    http_request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Trial履歴を認証済みセッションに移行"""
    try:
        # Cookieからセッションを取得
        session_id = http_request.cookies.get("trial_session_id")
        if not session_id:
            return {"session_id": None, "migrated_count": 0}
        
        trial_messages = trial_service.get_messages(session_id)
        
        if not trial_messages:
            return {"session_id": None, "migrated_count": 0}
        
        # 新しいセッションを作成して履歴を移行
        from ..services.message_service import MessageService
        message_service = MessageService()
        
        session_id_db = await message_service.create_session_with_trial_history(
            user=current_user,
            trial_messages=trial_messages,
            db=db
        )
        
        # 移行成功後にセッションデータを削除
        try:
            trial_service.delete_session(session_id)
        except Exception as e:
            # 削除失敗時はログ出力のみ（移行処理は成功として継続）
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Failed to delete trial data for session {session_id}: {e}")
        
        return {
            "session_id": session_id_db,
            "migrated_count": len(trial_messages)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_chat_history(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """チャット履歴取得（認証必須）"""
    try:
        # 新しいサービス経由で取得（段階的移行）
        history = chat_service.get_chat_history(
            user=current_user,
            db=db,
            limit=limit
        )
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

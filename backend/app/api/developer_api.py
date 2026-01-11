from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import time
import uuid

from ..database import get_db
from ..models import User
from ..api.api_auth import get_user_from_api_key
from ..services.chat_processing_service import chat_processing_service

router = APIRouter()

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant" or "system"
    content: str

class OpenAIChatRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    stream: Optional[bool] = False
    temperature: Optional[float] = None

class ChatChoice(BaseModel):
    index: int
    message: ChatMessage
    finish_reason: str = "stop"

class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

class OpenAIChatResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatChoice]
    usage: Usage

@router.post("/chat/completions/legacy", response_model=OpenAIChatResponse)
async def chat_completions_legacy(
    request: OpenAIChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user_from_api_key)
):
    """OpenAI互換チャットAPI"""
    try:
        # メッセージを結合（簡易実装）
        user_messages = [msg.content for msg in request.messages if msg.role == "user"]
        if not user_messages:
            raise HTTPException(status_code=400, detail="No user messages found")
        
        # 最後のユーザーメッセージを使用
        content = user_messages[-1]
        
        # 共通処理サービス使用
        result = await chat_processing_service.process_message(
            content=content,
            model=request.model,
            user=current_user
        )
        
        # OpenAI形式のレスポンス作成
        response_message = ChatMessage(
            role="assistant",
            content=result["content"]
        )
        
        choice = ChatChoice(
            index=0,
            message=response_message,
            finish_reason="stop"
        )
        
        return OpenAIChatResponse(
            id=f"chatcmpl-{uuid.uuid4().hex[:29]}",
            created=int(time.time()),
            model=result["model_used"],
            choices=[choice],
            usage=Usage()  # 簡易実装：使用量は0で返す
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models/legacy")
async def list_models_legacy(
    current_user: User = Depends(get_user_from_api_key)
):
    """利用可能なモデル一覧（OpenAI互換）"""
    try:
        models = chat_processing_service.get_available_models()
        
        # OpenAI形式に変換
        model_objects = []
        for model in models:
            model_objects.append({
                "id": model,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "ollama"
            })
        
        return {
            "object": "list",
            "data": model_objects
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

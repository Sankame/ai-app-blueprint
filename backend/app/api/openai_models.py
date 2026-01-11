from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
import time

from ..database import get_db
from ..models import User
from ..api.api_auth import get_user_from_api_key
from ..services.chat_processing_service import chat_processing_service

router = APIRouter()

class Model(BaseModel):
    id: str
    object: str = "model"
    created: int
    owned_by: str

class ModelList(BaseModel):
    object: str = "list"
    data: List[Model]

@router.get("/models", response_model=ModelList)
async def list_models(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user_from_api_key)
):
    """OpenAI完全互換モデル一覧API"""
    try:
        from ..config.settings import settings
        
        # 実際のOllamaモデル一覧を取得
        models = chat_processing_service.get_available_models()
        
        # OpenAI形式に変換
        model_objects = []
        
        # エイリアスモデル（gpt-4等）を追加
        for alias_model in settings.model_alias_mapping.keys():
            model_objects.append(Model(
                id=alias_model,
                object="model",
                created=int(time.time()),
                owned_by="openai"
            ))
        
        # 実際のOllamaモデルを追加
        for model in models:
            model_objects.append(Model(
                id=model,
                object="model",
                created=int(time.time()),
                owned_by="ollama"
            ))
        
        return ModelList(data=model_objects)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models/{model_id}", response_model=Model)
async def retrieve_model(
    model_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user_from_api_key)
):
    """OpenAI完全互換モデル取得API"""
    try:
        from ..config.settings import settings
        
        # エイリアスモデルの場合
        if model_id in settings.model_alias_mapping:
            return Model(
                id=model_id,
                object="model",
                created=int(time.time()),
                owned_by="openai"
            )
        
        # 実際のOllamaモデルの場合
        models = chat_processing_service.get_available_models()
        
        if model_id not in models:
            raise HTTPException(status_code=404, detail="Model not found")
        
        return Model(
            id=model_id,
            object="model",
            created=int(time.time()),
            owned_by="ollama"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

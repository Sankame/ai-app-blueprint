from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Union, Dict, Any
import time
import uuid
import json
import logging
import traceback

from ..database import get_db
from ..models import User
from ..api.api_auth import get_user_from_api_key
from ..services.chat_processing_service import chat_processing_service
from ..services.tool_service import tool_service

router = APIRouter()
logger = logging.getLogger(__name__)

# OpenAI互換スキーマ
class ChatMessage(BaseModel):
    role: str  # "system", "user", "assistant"
    content: Union[str, List[Dict[str, Any]], None]  # OpenAI完全互換：文字列、配列、またはNone
    name: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    stream: Optional[bool] = False
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    max_tokens: Optional[int] = None
    stop: Optional[Union[str, List[str]]] = None
    presence_penalty: Optional[float] = None
    frequency_penalty: Optional[float] = None
    logit_bias: Optional[Dict[str, float]] = None
    user: Optional[str] = None
    tools: Optional[List[Dict[str, Any]]] = None
    tool_choice: Optional[Union[str, Dict[str, Any]]] = None

class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

class ChatChoice(BaseModel):
    index: int
    message: ChatMessage
    finish_reason: str

class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatChoice]
    usage: Usage

class ChatCompletionChunk(BaseModel):
    id: str
    object: str = "chat.completion.chunk"
    created: int
    model: str
    choices: List[Dict[str, Any]]

@router.post("/chat/completions")
async def create_chat_completion(
    request: ChatCompletionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user_from_api_key)
):
    """OpenAI完全互換チャット補完API"""
    try:
        # モデル名マッピング（Cursor等のクライアント互換性のため）
        from ..config.settings import settings
        original_model = request.model
        actual_model = settings.model_alias_mapping.get(request.model, request.model)
        
        print(f"DEBUG: Model mapping: {original_model} -> {actual_model}")
        
        # メッセージをdict形式に変換し、contentを文字列に統一
        messages = []
        for msg in request.messages:
            # contentが配列の場合は文字列に変換
            if isinstance(msg.content, list):
                # type="text"の部分のみを抽出して結合
                text_parts = []
                for part in msg.content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        text_parts.append(part.get("text", ""))
                content = "\n".join(text_parts)
            else:
                content = msg.content
            
            messages.append({"role": msg.role, "content": content})
        
        print(f"DEBUG: Processed messages: {messages}")
        
        if request.stream:
            # ストリーミングレスポンス
            return StreamingResponse(
                _generate_stream_response(request, messages, current_user, actual_model, original_model),
                media_type="text/plain",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive"
                }
            )
        else:
            # ツール判定: toolsパラメータがない場合、LLMに判定させる
            if not request.tools:
                from ..services.tool_detector import tool_detector
                from ..config.default_tools import DEFAULT_TOOLS
                
                if await tool_detector.should_use_tools(messages, actual_model):
                    print(f"DEBUG: Auto-enabling tools based on LLM detection")
                    request.tools = DEFAULT_TOOLS
            
            # ツールが指定されている場合はFunction Calling処理
            if request.tools:
                return await _handle_function_calling(request, messages, current_user, actual_model, original_model)
            
            # 通常のレスポンス（既存処理）
            result = await chat_processing_service.process_openai_messages(
                messages=messages,
                model=actual_model,
                temperature=request.temperature,
                top_p=request.top_p,
                stream=False,
                user=current_user
            )
            
            # OpenAI形式のレスポンス作成
            response_message = ChatMessage(
                role="assistant",
                content=result["content"],
                tool_calls=None
            )
            
            choice = ChatChoice(
                index=0,
                message=response_message,
                finish_reason="stop"
            )
            
            return ChatCompletionResponse(
                id=f"chatcmpl-{uuid.uuid4().hex[:29]}",
                created=int(time.time()),
                model=original_model,
                choices=[choice],
                usage=Usage(**result["usage"])
            )
            
    except ValueError as e:
        logger.error(f"ValueError in create_chat_completion: {e}")
        logger.debug(traceback.format_exc())
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Exception in create_chat_completion: {e}")
        logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

async def _generate_stream_response(request: ChatCompletionRequest, messages: List[Dict], user: User, actual_model: str, original_model: str):
    """ストリーミングレスポンス生成"""
    completion_id = f"chatcmpl-{uuid.uuid4().hex[:29]}"
    created = int(time.time())
    
    try:
        # 最後のユーザーメッセージを取得
        user_messages = [msg["content"] for msg in messages if msg["role"] == "user"]
        if not user_messages:
            raise ValueError("No user messages found")
        
        content = user_messages[-1]
        
        # ストリーミング開始
        async for chunk in chat_processing_service.process_streaming_message(
            content=content,
            model=actual_model,
            user=user
        ):
            # OpenAI形式のチャンクを作成
            chunk_data = {
                "id": completion_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": original_model,
                "choices": [{
                    "index": 0,
                    "delta": {"content": chunk},
                    "finish_reason": None
                }]
            }
            
            yield f"data: {json.dumps(chunk_data)}\n\n"
        
        # 終了チャンク
        final_chunk = {
            "id": completion_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": original_model,
            "choices": [{
                "index": 0,
                "delta": {},
                "finish_reason": "stop"
            }]
        }
        
        yield f"data: {json.dumps(final_chunk)}\n\n"
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        logger.error(f"Exception in _generate_stream_response: {e}")
        logger.debug(traceback.format_exc())
        # エラーチャンク
        error_chunk = {
            "error": {
                "message": str(e),
                "type": "server_error"
            }
        }
        yield f"data: {json.dumps(error_chunk)}\n\n"

async def _handle_function_calling(request: ChatCompletionRequest, messages: List[Dict], user: User, actual_model: str, original_model: str):
    """Function Calling処理（Ollama tool calling API使用）"""
    try:
        from ..llm.ollama_client import OllamaClient
        
        # Ollamaにtoolsとmessagesをそのまま渡す
        ollama_client = OllamaClient()
        
        # OpenAI形式のtoolsをOllama形式に変換
        ollama_tools = []
        for tool in request.tools:
            ollama_tools.append({
                "type": "function",
                "function": {
                    "name": tool["function"]["name"],
                    "description": tool["function"].get("description", ""),
                    "parameters": tool["function"].get("parameters", {})
                }
            })
        
        print(f"DEBUG: Original model: {original_model}, Actual model: {actual_model}")
        print(f"DEBUG: Request tools count: {len(request.tools)}")
        print(f"DEBUG: Ollama tools: {json.dumps(ollama_tools, indent=2)}")
        print(f"DEBUG: Messages: {json.dumps(messages, indent=2)}")
        
        # Ollamaにtoolsを渡してLLMに判断させる
        response = await ollama_client.chat_with_context(
            messages=messages,
            model=actual_model,
            tools=ollama_tools
        )
        
        print(f"DEBUG: Ollama response type: {type(response)}")
        print(f"DEBUG: Ollama response: {json.dumps(response, indent=2) if isinstance(response, dict) else response}")
        
        # Ollamaのレスポンスを解析
        message = response.get("message", {})
        tool_calls = message.get("tool_calls")
        
        if tool_calls:
            # LLMがツール使用を決定した場合
            openai_tool_calls = []
            for tc in tool_calls:
                tool_call_id = f"call_{uuid.uuid4().hex[:10]}"
                openai_tool_calls.append({
                    "id": tool_call_id,
                    "type": "function",
                    "function": {
                        "name": tc["function"]["name"],
                        "arguments": json.dumps(tc["function"]["arguments"])
                    }
                })
            
            response_message = ChatMessage(
                role="assistant",
                content=message.get("content"),
                tool_calls=openai_tool_calls
            )
            
            choice = ChatChoice(
                index=0,
                message=response_message,
                finish_reason="tool_calls"
            )
        else:
            # LLMがツール不要と判断した場合
            response_message = ChatMessage(
                role="assistant",
                content=message.get("content", ""),
                tool_calls=None
            )
            
            choice = ChatChoice(
                index=0,
                message=response_message,
                finish_reason="stop"
            )
        
        return ChatCompletionResponse(
            id=f"chatcmpl-{uuid.uuid4().hex[:29]}",
            created=int(time.time()),
            model=original_model,
            choices=[choice],
            usage=Usage(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        )
        
    except Exception as e:
        logger.error(f"Exception in _handle_function_calling: {e}")
        logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

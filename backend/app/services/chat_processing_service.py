from typing import Optional, Dict, Any, AsyncGenerator, List
from sqlalchemy.orm import Session
from ..models import User
from ..security.prompt_guard import PromptGuard
from ..llm.ollama_client import OllamaClient

class ChatProcessingService:
    def __init__(self):
        self.prompt_guard = PromptGuard()
        self.ollama_client = OllamaClient()
    
    async def process_message(
        self,
        content: str,
        model: Optional[str] = None,
        user: Optional[User] = None,
        context_messages: Optional[list] = None
    ) -> Dict[str, Any]:
        """共通のメッセージ処理ロジック"""
        # プロンプトガード検証
        if not self.prompt_guard.is_safe(content):
            raise ValueError("Potentially harmful content detected")
        
        # デフォルトモデル設定
        if not model:
            model = "phi3:mini"
        
        # 文脈がある場合は文脈付きチャット、ない場合は単発生成
        if context_messages:
            # 空のcontentを持つメッセージを除外
            filtered_messages = [
                msg for msg in context_messages 
                if msg.get("content") and msg["content"].strip()
            ]
            # 既存の文脈に新しいメッセージを追加
            messages = filtered_messages + [{"role": "user", "content": content}]
            response = await self.ollama_client.chat_with_context(
                messages=messages,
                model=model
            )
        else:
            # 文脈なしの単発生成
            response = await self.ollama_client.generate(
                model=model,
                prompt=content
            )
        
        return {
            "content": response,
            "model_used": model
        }
    
    async def process_openai_messages(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        stream: bool = False,
        user: Optional[User] = None
    ) -> Dict[str, Any]:
        """OpenAI互換のメッセージ処理"""
        # 最後のユーザーメッセージを取得
        user_messages = [msg["content"] for msg in messages if msg["role"] == "user"]
        if not user_messages:
            raise ValueError("No user messages found")
        
        content = user_messages[-1]
        
        # プロンプトガード検証
        if not self.prompt_guard.is_safe(content):
            raise ValueError("Potentially harmful content detected")
        
        # デフォルトモデル設定
        if not model:
            model = "phi3:mini"
        
        # Ollama呼び出し（パラメータは将来対応）
        response = await self.ollama_client.generate(
            model=model,
            prompt=content
        )
        
        # トークン数概算
        prompt_tokens = int(len(content.split()) * 1.3)
        completion_tokens = int(len(response.split()) * 1.3)
        total_tokens = prompt_tokens + completion_tokens
        
        return {
            "content": response,
            "model_used": model,
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens
            }
        }
    
    async def process_streaming_message(
        self,
        content: str,
        model: Optional[str] = None,
        user: Optional[User] = None,
        context_messages: Optional[list] = None
    ) -> AsyncGenerator[str, None]:
        """共通のストリーミング処理ロジック（文脈対応）"""
        # プロンプトガード検証
        if not self.prompt_guard.is_safe(content):
            raise ValueError("Potentially harmful content detected")
        
        # デフォルトモデル設定
        if not model:
            model = "phi3:mini"
        
        # 文脈がある場合
        if context_messages:
            filtered_messages = [
                msg for msg in context_messages 
                if msg.get("content") and msg["content"].strip()
            ]
            messages = filtered_messages + [{"role": "user", "content": content}]
            
            async for chunk in self.ollama_client.stream_chat_with_context(
                messages=messages,
                model=model
            ):
                yield chunk
        else:
            # 文脈なし（既存ロジック）
            async for chunk in self.ollama_client.stream_chat(
                message=content,
                model=model
            ):
                yield chunk
    
    def get_available_models(self) -> list:
        """利用可能なモデル一覧を取得"""
        return self.ollama_client.list_models()

# シングルトンインスタンス
chat_processing_service = ChatProcessingService()

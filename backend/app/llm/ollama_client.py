import ollama
from typing import Dict, Any, AsyncGenerator
import logging
import traceback
from ..config import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.client = ollama.Client(host=self.base_url)
        self.default_model = settings.default_model
    
    async def chat_with_context(self, messages: list, model: str = None, tools: list = None) -> Dict[str, Any]:
        """文脈付きチャット形式でLLMと対話"""
        try:
            model_name = model or self.default_model
            
            payload = {
                "model": model_name,
                "messages": messages
            }
            
            # toolsが指定されている場合のみ追加
            if tools:
                payload["tools"] = tools
            
            response = self.client.chat(**payload)
            
            # tools指定時はレスポンス全体を返す（tool_callsを含む可能性があるため）
            if tools:
                return response
            
            # 既存の動作を維持：文字列のみ返す
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"Ollama chat_with_context failed: {e}")
            logger.debug(traceback.format_exc())
            raise Exception(f"Ollama context chat error: {str(e)}")
    
    async def chat(self, message: str, model: str = None) -> str:
        """チャット形式でLLMと対話"""
        try:
            model_name = model or self.default_model
            
            response = self.client.chat(
                model=model_name,
                messages=[
                    {
                        'role': 'user',
                        'content': message,
                    },
                ]
            )
            
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"Ollama chat failed: {e}")
            logger.debug(traceback.format_exc())
            raise Exception(f"Ollama chat error: {str(e)}")
    
    async def generate(self, prompt: str, model: str = None) -> str:
        """テキスト生成"""
        try:
            model_name = model or self.default_model
            
            response = self.client.generate(
                model=model_name,
                prompt=prompt
            )
            
            return response['response']
            
        except Exception as e:
            logger.error(f"Ollama generate failed: {e}")
            logger.debug(traceback.format_exc())
            raise Exception(f"Ollama generate error: {str(e)}")
    
    async def stream_chat(self, message: str, model: str = None) -> AsyncGenerator[str, None]:
        """ストリーミングチャット"""
        try:
            model_name = model or self.default_model
            
            stream = self.client.chat(
                model=model_name,
                messages=[
                    {
                        'role': 'user',
                        'content': message,
                    },
                ],
                stream=True
            )
            
            for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    yield chunk['message']['content']
                    
        except Exception as e:
            logger.error(f"Ollama stream_chat failed: {e}")
            logger.debug(traceback.format_exc())
            raise Exception(f"Ollama stream error: {str(e)}")
    
    async def stream_chat_with_context(self, messages: list, model: str = None) -> AsyncGenerator[str, None]:
        """文脈付きストリーミングチャット"""
        try:
            model_name = model or self.default_model
            
            stream = self.client.chat(
                model=model_name,
                messages=messages,
                stream=True
            )
            
            for chunk in stream:
                if 'message' in chunk and 'content' in chunk['message']:
                    yield chunk['message']['content']
                    
        except Exception as e:
            logger.error(f"Ollama stream_chat_with_context failed: {e}")
            logger.debug(traceback.format_exc())
            raise Exception(f"Ollama stream error: {str(e)}")
    
    def list_models(self) -> list:
        """利用可能なモデル一覧を取得"""
        try:
            response = self.client.list()
            return [model['name'] for model in response['models']]
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            logger.debug(traceback.format_exc())
            raise Exception(f"Failed to list models: {str(e)}")
    
    def pull_model(self, model_name: str):
        """モデルをダウンロード"""
        try:
            self.client.pull(model_name)
            return f"Model {model_name} pulled successfully"
        except Exception as e:
            logger.error(f"Failed to pull model {model_name}: {e}")
            logger.debug(traceback.format_exc())
            raise Exception(f"Failed to pull model {model_name}: {str(e)}")

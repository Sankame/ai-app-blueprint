"""
ツール判定サービス
LLMを使用してメッセージからツール使用の必要性を判定
"""
from typing import List, Dict
from ..llm.ollama_client import OllamaClient

# ツール判定用プロンプト
TOOL_DETECTION_PROMPT = """You are a tool usage analyzer. Determine if the user's request requires using tools.

Tools are needed for:
- Creating, writing, or modifying files
- Reading file contents
- Executing commands
- Searching or listing files

User's latest message: "{user_message}"

Answer with ONLY "yes" or "no". No explanation needed."""


class ToolDetector:
    def __init__(self):
        self.ollama_client = OllamaClient()
    
    async def should_use_tools(self, messages: List[Dict], model: str = None) -> bool:
        """
        LLMにメッセージを渡して、ツールが必要か判定させる
        
        Args:
            messages: ユーザーとの会話履歴
            model: 使用するモデル（省略時はデフォルト）
            
        Returns:
            bool: ツールが必要ならTrue
        """
        try:
            # 最後のユーザーメッセージを取得
            user_messages = [msg["content"] for msg in messages if msg["role"] == "user"]
            if not user_messages:
                return False
            
            last_user_message = user_messages[-1]
            
            # LLMに判定を依頼
            detection_prompt = TOOL_DETECTION_PROMPT.format(user_message=last_user_message)
            
            response = await self.ollama_client.chat(
                message=detection_prompt,
                model=model
            )
            
            # レスポンスを解析
            response_lower = response.strip().lower()
            
            print(f"DEBUG: Tool detection - User message: {last_user_message[:100]}...")
            print(f"DEBUG: Tool detection - LLM response: {response_lower}")
            
            return "yes" in response_lower
            
        except Exception as e:
            print(f"ERROR: Tool detection failed: {str(e)}")
            # エラー時は安全側に倒してツールを使わない
            return False


# シングルトンインスタンス
tool_detector = ToolDetector()

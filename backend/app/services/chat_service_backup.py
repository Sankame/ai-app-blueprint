from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import json

from ..models import User, ChatHistory, ChatSession, Message
from ..security.prompt_guard import PromptGuard
from ..llm.ollama_client import OllamaClient


class ChatService:
    """チャット関連のビジネスロジックを管理するサービスクラス"""
    
    def __init__(self):
        self.prompt_guard = PromptGuard()
        self.ollama_client = OllamaClient()
    
    async def process_chat_message(
        self,
        message: str,
        model: Optional[str] = None,
        session_id: Optional[int] = None,
        current_user: Optional[User] = None,
        db: Session = None
    ) -> Dict[str, Any]:
        """
        チャットメッセージを処理する
        
        Args:
            message: ユーザーのメッセージ
            model: 使用するモデル名
            session_id: セッションID（オプション）
            current_user: 現在のユーザー（オプション）
            db: データベースセッション
            
        Returns:
            Dict: レスポンス、使用モデル、セッションIDを含む辞書
            
        Raises:
            ValueError: 不正なプロンプトの場合
            Exception: その他のエラー
        """
        # プロンプトガードでチェック
        if not self.prompt_guard.is_safe(message):
            raise ValueError(f"Unsafe prompt: {self.prompt_guard.get_violation_reason(message)}")
        
        # プロンプトをサニタイズ
        sanitized_message = self.prompt_guard.sanitize_prompt(message)
        
        # LLMに送信
        response = await self.ollama_client.chat(
            message=sanitized_message,
            model=model
        )
        
        model_used = model or self.ollama_client.default_model
        result_session_id = None
        
        # チャット履歴を保存（ユーザーがログインしている場合）
        if current_user and db:
            result_session_id = await self._save_chat_history(
                user=current_user,
                session_id=session_id,
                user_message=sanitized_message,
                assistant_response=response,
                model_used=model_used,
                db=db
            )
        
        return {
            "response": response,
            "model_used": model_used,
            "session_id": result_session_id
        }
    
    async def process_streaming_chat(
        self,
        message: str,
        model: Optional[str] = None,
        session_id: Optional[int] = None,
        current_user: Optional[User] = None,
        db: Session = None
    ):
        """
        ストリーミングチャットを処理する
        
        Args:
            message: ユーザーのメッセージ
            model: 使用するモデル名
            session_id: セッションID（オプション）
            current_user: 現在のユーザー（オプション）
            db: データベースセッション
            
        Yields:
            str: ストリーミングデータ
        """
        # プロンプトガードでチェック
        if not self.prompt_guard.is_safe(message):
            raise ValueError(f"Unsafe prompt: {self.prompt_guard.get_violation_reason(message)}")
        
        # プロンプトをサニタイズ
        sanitized_message = self.prompt_guard.sanitize_prompt(message)
        
        full_response = ""
        async for chunk in self.ollama_client.stream_chat(
            message=sanitized_message,
            model=model
        ):
            full_response += chunk
            yield f"data: {json.dumps({'chunk': chunk})}\n\n"
        
        # ストリーミング終了後にチャット履歴を保存
        if current_user and db:
            model_used = model or self.ollama_client.default_model
            await self._save_chat_history(
                user=current_user,
                session_id=session_id,
                user_message=sanitized_message,
                assistant_response=full_response,
                model_used=model_used,
                db=db
            )
        
        yield f"data: {json.dumps({'done': True})}\n\n"
    
    async def process_completion(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: Optional[int] = 1000
    ) -> Dict[str, Any]:
        """
        テキスト補完を処理する
        
        Args:
            prompt: プロンプト
            model: 使用するモデル名
            max_tokens: 最大トークン数
            
        Returns:
            Dict: レスポンスと使用モデルを含む辞書
        """
        # プロンプトガードでチェック
        if not self.prompt_guard.is_safe(prompt):
            raise ValueError(f"Unsafe prompt: {self.prompt_guard.get_violation_reason(prompt)}")
        
        # プロンプトをサニタイズ
        sanitized_prompt = self.prompt_guard.sanitize_prompt(prompt)
        
        # LLMに送信
        response = await self.ollama_client.generate(
            prompt=sanitized_prompt,
            model=model
        )
        
        model_used = model or self.ollama_client.default_model
        
        return {
            "response": response,
            "model_used": model_used
        }
    
    async def _save_chat_history(
        self,
        user: User,
        session_id: Optional[int],
        user_message: str,
        assistant_response: str,
        model_used: str,
        db: Session
    ) -> int:
        """
        チャット履歴をデータベースに保存する
        
        Args:
            user: ユーザー
            session_id: セッションID（オプション）
            user_message: ユーザーメッセージ
            assistant_response: アシスタントの応答
            model_used: 使用したモデル
            db: データベースセッション
            
        Returns:
            int: セッションID
        """
        # セッション管理
        if session_id:
            # 既存セッションの確認
            session = db.query(ChatSession).filter(
                ChatSession.id == session_id,
                ChatSession.user_id == user.id
            ).first()
            if not session:
                raise ValueError("Session not found")
        else:
            # 新しいセッションを作成
            session = ChatSession(
                user_id=user.id,
                title=user_message[:50] + "..." if len(user_message) > 50 else user_message
            )
            db.add(session)
            db.commit()
            db.refresh(session)
        
        # ユーザーメッセージを保存
        user_msg = Message(
            session_id=session.id,
            role="user",
            content=user_message
        )
        db.add(user_msg)
        
        # アシスタントの応答を保存
        assistant_msg = Message(
            session_id=session.id,
            role="assistant",
            content=assistant_response,
            model_used=model_used
        )
        db.add(assistant_msg)
        
        # 旧形式の履歴も保存（後方互換性）
        chat_history = ChatHistory(
            user_id=user.id,
            message=user_message,
            response=assistant_response,
            model_used=model_used
        )
        db.add(chat_history)
        db.commit()
        
        return session.id
    
    def get_available_models(self) -> list:
        """
        利用可能なモデル一覧を取得する
        
        Returns:
            list: モデル名のリスト
        """
        return self.ollama_client.list_models()
    
    def get_chat_history(self, user: User, db: Session, limit: int = 50) -> list:
        """
        ユーザーのチャット履歴を取得する
        
        Args:
            user: ユーザー
            db: データベースセッション
            limit: 取得件数制限
            
        Returns:
            list: チャット履歴のリスト
        """
        history = db.query(ChatHistory).filter(
            ChatHistory.user_id == user.id
        ).order_by(ChatHistory.created_at.desc()).limit(limit).all()
        
        return [
            {
                "id": h.id,
                "message": h.message,
                "response": h.response,
                "model_used": h.model_used,
                "created_at": h.created_at
            } for h in history
        ]

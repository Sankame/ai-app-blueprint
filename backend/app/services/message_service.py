"""
メッセージとセッションの管理サービス
ChatServiceから履歴管理機能を分離
"""
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from ..models import User, ChatSession, Message
import logging

logger = logging.getLogger(__name__)

class MessageService:
    """メッセージとセッション管理を担当するサービスクラス"""
    
    def __init__(self):
        pass
    
    async def save_chat_history(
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
        try:
            # セッション管理
            if session_id:
                # 既存セッションの確認
                session = db.query(ChatSession).filter(
                    ChatSession.id == session_id,
                    ChatSession.user_id == user.id
                ).first()
                if not session:
                    raise ValueError("Session not found")
                
                # デフォルトタイトルの場合、最初のメッセージでタイトルを更新
                if session.title == "新しいチャット":
                    session.title = user_message[:50] + "..." if len(user_message) > 50 else user_message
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
            
            # データベースにコミット
            db.commit()
            
            logger.debug(f"Chat history saved for user {user.id}, session {session.id}")
            return session.id
            
        except Exception as e:
            logger.error(f"Failed to save chat history: {str(e)}")
            db.rollback()
            raise
    
    def get_session_context(self, session_id: int, user_id: int, db: Session) -> List[Dict[str, str]]:
        """
        セッション内の全メッセージを文脈として取得する
        
        Args:
            session_id: セッションID
            user_id: ユーザーID（セキュリティチェック用）
            db: データベースセッション
            
        Returns:
            List[Dict[str, str]]: メッセージリスト（role, content）
        """
        try:
            # セッションの所有者確認
            session = db.query(ChatSession).filter(
                ChatSession.id == session_id,
                ChatSession.user_id == user_id
            ).first()
            if not session:
                raise ValueError("Session not found or access denied")
            
            # セッション内の全メッセージを時系列順で取得
            messages = db.query(Message).filter(
                Message.session_id == session_id
            ).order_by(Message.created_at.asc()).all()
            
            return [
                {
                    "role": msg.role,
                    "content": msg.content
                } for msg in messages
            ]
            
        except Exception as e:
            logger.error(f"Failed to get session context: {str(e)}")
            raise
    
    def get_chat_history(self, user: User, db: Session, limit: int = 50) -> List[Dict[str, Any]]:
        """
        ユーザーのチャット履歴を取得する（Messagesテーブル中心）
        
        Args:
            user: ユーザー
            db: データベースセッション
            limit: 取得件数制限
            
        Returns:
            List[Dict[str, Any]]: チャット履歴のリスト
        """
        try:
            # Messagesテーブルから履歴を取得（新形式）
            sessions_with_messages = db.query(ChatSession).filter(
                ChatSession.user_id == user.id
            ).order_by(ChatSession.updated_at.desc()).limit(limit).all()
            
            result = []
            for session in sessions_with_messages:
                # 各セッションの最初のユーザーメッセージとアシスタントの応答を取得
                user_message = db.query(Message).filter(
                    Message.session_id == session.id,
                    Message.role == "user"
                ).order_by(Message.created_at.asc()).first()
                
                assistant_message = db.query(Message).filter(
                    Message.session_id == session.id,
                    Message.role == "assistant"
                ).order_by(Message.created_at.asc()).first()
                
                if user_message and assistant_message:
                    result.append({
                        "id": session.id,  # セッションIDを使用
                        "message": user_message.content,
                        "response": assistant_message.content,
                        "model_used": assistant_message.model_used,
                        "created_at": session.created_at
                    })
            
            logger.debug(f"Retrieved {len(result)} chat history records from Messages for user {user.id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to get chat history from Messages: {str(e)}")
            # フォールバック: 従来のChatHistoryテーブルから取得
            return self.get_chat_history_legacy(user, db, limit)
    
    def get_chat_history_legacy(self, user: User, db: Session, limit: int = 50) -> List[Dict[str, Any]]:
        """
        ユーザーのチャット履歴を取得する（ChatHistoryテーブル - レガシー）
        
        Args:
            user: ユーザー
            db: データベースセッション
            limit: 取得件数制限
            
        Returns:
            List[Dict[str, Any]]: チャット履歴のリスト
        """
        try:
            # ChatHistoryテーブルから直接クエリ（動的インポート）
            from ..models import ChatHistory
            
            history = db.query(ChatHistory).filter(
                ChatHistory.user_id == user.id
            ).order_by(ChatHistory.created_at.desc()).limit(limit).all()
            
            result = [
                {
                    "id": h.id,
                    "message": h.message,
                    "response": h.response,
                    "model_used": h.model_used,
                    "created_at": h.created_at
                } for h in history
            ]
            
            logger.debug(f"Retrieved {len(result)} chat history records from ChatHistory for user {user.id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to get legacy chat history: {str(e)}")
            raise
    
    def create_or_get_session(self, user: User, session_id: Optional[int], title: str, db: Session) -> ChatSession:
        """
        セッションを作成または取得する
        
        Args:
            user: ユーザー
            session_id: セッションID（オプション）
            title: セッションタイトル
            db: データベースセッション
            
        Returns:
            ChatSession: セッションオブジェクト
        """
        try:
            if session_id:
                # 既存セッションの確認
                session = db.query(ChatSession).filter(
                    ChatSession.id == session_id,
                    ChatSession.user_id == user.id
                ).first()
                if not session:
                    raise ValueError("Session not found")
                return session
            else:
                # 新しいセッションを作成
                session = ChatSession(
                    user_id=user.id,
                    title=title
                )
                db.add(session)
                db.commit()
                db.refresh(session)
                logger.debug(f"Created new session {session.id} for user {user.id}")
                return session
                
        except Exception as e:
            logger.error(f"Failed to create or get session: {str(e)}")
            db.rollback()
            raise
    
    def save_message(self, session_id: int, role: str, content: str, model_used: Optional[str], db: Session) -> Message:
        """
        メッセージを保存する
        
        Args:
            session_id: セッションID
            role: メッセージの役割（user/assistant）
            content: メッセージ内容
            model_used: 使用したモデル（オプション）
            db: データベースセッション
            
        Returns:
            Message: 保存されたメッセージオブジェクト
        """
        try:
            message = Message(
                session_id=session_id,
                role=role,
                content=content,
                model_used=model_used
            )
            db.add(message)
            db.commit()
            db.refresh(message)
            
            logger.debug(f"Saved message {message.id} for session {session_id}")
            return message
            
        except Exception as e:
            logger.error(f"Failed to save message: {str(e)}")
            db.rollback()
            raise
    
    async def create_session_with_trial_history(
        self,
        user: User,
        trial_messages: List[Dict],
        db: Session
    ) -> int:
        """
        Trial履歴を含む新しいセッションを作成
        
        Args:
            user: ユーザー
            trial_messages: Trial履歴メッセージ
            db: データベースセッション
            
        Returns:
            int: 作成されたセッションID
        """
        try:
            # Trial履歴から最初のユーザーメッセージを取得してタイトルに設定
            title = "Migrated from Trial"  # フォールバック
            for msg in trial_messages:
                if msg.get("role") == "user":
                    content = msg.get("content", "")
                    if content:
                        title = content[:50] + "..." if len(content) > 50 else content
                        break
            
            # 新しいセッションを作成
            session = ChatSession(
                user_id=user.id,
                title=title
            )
            db.add(session)
            db.flush()  # IDを取得するためにflush
            
            # Trial履歴をセッションに移行
            for msg in trial_messages:
                message = Message(
                    session_id=session.id,
                    role=msg["role"],
                    content=msg["content"]
                )
                db.add(message)
            
            db.commit()
            logger.info(f"Migrated {len(trial_messages)} trial messages to session {session.id}")
            return session.id
            
        except Exception as e:
            logger.error(f"Failed to create session with trial history: {str(e)}")
            db.rollback()
            raise

# シングルトンインスタンス
message_service = MessageService()

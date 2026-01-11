"""セッション移行サービス - Trial→ログイン後の引き継ぎ"""
from sqlalchemy.orm import Session
from typing import Optional
from ..models import User, ChatSession, Message
from .trial_service import trial_service
import logging

logger = logging.getLogger(__name__)

class SessionMigrationService:
    
    def migrate_trial_to_user(
        self, 
        session_token: str, 
        user: User, 
        db: Session
    ) -> Optional[int]:
        """
        TrialセッションをログインユーザーのDBセッションに移行
        
        Args:
            session_token: Trialセッショントークン
            user: ログインユーザー
            db: データベースセッション
            
        Returns:
            int: 新しいセッションID（移行成功時）
        """
        try:
            # Trialセッションデータ取得
            trial_data = trial_service.get_session(session_token)
            if not trial_data or not trial_data.get("messages"):
                return None
            
            # 新しいDBセッション作成
            db_session = ChatSession(
                user_id=user.id,
                title="Trial Chat"
            )
            db.add(db_session)
            db.flush()  # IDを取得するためflush
            
            # メッセージ移行
            for msg in trial_data["messages"]:
                db_message = Message(
                    session_id=db_session.id,
                    role=msg["role"],
                    content=msg["content"]
                )
                db.add(db_message)
            
            db.commit()
            
            # Trialセッション削除
            trial_service.delete_session(session_token)
            
            logger.info(f"Trial session {session_token} migrated to user {user.id}, new session {db_session.id}")
            return db_session.id
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to migrate trial session: {str(e)}")
            raise

session_migration_service = SessionMigrationService()

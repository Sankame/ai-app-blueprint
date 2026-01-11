"""
セッションサービス - チャットセッション管理
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models import ChatSession, Message
import logging

logger = logging.getLogger(__name__)

class SessionService:
    """チャットセッション管理を担当するサービスクラス"""
    
    def get_user_sessions(self, db: Session, user_id: int, limit: int = None, offset: int = 0) -> List[ChatSession]:
        """
        ユーザーのチャットセッション一覧を取得
        
        Args:
            db: データベースセッション
            user_id: ユーザーID
            limit: 取得件数制限（Noneの場合は全件）
            offset: 取得開始位置
            
        Returns:
            List[ChatSession]: セッション一覧
        """
        try:
            query = db.query(ChatSession).filter(
                ChatSession.user_id == user_id
            ).order_by(ChatSession.created_at.desc())
            
            if limit is not None:
                query = query.offset(offset).limit(limit)
            
            sessions = query.all()
            
            logger.debug(f"Found {len(sessions)} sessions for user {user_id} (limit={limit}, offset={offset})")
            return sessions
        except Exception as e:
            logger.error(f"Database error while fetching sessions for user {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Database error")
    
    def create_session(self, db: Session, user_id: int, title: str = "新しいチャット") -> ChatSession:
        """
        新しいチャットセッションを作成
        
        Args:
            db: データベースセッション
            user_id: ユーザーID
            title: セッションタイトル
            
        Returns:
            ChatSession: 作成されたセッション
        """
        try:
            session = ChatSession(
                user_id=user_id,
                title=title
            )
            db.add(session)
            db.commit()
            db.refresh(session)
            
            logger.info(f"New session created for user {user_id}: {session.title}")
            return session
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create session for user {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to create session")
    
    def get_session_by_id(self, db: Session, session_id: int, user_id: int) -> Optional[ChatSession]:
        """
        セッションIDでセッションを取得（所有者確認付き）
        
        Args:
            db: データベースセッション
            session_id: セッションID
            user_id: ユーザーID（所有者確認用）
            
        Returns:
            Optional[ChatSession]: セッション（見つからない場合はNone）
        """
        try:
            session = db.query(ChatSession).filter(
                ChatSession.id == session_id,
                ChatSession.user_id == user_id
            ).first()
            
            if not session:
                logger.warning(f"Session {session_id} not found for user {user_id}")
            
            return session
        except Exception as e:
            logger.error(f"Database error while fetching session {session_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Database error")
    
    def get_session_by_id_or_404(self, db: Session, session_id: int, user_id: int) -> ChatSession:
        """
        セッションIDでセッションを取得（見つからない場合は404エラー）
        
        Args:
            db: データベースセッション
            session_id: セッションID
            user_id: ユーザーID（所有者確認用）
            
        Returns:
            ChatSession: セッション
            
        Raises:
            HTTPException: セッションが見つからない場合
        """
        session = self.get_session_by_id(db, session_id, user_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return session
    
    def get_session_messages(self, db: Session, session_id: int, user_id: int) -> List[Message]:
        """
        セッションのメッセージ履歴を取得
        
        Args:
            db: データベースセッション
            session_id: セッションID
            user_id: ユーザーID（所有者確認用）
            
        Returns:
            List[Message]: メッセージ一覧
        """
        # セッションの所有者確認
        session = self.get_session_by_id_or_404(db, session_id, user_id)
        
        try:
            messages = db.query(Message).filter(
                Message.session_id == session_id
            ).order_by(Message.created_at.asc()).all()
            
            logger.debug(f"Found {len(messages)} messages for session {session_id}")
            return messages
        except Exception as e:
            logger.error(f"Database error while fetching messages for session {session_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Database error")
    
    def delete_session(self, db: Session, session_id: int, user_id: int) -> None:
        """
        セッションを削除（関連メッセージも削除）
        
        Args:
            db: データベースセッション
            session_id: セッションID
            user_id: ユーザーID（所有者確認用）
        """
        session = self.get_session_by_id_or_404(db, session_id, user_id)
        
        try:
            # 関連するメッセージも削除
            db.query(Message).filter(Message.session_id == session_id).delete()
            db.delete(session)
            db.commit()
            
            logger.info(f"Session {session_id} deleted for user {user_id}")
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to delete session {session_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to delete session")
    
    def update_session_title(self, db: Session, session_id: int, user_id: int, new_title: str) -> ChatSession:
        """
        セッションのタイトルを更新
        
        Args:
            db: データベースセッション
            session_id: セッションID
            user_id: ユーザーID（所有者確認用）
            new_title: 新しいタイトル
            
        Returns:
            ChatSession: 更新されたセッション
        """
        session = self.get_session_by_id_or_404(db, session_id, user_id)
        
        try:
            session.title = new_title
            db.commit()
            
            logger.info(f"Session {session_id} title updated to: {new_title}")
            return session
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to update session {session_id} title: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to update session title")
    
    def get_message_count(self, db: Session, session_id: int) -> int:
        """
        セッションのメッセージ数を取得
        
        Args:
            db: データベースセッション
            session_id: セッションID
            
        Returns:
            int: メッセージ数
        """
        try:
            return db.query(Message).filter(Message.session_id == session_id).count()
        except Exception as e:
            logger.error(f"Database error while counting messages for session {session_id}: {str(e)}")
            return 0

# シングルトンインスタンス
session_service = SessionService()

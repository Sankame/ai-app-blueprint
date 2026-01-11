"""
ユーザーサービス - ユーザー情報の管理
"""
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models import User, SubscriptionStatus
import logging

logger = logging.getLogger(__name__)

class UserService:
    """ユーザー管理を担当するサービスクラス"""
    
    def get_user_by_id(self, db: Session, user_id: int) -> Optional[User]:
        """
        IDでユーザーを取得
        
        Args:
            db: データベースセッション
            user_id: ユーザーID
            
        Returns:
            Optional[User]: ユーザーオブジェクト（見つからない場合はNone）
        """
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                logger.debug(f"User found: {user.email}")
            else:
                logger.warning(f"User not found with ID: {user_id}")
            return user
        except Exception as e:
            logger.error(f"Database error while fetching user {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Database error")
    
    def get_user_by_google_id(self, db: Session, google_id: str) -> Optional[User]:
        """
        Google IDでユーザーを取得
        
        Args:
            db: データベースセッション
            google_id: Google ID
            
        Returns:
            Optional[User]: ユーザーオブジェクト（見つからない場合はNone）
        """
        try:
            return db.query(User).filter(User.google_id == google_id).first()
        except Exception as e:
            logger.error(f"Database error while fetching user by Google ID {google_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Database error")
    
    def create_user(self, db: Session, user_info: Dict[str, Any]) -> User:
        """
        新しいユーザーを作成
        
        Args:
            db: データベースセッション
            user_info: ユーザー情報（OAuth から取得）
            
        Returns:
            User: 作成されたユーザーオブジェクト
        """
        try:
            user = User(
                email=user_info['email'],
                name=user_info['name'],
                google_id=user_info['sub'],
                avatar_url=user_info.get('picture')
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            
            logger.info(f"New user created: {user.email}")
            return user
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create user: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to create user")
    
    def get_or_create_user(self, db: Session, user_info: Dict[str, Any]) -> User:
        """
        ユーザーを取得または作成（OAuth認証時に使用）
        
        Args:
            db: データベースセッション
            user_info: OAuth から取得したユーザー情報
            
        Returns:
            User: ユーザーオブジェクト
        """
        # 既存ユーザーを検索
        user = self.get_user_by_google_id(db, user_info['sub'])
        
        if user:
            logger.info(f"Existing user found: {user.email}")
            return user
        else:
            logger.info(f"Creating new user: {user_info.get('email')}")
            return self.create_user(db, user_info)
    
    def get_user_info_dict(self, user: User) -> Dict[str, Any]:
        """
        ユーザーオブジェクトを辞書形式に変換（API レスポンス用）
        
        Args:
            user: ユーザーオブジェクト
            
        Returns:
            Dict[str, Any]: ユーザー情報の辞書
        """
        return {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "avatar_url": user.avatar_url,
            "payment_status": user.payment_status
        }
    
    def sync_stripe_subscription_data(self, db: Session, user_id: int, subscription: dict) -> None:
        """Stripe subscription objectの値をusersテーブルに完全同期"""
        try:
            user = self.get_user_by_id_or_404(db, user_id)
            
            # Stripe subscription objectから値を取得
            user.cancel_at_period_end = subscription.get('cancel_at_period_end', False)
            user.current_period_start = self._timestamp_to_datetime(subscription.get('current_period_start'))
            user.current_period_end = self._timestamp_to_datetime(subscription.get('current_period_end'))
            user.canceled_at = self._timestamp_to_datetime(subscription.get('canceled_at'))
            user.trial_start = self._timestamp_to_datetime(subscription.get('trial_start'))
            user.trial_end = self._timestamp_to_datetime(subscription.get('trial_end'))
            
            db.commit()
            logger.info(f"Synced Stripe subscription data for user {user_id}")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to sync Stripe subscription data for user {user_id}: {str(e)}")
            raise
    
    def _timestamp_to_datetime(self, timestamp):
        """Unix timestampをdatetimeに変換（nullableに対応）"""
        if timestamp is None:
            return None
        from datetime import datetime, timezone
        return datetime.fromtimestamp(timestamp, tz=timezone.utc)

    def update_payment_status(self, db: Session, user_id: int, status: SubscriptionStatus) -> User:
        """
        ユーザーの決済状況を更新
        
        Args:
            db: データベースセッション
            user_id: ユーザーID
            status: 決済状況 (SubscriptionStatus enum)
            
        Returns:
            User: 更新されたユーザーオブジェクト
        """
        try:
            user = self.get_user_by_id_or_404(db, user_id)
            user.payment_status = status
            db.commit()
            db.refresh(user)
            logger.info(f"Payment status updated for user {user_id}: {status.value}")
            return user
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to update payment status: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to update payment status")
    
    def get_user_by_id_or_404(self, db: Session, user_id: int) -> User:
        """
        IDでユーザーを取得（見つからない場合は404エラー）
        
        Args:
            db: データベースセッション
            user_id: ユーザーID
            
        Returns:
            User: ユーザーオブジェクト
            
        Raises:
            HTTPException: ユーザーが見つからない場合
        """
        user = self.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    
    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """
        メールアドレスでユーザーを取得
        """
        try:
            user = db.query(User).filter(User.email == email).first()
            if user:
                logger.debug(f"User found by email: {user.email}")
            else:
                logger.warning(f"User not found with email: {email}")
            return user
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {str(e)}")
            return None
    
    def get_user_by_stripe_customer_id(self, db: Session, stripe_customer_id: str) -> Optional[User]:
        """
        Stripe顧客IDでユーザーを取得
        
        Args:
            db: データベースセッション
            stripe_customer_id: Stripe顧客ID
            
        Returns:
            Optional[User]: ユーザーオブジェクト（見つからない場合はNone）
        """
        try:
            user = db.query(User).filter(User.stripe_customer_id == stripe_customer_id).first()
            if user:
                logger.debug(f"User found by Stripe customer ID: {user.email}")
            else:
                logger.warning(f"User not found with Stripe customer ID: {stripe_customer_id}")
            return user
        except Exception as e:
            logger.error(f"Database error while fetching user by Stripe customer ID {stripe_customer_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Database error")
    
    def update_stripe_customer_id(self, db: Session, user_id: int, stripe_customer_id: str) -> User:
        """
        ユーザーのStripe顧客IDを更新
        
        Args:
            db: データベースセッション
            user_id: ユーザーID
            stripe_customer_id: Stripe顧客ID
            
        Returns:
            User: 更新されたユーザーオブジェクト
        """
        try:
            user = self.get_user_by_id_or_404(db, user_id)
            user.stripe_customer_id = stripe_customer_id
            db.commit()
            db.refresh(user)
            logger.info(f"Stripe customer ID updated for user {user_id}: {stripe_customer_id}")
            return user
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to update Stripe customer ID: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to update Stripe customer ID")

# シングルトンインスタンス
user_service = UserService()

"""支払い制限チェックサービス"""
from sqlalchemy.orm import Session
from ..models import User, SubscriptionStatus
from ..config.settings import settings

class PaymentService:
    
    def can_user_chat(self, user: User) -> bool:
        """ユーザーがチャット可能かチェック"""
        if not user:
            return False  # 未認証は不可
        
        # Stripeサブスクリプション有効なら無制限
        if user.payment_status in [SubscriptionStatus.active, SubscriptionStatus.trialing]:
            return True
        
        # SCA認証失敗状態は決済完了まで制限
        if user.payment_status == SubscriptionStatus.incomplete_expired:
            return False
        
        # ログイン後Trial制限チェック
        if user.authenticated_trial_count < settings.trial_message_limit_authenticated:
            return True
        
        # Trial上限到達
        return False
    
    def increment_trial_count(self, user: User, db: Session):
        """ログイン後Trial回数をインクリメント"""
        try:
            user.authenticated_trial_count += 1
            db.commit()
        except Exception as e:
            db.rollback()
            raise
    
    def get_limitation_message(self, user: User) -> str:
        """制限メッセージ取得"""
        if not user:
            return "Please login to continue chatting."
        
        if user.payment_status in [SubscriptionStatus.active, SubscriptionStatus.trialing]:
            return ""  # 制限なし
        
        # SCA認証失敗状態
        if user.payment_status == SubscriptionStatus.incomplete_expired:
            return "Payment authentication failed. Please complete payment to continue chatting."
        
        remaining = settings.trial_message_limit_authenticated - user.authenticated_trial_count
        if remaining > 0:
            return f"Trial chat ({remaining} messages remaining). Please subscribe for unlimited access."
        
        return "Trial limit reached. Please subscribe to continue chatting."

payment_service = PaymentService()

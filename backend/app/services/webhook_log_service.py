from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from datetime import datetime, timezone
import json

from ..models import StripeWebhookLog
import logging

logger = logging.getLogger(__name__)

class WebhookLogService:
    """Stripe Webhookログ管理サービス"""
    
    def create_log(
        self,
        db: Session,
        event_type: str,
        raw_payload: Dict[str, Any],
        signature_header: Optional[str] = None,
        event_id: Optional[str] = None
    ) -> StripeWebhookLog:
        """Webhookログを作成"""
        try:
            webhook_log = StripeWebhookLog(
                event_id=event_id,
                event_type=event_type,
                raw_payload=raw_payload,
                signature_header=signature_header,
                processing_status="pending"
            )
            
            db.add(webhook_log)
            db.commit()
            db.refresh(webhook_log)
            
            logger.info(f"Webhook log created: {webhook_log.id} for event {event_type}")
            return webhook_log
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create webhook log: {str(e)}")
            raise
    
    def create_duplicate_log(
        self,
        db: Session,
        event_type: str,
        raw_payload: Dict[str, Any],
        signature_header: Optional[str] = None,
        event_id: Optional[str] = None,
        original_log_id: Optional[int] = None
    ) -> StripeWebhookLog:
        """重複Webhookログを作成"""
        try:
            webhook_log = StripeWebhookLog(
                event_id=event_id,
                event_type=event_type,
                raw_payload=raw_payload,
                signature_header=signature_header,
                processing_status="duplicate",
                error_message=f"Duplicate event ignored. Original log ID: {original_log_id}"
            )
            
            db.add(webhook_log)
            db.commit()
            db.refresh(webhook_log)
            
            logger.info(f"Duplicate webhook log created: {webhook_log.id} for event {event_type} (original: {original_log_id})")
            return webhook_log
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create duplicate webhook log: {str(e)}")
            raise

    def update_log_success(
        self,
        db: Session,
        log_id: int,
        user_id: Optional[int] = None
    ) -> None:
        """ログを成功状態に更新"""
        try:
            webhook_log = db.query(StripeWebhookLog).filter(StripeWebhookLog.id == log_id).first()
            if webhook_log:
                webhook_log.processing_status = "success"
                webhook_log.processed_at = datetime.now(timezone.utc)
                if user_id:
                    webhook_log.user_id = user_id
                db.commit()
                logger.info(f"Webhook log {log_id} marked as success")
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to update webhook log {log_id}: {str(e)}")
            raise
    
    def update_log_failed(
        self,
        db: Session,
        log_id: int,
        error_message: str
    ) -> None:
        """ログを失敗状態に更新"""
        try:
            webhook_log = db.query(StripeWebhookLog).filter(StripeWebhookLog.id == log_id).first()
            if webhook_log:
                webhook_log.processing_status = "failed"
                webhook_log.processed_at = datetime.now(timezone.utc)
                webhook_log.error_message = error_message
                db.commit()
                logger.info(f"Webhook log {log_id} marked as failed: {error_message}")
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to update webhook log {log_id}: {str(e)}")

# シングルトンインスタンス
webhook_log_service = WebhookLogService()

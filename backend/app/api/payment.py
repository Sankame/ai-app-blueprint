from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from ..database import get_db
from ..config.settings import settings
from ..services.user_service import user_service
from ..services.payment_service import payment_service
from ..services.webhook_log_service import webhook_log_service
from ..api.auth import get_current_user_dependency
from ..models import SubscriptionStatus, StripeWebhookLog
import stripe
import logging
import json

logger = logging.getLogger(__name__)

router = APIRouter()

# Stripe設定
stripe.api_key = settings.stripe_secret_key

def verify_webhook_signature(payload: bytes, sig_header: str, secret: str) -> dict:
    """Webhook署名検証（最小実装）"""
    try:
        return stripe.Webhook.construct_event(payload, sig_header, secret)
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

@router.post("/create-session")
async def create_payment_session(
    request: Request,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_dependency)
):
    """Stripe Checkout セッションを作成"""
    try:
        # 既に決済済みかチェック
        if current_user.payment_status == SubscriptionStatus.active:
            raise HTTPException(status_code=400, detail="Payment already completed")
        
        # 既存のStripe Customer IDがある場合は再利用
        customer_id = current_user.stripe_customer_id if current_user.stripe_customer_id else None
        
        # Stripe Checkout セッション作成（SCA対応）
        checkout_session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=['card'],
            line_items=[{
                'price': settings.stripe_price_id,
                'quantity': 1,
            }],
            mode='subscription',
            subscription_data={
                'payment_behavior': 'allow_incomplete',  # SCA認証対応
            },
            success_url=f"{settings.frontend_success_url.replace('/auth/success', '/payment/success')}?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{settings.frontend_error_url.replace('/auth/error', '/payment/cancel')}",
            metadata={
                'user_id': str(current_user.id)
            }
        )
        
        # ユーザーの決済状況を pending に更新
        user_service.update_payment_status(db, current_user.id, SubscriptionStatus.incomplete)
        
        return {"checkout_url": checkout_session.url}
        
    except stripe.error.StripeError as e:
        # SCA関連エラーの詳細分類
        if hasattr(e, 'code'):
            if e.code == 'authentication_required':
                logger.warning(f"SCA authentication required: {str(e)}")
                raise HTTPException(status_code=402, detail="Payment authentication required")
            elif e.code == 'card_declined':
                logger.warning(f"Card declined: {str(e)}")
                raise HTTPException(status_code=402, detail="Card declined")
        
        logger.error(f"Stripe error: {str(e)}")
        raise HTTPException(status_code=500, detail="Payment service error")
    except Exception as e:
        logger.error(f"Payment session creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/status")
async def get_payment_status(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_dependency)
):
    """現在のユーザーの決済状況を取得"""
    can_chat_result = payment_service.can_user_chat(current_user)
    
    # デバッグログ追加
    logger.info(f"Payment status check - User: {current_user.email}, payment_status: {current_user.payment_status}, can_chat: {can_chat_result}")
    
    return {
        "payment_status": current_user.payment_status,
        "can_chat": can_chat_result,
        "authenticated_trial_count": current_user.authenticated_trial_count,
        "trial_limit": 1000  # 設定値を返す
    }

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """Stripe Webhook処理（ログ保存対応）"""
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    # 署名検証（設定でON/OFF切り替え可能）
    if settings.webhook_signature_verification and settings.stripe_webhook_secret:
        event = verify_webhook_signature(payload, sig_header, settings.stripe_webhook_secret)
        event_data = event  # 検証済みデータ使用
        event_type = event_data.get('type', 'unknown')
        event_id = event_data.get('id')
    else:
        # 既存の処理（後方互換性維持）
        try:
            event_data = json.loads(payload)
            event_type = event_data.get('type', 'unknown')
            event_id = event_data.get('id')
        except json.JSONDecodeError:
            event_type = 'parse_error'
            event_data = {"raw": payload.decode('utf-8', errors='ignore')}
            event_id = None
    
    # 重複イベントチェック
    if event_id:
        existing_log = db.query(StripeWebhookLog).filter(
            StripeWebhookLog.event_id == event_id
        ).first()
        
        if existing_log:
            # 重複イベントとしてログ記録
            duplicate_log = webhook_log_service.create_duplicate_log(
                db=db,
                event_type=event_type,
                raw_payload=event_data,
                signature_header=sig_header,
                event_id=event_id,
                original_log_id=existing_log.id
            )
            logger.info(f"Duplicate event ignored: {event_id} (original: {existing_log.id})")
            return {"status": "duplicate_event_ignored"}
    
    # 即座にログに保存（処理前）
    webhook_log = webhook_log_service.create_log(
        db=db,
        event_type=event_type,
        raw_payload=event_data,
        signature_header=sig_header,
        event_id=event_id
    )
    
    try:
        # 既存の処理ロジック
        if event_data.get('type') == 'checkout.session.completed':
            session = event_data['data']['object']
            user_id = int(session['metadata']['user_id'])
            
            # サブスクリプション決済完了をDBに記録
            user_service.update_payment_status(db, user_id, SubscriptionStatus.active)
            
            # Stripe顧客IDも保存
            if 'customer' in session:
                user_service.update_stripe_customer_id(db, user_id, session['customer'])
            
            # キャンセル関連フィールドをクリア
            user = user_service.get_user_by_id(db, user_id)
            if user:
                user.cancel_at_period_end = False
                user.canceled_at = None
                db.commit()
            
            logger.info(f"Subscription payment completed for user {user_id}")
            
            # ログを成功状態に更新
            webhook_log_service.update_log_success(db, webhook_log.id, user_id)
            
        elif event_data.get('type') == 'invoice.payment_succeeded':
            invoice = event_data['data']['object']
            stripe_customer_id = invoice.get('customer')
            
            if stripe_customer_id:
                user = user_service.get_user_by_stripe_customer_id(db, stripe_customer_id)
                if user:
                    # past_due状態からの復旧処理
                    if user.payment_status == SubscriptionStatus.past_due:
                        user_service.update_payment_status(db, user.id, SubscriptionStatus.active)
                        logger.info(f"Payment recovered from past_due to active for user {user.id}")
                        webhook_log_service.update_log_success(db, webhook_log.id, user.id)
                    # 初回決済完了処理
                    elif invoice.get('billing_reason') == 'subscription_create':
                        user_service.update_payment_status(db, user.id, SubscriptionStatus.active)
                        logger.info(f"Subscription payment completed for user {user.id} via invoice")
                        webhook_log_service.update_log_success(db, webhook_log.id, user.id)
                    else:
                        # その他の決済成功（既にactiveなど）
                        logger.info(f"Invoice payment succeeded for user {user.id} (status: {user.payment_status})")
                        webhook_log_service.update_log_success(db, webhook_log.id, user.id)
                else:
                    logger.warning(f"User not found for Stripe customer ID: {stripe_customer_id}")
                    webhook_log_service.update_log_failed(db, webhook_log.id, f"User not found for customer: {stripe_customer_id}")
            else:
                logger.warning("No customer ID in invoice.payment_succeeded")
                webhook_log_service.update_log_failed(db, webhook_log.id, "No customer ID in invoice")
            
        elif event_data.get('type') == 'invoice.payment_failed':
            invoice = event_data['data']['object']
            stripe_customer_id = invoice.get('customer')
            
            if stripe_customer_id:
                user = user_service.get_user_by_stripe_customer_id(db, stripe_customer_id)
                if user:
                    user_service.update_payment_status(db, user.id, SubscriptionStatus.past_due)
                    logger.info(f"Payment failed for user {user.id} (customer: {stripe_customer_id})")
                    webhook_log_service.update_log_success(db, webhook_log.id, user.id)
                else:
                    logger.warning(f"User not found for Stripe customer ID: {stripe_customer_id}")
                    webhook_log_service.update_log_failed(db, webhook_log.id, f"User not found for customer: {stripe_customer_id}")
            else:
                logger.warning("No customer ID in invoice.payment_failed")
                webhook_log_service.update_log_failed(db, webhook_log.id, "No customer ID in event")
            
        elif event_data.get('type') == 'customer.subscription.created':
            subscription = event_data['data']['object']
            stripe_customer_id = subscription.get('customer')
            
            if stripe_customer_id:
                user = user_service.get_user_by_stripe_customer_id(db, stripe_customer_id)
                if user:
                    user_service.sync_stripe_subscription_data(db, user.id, subscription)
                    logger.info(f"Subscription created for user {user.id} (customer: {stripe_customer_id})")
                    webhook_log_service.update_log_success(db, webhook_log.id, user.id)
                else:
                    logger.warning(f"User not found for Stripe customer ID: {stripe_customer_id}")
                    webhook_log_service.update_log_failed(db, webhook_log.id, f"User not found for customer: {stripe_customer_id}")
            else:
                logger.info(f"Subscription created: {subscription['id']}")
                webhook_log_service.update_log_success(db, webhook_log.id)
            
        elif event_data.get('type') == 'customer.subscription.updated':
            subscription = event_data['data']['object']
            stripe_customer_id = subscription.get('customer')
            
            if stripe_customer_id:
                user = user_service.get_user_by_stripe_customer_id(db, stripe_customer_id)
                if user:
                    # Stripe subscription objectの値を完全同期
                    user_service.sync_stripe_subscription_data(db, user.id, subscription)
                    
                    # Stripe subscription statusに基づく状態同期
                    stripe_status = subscription.get('status')
                    if stripe_status == 'active' and user.payment_status == SubscriptionStatus.past_due:
                        user_service.update_payment_status(db, user.id, SubscriptionStatus.active)
                        logger.info(f"Subscription recovered from past_due to active for user {user.id} via subscription.updated")
                    elif stripe_status == 'past_due' and user.payment_status == SubscriptionStatus.active:
                        user_service.update_payment_status(db, user.id, SubscriptionStatus.past_due)
                        logger.info(f"Subscription changed from active to past_due for user {user.id}")
                    
                    logger.info(f"Subscription updated for user {user.id} (customer: {stripe_customer_id})")
                    webhook_log_service.update_log_success(db, webhook_log.id, user.id)
                else:
                    logger.warning(f"User not found for Stripe customer ID: {stripe_customer_id}")
                    webhook_log_service.update_log_failed(db, webhook_log.id, f"User not found for customer: {stripe_customer_id}")
            else:
                logger.warning("No customer ID in subscription.updated event")
                webhook_log_service.update_log_failed(db, webhook_log.id, "No customer ID in event")
            
        elif event_data.get('type') == 'checkout.session.async_payment_succeeded':
            session = event_data['data']['object']
            user_id = int(session['metadata']['user_id'])
            
            # 非同期決済成功（SCA認証完了後）
            user_service.update_payment_status(db, user_id, SubscriptionStatus.active)
            
            # Stripe顧客IDも保存
            if 'customer' in session:
                user_service.update_stripe_customer_id(db, user_id, session['customer'])
            
            logger.info(f"Async payment succeeded for user {user_id}")
            webhook_log_service.update_log_success(db, webhook_log.id, user_id)
            
        elif event_data.get('type') == 'checkout.session.async_payment_failed':
            session = event_data['data']['object']
            user_id = int(session['metadata']['user_id'])
            
            # 非同期決済失敗（SCA認証失敗）
            user_service.update_payment_status(db, user_id, SubscriptionStatus.incomplete_expired)
            
            logger.warning(f"Async payment failed for user {user_id}")
            webhook_log_service.update_log_success(db, webhook_log.id, user_id)
            
        elif event_data.get('type') == 'customer.subscription.deleted':
            subscription = event_data['data']['object']
            stripe_customer_id = subscription.get('customer')
            
            if stripe_customer_id:
                # Stripe顧客IDからユーザーを特定
                user = user_service.get_user_by_stripe_customer_id(db, stripe_customer_id)
                if user:
                    # Stripe subscription objectの値を完全同期
                    user_service.sync_stripe_subscription_data(db, user.id, subscription)
                    # ユーザーの支払いステータスを canceled に更新
                    user_service.update_payment_status(db, user.id, SubscriptionStatus.canceled)
                    logger.info(f"Subscription cancelled for user {user.id} (customer: {stripe_customer_id})")
                    webhook_log_service.update_log_success(db, webhook_log.id, user.id)
                else:
                    logger.warning(f"User not found for Stripe customer ID: {stripe_customer_id}")
                    webhook_log_service.update_log_failed(db, webhook_log.id, f"User not found for customer: {stripe_customer_id}")
            else:
                logger.warning("No customer ID in subscription.deleted event")
                webhook_log_service.update_log_failed(db, webhook_log.id, "No customer ID in event")
        else:
            # 未対応のイベントタイプも成功として記録
            webhook_log_service.update_log_success(db, webhook_log.id)
        
        return {"status": "success"}
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Webhook processing error: {error_msg}")
        
        # ログを失敗状態に更新
        webhook_log_service.update_log_failed(db, webhook_log.id, error_msg)
        
        raise HTTPException(status_code=400, detail="Webhook error")

@router.post("/reactivate-subscription")
async def reactivate_subscription(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_dependency)
):
    """キャンセル予定のサブスクリプションを再開"""
    try:
        stripe_customer_id = current_user.stripe_customer_id
        if not stripe_customer_id:
            raise HTTPException(status_code=400, detail="Stripe customer ID not found. Please contact support.")
        
        subscriptions = stripe.Subscription.list(
            customer=stripe_customer_id,
            status='active'
        )
        
        if not subscriptions.data:
            raise HTTPException(status_code=400, detail="No active subscription found")
        
        subscription = stripe.Subscription.modify(
            subscriptions.data[0].id,
            cancel_at_period_end=False
        )
        
        return {"success": True}
        
    except stripe.error.StripeError as e:
        logger.error(f"Stripe reactivation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Payment service error")
    except Exception as e:
        logger.error(f"Subscription reactivation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/cancel-subscription")
async def cancel_subscription(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_dependency)
):
    """サブスクリプション停止（期間終了時）"""
    try:
        logger.info(f"Cancel subscription request for user {current_user.id}")
        
        stripe_customer_id = current_user.stripe_customer_id
        
        # stripe_customer_idがない場合はエラー
        if not stripe_customer_id:
            logger.warning(f"No stripe_customer_id for user {current_user.id}")
            raise HTTPException(status_code=400, detail="Stripe customer ID not found. Please contact support.")
        
        # アクティブなサブスクリプションを取得
        logger.info(f"Fetching subscriptions for customer: {stripe_customer_id}")
        subscriptions = stripe.Subscription.list(
            customer=stripe_customer_id,
            status='active'
        )
        
        logger.info(f"Found {len(subscriptions.data)} active subscriptions")
        
        if not subscriptions.data:
            # アクティブなサブスクがない場合、全ステータスを確認
            all_subscriptions = stripe.Subscription.list(customer=stripe_customer_id)
            logger.info(f"Total subscriptions for customer: {len(all_subscriptions.data)}")
            
            if all_subscriptions.data:
                statuses = [sub.status for sub in all_subscriptions.data]
                logger.info(f"Subscription statuses: {statuses}")
                raise HTTPException(status_code=400, detail=f"No active subscription. Current statuses: {', '.join(statuses)}")
            else:
                logger.info(f"No subscriptions found for customer: {stripe_customer_id}")
                raise HTTPException(status_code=400, detail="No subscription found")
        
        # 期間終了時に停止（即座に停止しない）
        subscription_id = subscriptions.data[0].id
        logger.info(f"Modifying subscription: {subscription_id}")
        
        subscription = stripe.Subscription.modify(
            subscription_id,
            cancel_at_period_end=True
        )
        
        logger.info(f"Subscription cancellation scheduled for user {current_user.id}")
        return {"success": True, "cancel_at": subscription.cancel_at}
        
    except HTTPException:
        # HTTPExceptionは再発生させる（400エラーなど）
        raise
    except stripe.error.StripeError as e:
        logger.error(f"Stripe cancellation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Payment service error")
    except Exception as e:
        logger.error(f"Subscription cancellation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

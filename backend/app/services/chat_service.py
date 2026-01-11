"""
新しいChatService - 責務分離版
チャット処理のみに特化し、他の責務は専用サービスに委譲
"""
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import json

from ..models import User, SubscriptionStatus
from .chat_processing_service import chat_processing_service
from .message_service import MessageService
from .model_service import ModelService
from .prompt_validation_service import PromptValidationService
from .trial_service import trial_service
from .payment_service import payment_service
import logging

logger = logging.getLogger(__name__)

class ChatService:
    """チャット処理の中核ロジックを担当するサービスクラス（責務分離版）"""
    
    def __init__(
        self, 
        message_service: Optional[MessageService] = None,
        model_service: Optional[ModelService] = None,
        prompt_validation_service: Optional[PromptValidationService] = None
    ):
        self.message_service = message_service or MessageService()
        self.model_service = model_service or ModelService()
        self.prompt_validation_service = prompt_validation_service or PromptValidationService()
    
    async def process_chat_message(
        self,
        message: str,
        model: Optional[str] = None,
        session_id: Optional[int] = None,
        session_token: Optional[str] = None,  # 廃止予定
        current_user: Optional[User] = None,
        trial_session_id: Optional[str] = None,  # Trial用セッションID
        db: Session = None
    ) -> Dict[str, Any]:
        """
        チャットメッセージを処理する（Trial対応）
        
        Args:
            message: ユーザーのメッセージ
            model: 使用するモデル名
            session_id: セッションID（認証済みユーザー用）
            session_token: セッショントークン（Trial用、廃止予定）
            current_user: 現在のユーザー（オプション）
            trial_session_id: TrialセッションID（未ログインユーザー用）
            db: データベースセッション
            
        Returns:
            Dict: レスポンス、使用モデル、セッション情報を含む辞書
            
        Raises:
            ValueError: 不正なプロンプトまたは制限到達の場合
            Exception: その他のエラー
        """
        try:
            # プロンプト検証とサニタイゼーション
            sanitized_message = self.prompt_validation_service.validate_and_sanitize(message)
            
            # モデル検証
            validated_model = self.model_service.validate_model(model)
            
            # ログイン前の処理（セッションIDベース）
            if not current_user:
                if not trial_session_id:
                    raise ValueError("Trial session ID required for trial access")
                
                return await self._process_trial_message(
                    sanitized_message, validated_model, trial_session_id
                )
            
            # 認証済みユーザー処理
            return await self._process_authenticated_message(
                sanitized_message, validated_model, session_id, current_user, db
            )
            
        except ValueError as e:
            logger.warning(f"Chat processing failed: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in process_chat_message: {str(e)}")
            raise
    
    async def _process_trial_message(
        self, message: str, model: str, trial_session_id: str
    ) -> Dict[str, Any]:
        """Trial用メッセージ処理（セッションIDベース）"""
        # 制限チェック
        if trial_service.is_limit_reached(trial_session_id):
            raise ValueError("Trial limit reached. Please login to continue.")
        
        # 既存の文脈を取得
        context_messages = trial_service.get_messages(trial_session_id)
        
        # メッセージ追加
        if not trial_service.add_message(trial_session_id, "user", message):
            raise ValueError("Failed to add message")
        
        # 共通処理サービス使用（文脈付き）
        result = await chat_processing_service.process_message(
            content=message,
            model=model,
            context_messages=context_messages
        )
        
        response = result["content"]
        
        # レスポンスも記録
        trial_service.add_message(trial_session_id, "assistant", response)
        
        return {
            "response": response,
            "model_used": result["model_used"],
            "trial_messages_remaining": trial_service.get_remaining_messages(trial_session_id)
        }
    
    async def _process_authenticated_message(
        self, message: str, model: str, session_id: Optional[int], 
        current_user: Optional[User], db: Session
    ) -> Dict[str, Any]:
        """認証済みユーザー用メッセージ処理（支払い制限チェック付き）"""
        
        # 支払い制限チェック
        if not payment_service.can_user_chat(current_user):
            raise ValueError(payment_service.get_limitation_message(current_user))
        
        # セッション文脈を取得（既存セッションの場合）
        context_messages = []
        if session_id and current_user and db:
            try:
                context_messages = self.message_service.get_session_context(
                    session_id, current_user.id, db
                )
            except ValueError:
                # セッションが見つからない場合は新規として扱う
                session_id = None
        
        # 共通処理サービス使用
        result = await chat_processing_service.process_message(
            content=message,
            model=model,
            user=current_user,
            context_messages=context_messages
        )
        
        response = result["content"]
        
        result_session_id = None
        
        # チャット履歴を保存（ユーザーがログインしている場合）
        if current_user and db:
            result_session_id = await self.message_service.save_chat_history(
                user=current_user,
                session_id=session_id,
                user_message=message,
                assistant_response=response,
                model_used=model,
                db=db
            )
            
            # Trial回数をインクリメント（支払い済みでない場合）
            if current_user.payment_status != SubscriptionStatus.active:
                payment_service.increment_trial_count(current_user, db)
        
        logger.info(f"Chat message processed successfully for user {current_user.id if current_user else 'anonymous'}")
        
        return {
            "response": response,
            "model_used": result["model_used"],
            "session_id": result_session_id
        }
    
    async def process_streaming_chat(
        self,
        message: str,
        model: Optional[str] = None,
        session_id: Optional[int] = None,
        current_user: Optional[User] = None,
        trial_session_id: Optional[str] = None,
        db: Session = None
    ):
        """
        ストリーミングチャットを処理する（Trial対応、エラーハンドリング強化）
        
        Args:
            message: ユーザーのメッセージ
            model: 使用するモデル名
            session_id: セッションID（オプション）
            current_user: 現在のユーザー（オプション）
            trial_session_id: TrialセッションID（未認証ユーザー用）
            db: データベースセッション
            
        Yields:
            str: ストリーミングデータ
        """
        try:
            # プロンプト検証とサニタイゼーション
            sanitized_message = self.prompt_validation_service.validate_and_sanitize(message)
            
            # モデル検証
            validated_model = self.model_service.validate_model(model)
            
            # Trial制限チェック（未認証ユーザー）
            context_messages = []
            if not current_user:
                if not trial_session_id:
                    raise ValueError("Trial session ID required")
                if trial_service.is_limit_reached(trial_session_id):
                    raise ValueError("Trial limit reached. Please login to continue.")
                
                # Trial文脈取得
                context_messages = trial_service.get_messages(trial_session_id)
                
                # メッセージ追加
                if not trial_service.add_message(trial_session_id, "user", sanitized_message):
                    raise ValueError("Failed to add message")
            else:
                # 認証済みユーザー: 支払い制限チェック
                if not payment_service.can_user_chat(current_user):
                    raise ValueError(payment_service.get_limitation_message(current_user))
                
                # セッション文脈取得
                if session_id and db:
                    try:
                        context_messages = self.message_service.get_session_context(
                            session_id, current_user.id, db
                        )
                    except ValueError:
                        session_id = None
            
            # ストリーミング処理
            full_response = ""
            try:
                async for chunk in chat_processing_service.process_streaming_message(
                    content=sanitized_message,
                    model=validated_model,
                    user=current_user,
                    context_messages=context_messages
                ):
                    full_response += chunk
                    yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            except Exception as stream_error:
                logger.error(f"Streaming error: {stream_error}")
                yield f"data: {json.dumps({'error': str(stream_error)})}\n\n"
                raise
            
            # 完了後の処理
            if not current_user:
                # Trial: レスポンス記録
                trial_service.add_message(trial_session_id, "assistant", full_response)
                remaining = trial_service.get_remaining_messages(trial_session_id)
                yield f"data: {json.dumps({'done': True, 'trial_messages_remaining': remaining})}\n\n"
            else:
                # 認証済み: DB保存
                if db:
                    result_session_id = await self.message_service.save_chat_history(
                        user=current_user,
                        session_id=session_id,
                        user_message=sanitized_message,
                        assistant_response=full_response,
                        model_used=validated_model,
                        db=db
                    )
                    
                    if current_user.payment_status != SubscriptionStatus.active:
                        payment_service.increment_trial_count(current_user, db)
                    
                    yield f"data: {json.dumps({'done': True, 'session_id': result_session_id})}\n\n"
                else:
                    yield f"data: {json.dumps({'done': True})}\n\n"
            
            logger.info(f"Streaming chat processed successfully for user {current_user.id if current_user else 'trial'}")
            
        except ValueError as e:
            # プロンプトガードエラー
            logger.warning(f"Validation error in streaming: {str(e)}")
            yield f"data: {json.dumps({'error': str(e), 'error_type': 'validation'})}\n\n"
        except Exception as e:
            logger.error(f"Unexpected error in process_streaming_chat: {str(e)}")
            yield f"data: {json.dumps({'error': str(e), 'error_type': 'server'})}\n\n"
    
    async def process_completion(
        self,
        prompt: str,
        model: Optional[str] = None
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
        try:
            # プロンプト検証とサニタイゼーション
            sanitized_prompt = self.prompt_validation_service.validate_and_sanitize(prompt)
            
            # モデル検証
            validated_model = self.model_service.validate_model(model)
            
            # 共通処理サービス使用
            result = await chat_processing_service.process_message(
                content=sanitized_prompt,
                model=validated_model
            )
            
            logger.info(f"Completion processed successfully with model {validated_model}")
            
            return {
                "response": result["content"],
                "model_used": result["model_used"]
            }
            
        except ValueError as e:
            # プロンプトガードエラー
            logger.warning(f"Prompt validation failed in completion: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in process_completion: {str(e)}")
            raise
    
    def get_available_models(self) -> list:
        """
        利用可能なモデル一覧を取得する（共通サービスに委譲）
        
        Returns:
            list: モデル名のリスト
        """
        return chat_processing_service.get_available_models()
    
    def get_chat_history(self, user: User, db: Session, limit: int = 50) -> list:
        """
        ユーザーのチャット履歴を取得する（MessageServiceに委譲）
        
        Args:
            user: ユーザー
            db: データベースセッション
            limit: 取得件数制限
            
        Returns:
            list: チャット履歴のリスト
        """
        return self.message_service.get_chat_history(user, db, limit)

"""
プロンプト検証とサニタイゼーションサービス
ChatServiceからプロンプト検証機能を分離
"""
from typing import Optional
from ..security.prompt_guard import PromptGuard
import logging

logger = logging.getLogger(__name__)

class PromptValidationService:
    """プロンプト検証とサニタイゼーションを担当するサービスクラス"""
    
    def __init__(self, prompt_guard: Optional[PromptGuard] = None):
        self.prompt_guard = prompt_guard or PromptGuard()
    
    def validate_and_sanitize(self, prompt: str) -> str:
        """
        プロンプトを検証してサニタイズする
        
        Args:
            prompt: 検証・サニタイズするプロンプト
            
        Returns:
            str: サニタイズされたプロンプト
            
        Raises:
            ValueError: プロンプトが安全でない場合
        """
        try:
            # 安全性チェック
            if not self.is_safe(prompt):
                violation_reason = self.get_violation_reason(prompt)
                logger.warning(f"Unsafe prompt detected: {violation_reason}")
                raise ValueError(f"Unsafe prompt: {violation_reason}")
            
            # サニタイゼーション
            sanitized = self.prompt_guard.sanitize_prompt(prompt)
            logger.debug(f"Prompt validated and sanitized successfully")
            return sanitized
            
        except ValueError:
            # ValueError（安全でないプロンプト）はそのまま再発生
            raise
        except Exception as e:
            logger.error(f"Unexpected error during prompt validation: {str(e)}")
            raise ValueError(f"Prompt validation failed: {str(e)}")
    
    def is_safe(self, prompt: str) -> bool:
        """
        プロンプトが安全かどうかをチェックする
        
        Args:
            prompt: チェックするプロンプト
            
        Returns:
            bool: プロンプトが安全な場合True
        """
        try:
            return self.prompt_guard.is_safe(prompt)
        except Exception as e:
            logger.error(f"Error checking prompt safety: {str(e)}")
            return False
    
    def get_violation_reason(self, prompt: str) -> str:
        """
        プロンプトの違反理由を取得する
        
        Args:
            prompt: チェックするプロンプト
            
        Returns:
            str: 違反理由
        """
        try:
            return self.prompt_guard.get_violation_reason(prompt)
        except Exception as e:
            logger.error(f"Error getting violation reason: {str(e)}")
            return "Unknown violation"
    
    def sanitize_prompt(self, prompt: str) -> str:
        """
        プロンプトをサニタイズする（安全性チェックなし）
        
        Args:
            prompt: サニタイズするプロンプト
            
        Returns:
            str: サニタイズされたプロンプト
        """
        try:
            return self.prompt_guard.sanitize_prompt(prompt)
        except Exception as e:
            logger.error(f"Error sanitizing prompt: {str(e)}")
            # サニタイゼーションに失敗した場合は元のプロンプトを返す
            return prompt

# シングルトンインスタンス
prompt_validation_service = PromptValidationService()

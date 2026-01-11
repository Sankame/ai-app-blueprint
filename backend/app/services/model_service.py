"""
LLMモデル管理サービス
ChatServiceからモデル管理機能を分離
"""
from typing import List, Optional
from ..llm.ollama_client import OllamaClient
import logging

logger = logging.getLogger(__name__)

class ModelService:
    """LLMモデルの管理を担当するサービスクラス"""
    
    def __init__(self, llm_client: Optional[OllamaClient] = None):
        self.llm_client = llm_client or OllamaClient()
    
    def get_available_models(self) -> List[str]:
        """
        利用可能なモデル一覧を取得する
        
        Returns:
            List[str]: モデル名のリスト
        """
        try:
            models = self.llm_client.list_models()
            logger.debug(f"Retrieved {len(models)} available models")
            return models
        except Exception as e:
            logger.error(f"Failed to get available models: {str(e)}")
            raise
    
    def get_default_model(self) -> str:
        """
        デフォルトモデルを取得する
        
        Returns:
            str: デフォルトモデル名
        """
        return self.llm_client.default_model
    
    def validate_model(self, model_name: Optional[str]) -> str:
        """
        モデル名を検証し、有効なモデル名を返す
        
        Args:
            model_name: 検証するモデル名（オプション）
            
        Returns:
            str: 有効なモデル名
        """
        try:
            if not model_name:
                return self.get_default_model()
            
            available_models = self.get_available_models()
            if model_name in available_models:
                return model_name
            else:
                logger.warning(f"Model {model_name} not available, using default")
                return self.get_default_model()
                
        except Exception as e:
            logger.error(f"Failed to validate model: {str(e)}")
            return self.get_default_model()
    
    def is_model_available(self, model_name: str) -> bool:
        """
        指定されたモデルが利用可能かチェックする
        
        Args:
            model_name: チェックするモデル名
            
        Returns:
            bool: モデルが利用可能な場合True
        """
        try:
            available_models = self.get_available_models()
            return model_name in available_models
        except Exception as e:
            logger.error(f"Failed to check model availability: {str(e)}")
            return False

# シングルトンインスタンス
model_service = ModelService()

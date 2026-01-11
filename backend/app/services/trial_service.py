"""Trial セッション管理サービス"""
import json
import uuid
from typing import List, Dict, Optional
from ..database import get_redis
from ..config.settings import get_settings

TRIAL_SESSION_TTL = 7 * 24 * 60 * 60  # 7日

class TrialService:
    def __init__(self):
        self.redis = get_redis()
    
    def generate_session_id(self) -> str:
        """新しいセッションIDを生成"""
        return str(uuid.uuid4())
    
    def get_or_create_session(self, session_id: str) -> Dict:
        """セッションIDベースでセッション取得または作成"""
        session_key = f"trial_session:{session_id}"
        data = self.redis.get(session_key)
        
        if data:
            return json.loads(data)
        
        # 新規セッション作成
        session_data = {
            "message_count": 0,
            "messages": []
        }
        self.redis.setex(session_key, TRIAL_SESSION_TTL, json.dumps(session_data))
        return session_data
    
    def add_message(self, session_id: str, role: str, content: str) -> bool:
        """メッセージ追加（制限チェック付き）"""
        session_data = self.get_or_create_session(session_id)
        settings = get_settings()
        
        if session_data["message_count"] >= settings.trial_message_limit:
            return False
        
        session_data["messages"].append({"role": role, "content": content})
        session_data["message_count"] += 1
        
        session_key = f"trial_session:{session_id}"
        self.redis.setex(session_key, TRIAL_SESSION_TTL, json.dumps(session_data))
        return True
    
    def get_messages(self, session_id: str) -> List[Dict]:
        """メッセージ履歴取得"""
        session_data = self.get_or_create_session(session_id)
        return session_data["messages"]
    
    def is_limit_reached(self, session_id: str) -> bool:
        """制限到達チェック"""
        session_data = self.get_or_create_session(session_id)
        settings = get_settings()
        return session_data["message_count"] >= settings.trial_message_limit
    
    def get_remaining_messages(self, session_id: str) -> int:
        """残りメッセージ数取得"""
        session_data = self.get_or_create_session(session_id)
        settings = get_settings()
        return settings.trial_message_limit - session_data["message_count"]
    
    def delete_session(self, session_id: str):
        """セッション削除"""
        session_key = f"trial_session:{session_id}"
        self.redis.delete(session_key)
    
    # 後方互換性のため残す（廃止予定）
    def delete_ip_session(self, ip_address: str):
        """IPベースセッション削除（廃止予定）"""
        session_key = f"trial_ip:{ip_address}"
        self.redis.delete(session_key)

trial_service = TrialService()

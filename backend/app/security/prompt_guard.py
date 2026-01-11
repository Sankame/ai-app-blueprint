import re
from typing import List

class PromptGuard:
    def __init__(self):
        # 危険なパターンを定義
        self.dangerous_patterns = [
            r"ignore\s+previous\s+instructions",
            r"forget\s+everything",
            r"system\s*:",
            r"<\s*system\s*>",
            r"assistant\s*:",
            r"<\s*assistant\s*>",
            r"human\s*:",
            r"<\s*human\s*>",
            r"jailbreak",
            r"roleplay\s+as",
            r"pretend\s+to\s+be",
            r"act\s+as\s+if",
        ]
        
        # コンパイル済み正規表現
        self.compiled_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.dangerous_patterns
        ]
    
    def is_safe(self, prompt: str) -> bool:
        """プロンプトが安全かどうかをチェック"""
        if not prompt or len(prompt.strip()) == 0:
            return False
        
        # 長すぎるプロンプトを拒否
        if len(prompt) > 10000:
            return False
        
        # 危険なパターンをチェック
        for pattern in self.compiled_patterns:
            if pattern.search(prompt):
                return False
        
        return True
    
    def sanitize_prompt(self, prompt: str) -> str:
        """プロンプトをサニタイズ"""
        if not self.is_safe(prompt):
            raise ValueError("Unsafe prompt detected")
        
        # 基本的なサニタイゼーション
        sanitized = prompt.strip()
        
        # 連続する改行を制限
        sanitized = re.sub(r'\n{3,}', '\n\n', sanitized)
        
        return sanitized
    
    def get_violation_reason(self, prompt: str) -> str:
        """違反理由を取得"""
        if not prompt or len(prompt.strip()) == 0:
            return "Empty prompt"
        
        if len(prompt) > 10000:
            return "Prompt too long"
        
        for i, pattern in enumerate(self.compiled_patterns):
            if pattern.search(prompt):
                return f"Dangerous pattern detected: {self.dangerous_patterns[i]}"
        
        return "Unknown violation"

"""
設定管理パッケージ
統合設定システムのエントリーポイント
"""
from .settings import settings

# 後方互換性のためのエクスポート
__all__ = ["settings"]

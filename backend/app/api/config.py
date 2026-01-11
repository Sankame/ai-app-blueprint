"""
設定情報を提供するAPIエンドポイント
"""
from fastapi import APIRouter
from app.config.settings import get_settings

router = APIRouter()

@router.get("/maintenance")
async def get_maintenance_config():
    """メンテナンスポップアップ表示設定を取得"""
    settings = get_settings()
    return {"show_popup": settings.show_maintenance_popup}

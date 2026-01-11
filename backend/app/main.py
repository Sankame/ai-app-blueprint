from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.responses import JSONResponse
from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager
import logging
import traceback

from .api import chat, auth, sessions, payment, api_keys, developer_api, openai_chat, openai_models, config
from .database import engine, Base
from .auth.oauth import oauth
from .config import settings

logger = logging.getLogger(__name__)

# データベーステーブル作成
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 起動時
    Base.metadata.create_all(bind=engine)
    yield
    # 終了時の処理があればここに

app = FastAPI(
    title="LLM Web/API Application",
    description="AI LLMをWebとAPIで提供するアプリケーション",
    version="1.0.0",
    lifespan=lifespan
)

# グローバル例外ハンドラー
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception at {request.url.path}")
    logger.error(f"Error: {exc}")
    logger.debug(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)}
    )

# セッションミドルウェアを追加（OAuth認証に必要）
app.add_middleware(
    SessionMiddleware, 
    secret_key=settings.secret_key
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ルーターを追加
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(sessions.router, prefix="/api/v1", tags=["sessions"])
app.include_router(payment.router, prefix="/api/v1/payment", tags=["payment"])
app.include_router(api_keys.router, prefix="/api/v1/api-keys", tags=["api-keys"])
app.include_router(config.router, prefix="/api/v1/config", tags=["config"])
app.include_router(developer_api.router, prefix="/v1", tags=["legacy-api"])
app.include_router(openai_chat.router, prefix="/v1", tags=["openai-chat"])
app.include_router(openai_models.router, prefix="/v1", tags=["openai-models"])

@app.get("/")
async def root():
    return {"message": "LLM Web/API Application", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

"""
現在の認証機能のテスト（リファクタリング前の動作確認用）
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.models import User
import os
from unittest.mock import patch

# テスト用のSQLiteデータベース
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def client():
    # テスト用データベースを作成
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
    # テスト後にテーブルを削除
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_user():
    """テスト用ユーザーデータ"""
    return {
        "email": "test@example.com",
        "name": "Test User",
        "google_id": "test_google_id",
        "avatar_url": "https://example.com/avatar.jpg"
    }

def test_create_access_token():
    """JWTトークン作成のテスト"""
    from app.api.auth import create_access_token
    
    test_data = {"sub": "123", "email": "test@example.com"}
    token = create_access_token(test_data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0

def test_auth_me_without_token(client):
    """認証なしでの/auth/meアクセステスト"""
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert "Not authenticated" in response.json()["detail"]

def test_auth_me_with_invalid_token(client):
    """無効なトークンでの/auth/meアクセステスト"""
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401
    assert "Invalid token" in response.json()["detail"]

def test_logout_endpoint(client):
    """ログアウトエンドポイントのテスト"""
    response = client.post("/auth/logout")
    assert response.status_code == 200
    assert response.json()["message"] == "Logged out successfully"

def test_sessions_without_auth(client):
    """認証なしでのセッション一覧取得テスト"""
    response = client.get("/api/sessions")
    assert response.status_code == 401

def test_create_session_without_auth(client):
    """認証なしでのセッション作成テスト"""
    response = client.post("/api/sessions", json={"title": "Test Session"})
    assert response.status_code == 401

class TestAuthIntegration:
    """認証機能の統合テスト"""
    
    def test_jwt_token_validation_consistency(self):
        """auth.pyとsessions.pyでのJWT検証の一貫性テスト"""
        from app.api.auth import SECRET_KEY, ALGORITHM
        from app.api.sessions import SECRET_KEY as SESSIONS_SECRET_KEY, ALGORITHM as SESSIONS_ALGORITHM
        
        # 両ファイルで同じ設定が使われていることを確認
        assert SECRET_KEY == SESSIONS_SECRET_KEY
        assert ALGORITHM == SESSIONS_ALGORITHM
    
    def test_user_extraction_logic_consistency(self):
        """ユーザー抽出ロジックの一貫性テスト"""
        # 現在は重複したロジックがあることを確認（リファクタリング対象）
        from app.api.auth import get_current_user
        from app.api.sessions import get_user_from_token
        
        # 両方の関数が存在することを確認
        assert callable(get_current_user)
        assert callable(get_user_from_token)

if __name__ == "__main__":
    pytest.main([__file__])

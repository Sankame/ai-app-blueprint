"""
新しいサービスクラスのテスト
"""
import pytest
import os
from unittest.mock import patch, MagicMock

# テスト用環境変数を設定
os.environ["SECRET_KEY"] = "test-secret-key"

def test_auth_service_import():
    """AuthServiceのインポートテスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.services.auth_service import AuthService, auth_service
        
        # クラスとインスタンスが正常に作成されることを確認
        assert AuthService is not None
        assert auth_service is not None
        assert isinstance(auth_service, AuthService)

def test_user_service_import():
    """UserServiceのインポートテスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.services.user_service import UserService, user_service
        
        # クラスとインスタンスが正常に作成されることを確認
        assert UserService is not None
        assert user_service is not None
        assert isinstance(user_service, UserService)

def test_session_service_import():
    """SessionServiceのインポートテスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.services.session_service import SessionService, session_service
        
        # クラスとインスタンスが正常に作成されることを確認
        assert SessionService is not None
        assert session_service is not None
        assert isinstance(session_service, SessionService)

def test_auth_service_token_creation():
    """AuthServiceのトークン作成テスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.services.auth_service import auth_service
        
        # トークン作成テスト
        test_data = {"sub": "123", "email": "test@example.com"}
        token = auth_service.create_access_token(test_data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

def test_auth_service_token_verification():
    """AuthServiceのトークン検証テスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.services.auth_service import auth_service
        
        # トークン作成と検証
        test_data = {"sub": "123", "email": "test@example.com"}
        token = auth_service.create_access_token(test_data)
        
        # トークン検証
        payload = auth_service.verify_token(token)
        
        assert payload["sub"] == "123"
        assert payload["email"] == "test@example.com"
        assert "exp" in payload

def test_config_import():
    """設定ファイルのインポートテスト"""
    from app.config.auth_config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
    
    assert SECRET_KEY == "test-secret-key"
    assert ALGORITHM == "HS256"
    assert ACCESS_TOKEN_EXPIRE_MINUTES == 30

if __name__ == "__main__":
    pytest.main([__file__])

"""
新しいユーティリティクラスのテスト
"""
import pytest
import os
from unittest.mock import patch, MagicMock

# テスト用環境変数を設定
os.environ["SECRET_KEY"] = "test-secret-key"

def test_constants_import():
    """定数ファイルのインポートテスト"""
    from app.utils.constants import JWT_SECRET_KEY, JWT_ALGORITHM, ERROR_MESSAGES
    
    assert JWT_SECRET_KEY == "test-secret-key"
    assert JWT_ALGORITHM == "HS256"
    assert "NOT_AUTHENTICATED" in ERROR_MESSAGES
    assert "INVALID_TOKEN" in ERROR_MESSAGES

def test_jwt_utils_import():
    """JWTユーティリティのインポートテスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.utils.jwt_utils import JWTUtils, jwt_utils
        
        assert JWTUtils is not None
        assert jwt_utils is not None
        assert isinstance(jwt_utils, JWTUtils)

def test_jwt_token_creation():
    """JWTトークン作成テスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.utils.jwt_utils import jwt_utils
        
        test_data = {"sub": "123", "email": "test@example.com"}
        token = jwt_utils.create_token(test_data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

def test_jwt_token_verification():
    """JWTトークン検証テスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.utils.jwt_utils import jwt_utils
        
        # トークン作成と検証
        test_data = {"sub": "123", "email": "test@example.com"}
        token = jwt_utils.create_token(test_data)
        
        # トークン検証
        payload = jwt_utils.verify_token(token)
        
        assert payload["sub"] == "123"
        assert payload["email"] == "test@example.com"
        assert "exp" in payload

def test_jwt_user_id_extraction():
    """ユーザーID抽出テスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.utils.jwt_utils import jwt_utils
        
        # トークン作成
        test_data = {"sub": "123", "email": "test@example.com"}
        token = jwt_utils.create_token(test_data)
        
        # ユーザーID抽出
        user_id = jwt_utils.extract_user_id(token)
        
        assert user_id == 123

def test_auth_utils_import():
    """認証ユーティリティのインポートテスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.utils.auth_utils import AuthUtils, auth_utils
        
        assert AuthUtils is not None
        assert auth_utils is not None
        assert isinstance(auth_utils, AuthUtils)

def test_token_extraction():
    """トークン抽出テスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.utils.auth_utils import auth_utils
        
        # モックリクエスト作成
        mock_request = MagicMock()
        mock_request.headers.get.return_value = "Bearer test_token_123"
        
        # トークン抽出
        token = auth_utils.extract_token_from_request(mock_request)
        
        assert token == "test_token_123"

def test_token_extraction_no_header():
    """認証ヘッダーなしのテスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.utils.auth_utils import auth_utils
        
        # モックリクエスト作成（認証ヘッダーなし）
        mock_request = MagicMock()
        mock_request.headers.get.return_value = None
        
        # トークン抽出
        token = auth_utils.extract_token_from_request(mock_request)
        
        assert token is None

if __name__ == "__main__":
    pytest.main([__file__])

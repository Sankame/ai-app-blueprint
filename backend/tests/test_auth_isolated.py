"""
認証機能の分離テスト（データベース接続なし）
"""
import pytest
import os
from unittest.mock import patch, MagicMock

# テスト用環境変数を設定
os.environ["DATABASE_URL"] = "sqlite:///test.db"
os.environ["SECRET_KEY"] = "test-secret-key"

def test_jwt_token_creation():
    """JWTトークン作成の単体テスト"""
    # データベース接続をモック
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.api.auth import create_access_token, SECRET_KEY, ALGORITHM
        
        # トークン作成テスト
        test_data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(test_data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
        
        # JWT設定の確認
        assert SECRET_KEY == "test-secret-key"
        assert ALGORITHM == "HS256"

def test_jwt_decode():
    """JWTトークンのデコードテスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.api.auth import create_access_token
        from jose import jwt
        
        # トークン作成
        test_data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(test_data)
        
        # トークンデコード
        decoded = jwt.decode(token, "test-secret-key", algorithms=["HS256"])
        
        assert decoded["sub"] == "123"
        assert decoded["email"] == "test@example.com"
        assert "exp" in decoded

def test_constants_consistency():
    """auth.pyとsessions.pyの定数一貫性テスト"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        from app.api.auth import SECRET_KEY as AUTH_SECRET, ALGORITHM as AUTH_ALGO
        from app.api.sessions import SECRET_KEY as SESSION_SECRET, ALGORITHM as SESSION_ALGO
        
        # 両ファイルで同じ設定が使われていることを確認
        assert AUTH_SECRET == SESSION_SECRET
        assert AUTH_ALGO == SESSION_ALGO

def test_duplicate_logic_detection():
    """重複ロジックの検出（リファクタリング対象の確認）"""
    with patch('app.database.create_engine'), \
         patch('app.database.sessionmaker'):
        
        # auth.pyとsessions.pyの両方にJWT検証ロジックがあることを確認
        import app.api.auth as auth_module
        import app.api.sessions as sessions_module
        
        # 両方のモジュールにSECRET_KEYとALGORITHMが定義されている（重複）
        assert hasattr(auth_module, 'SECRET_KEY')
        assert hasattr(auth_module, 'ALGORITHM')
        assert hasattr(sessions_module, 'SECRET_KEY')
        assert hasattr(sessions_module, 'ALGORITHM')
        
        # 両方のモジュールにJWT処理ロジックがある（重複）
        assert hasattr(sessions_module, 'get_user_from_token')
        assert hasattr(auth_module, 'get_current_user')

if __name__ == "__main__":
    pytest.main([__file__])

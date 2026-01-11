"""
現在の認証機能の基本テスト（リファクタリング前の動作確認用）
"""
import pytest
import os

def test_create_access_token():
    """JWTトークン作成のテスト"""
    from app.api.auth import create_access_token
    
    test_data = {"sub": "123", "email": "test@example.com"}
    token = create_access_token(test_data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0

def test_jwt_constants_consistency():
    """auth.pyとsessions.pyでのJWT設定の一貫性テスト"""
    from app.api.auth import SECRET_KEY, ALGORITHM
    from app.api.sessions import SECRET_KEY as SESSIONS_SECRET_KEY, ALGORITHM as SESSIONS_ALGORITHM
    
    # 両ファイルで同じ設定が使われていることを確認
    assert SECRET_KEY == SESSIONS_SECRET_KEY
    assert ALGORITHM == SESSIONS_ALGORITHM

def test_auth_functions_exist():
    """認証関数の存在確認"""
    from app.api.auth import create_access_token, get_current_user
    from app.api.sessions import get_user_from_token
    
    # 関数が存在することを確認
    assert callable(create_access_token)
    assert callable(get_current_user)
    assert callable(get_user_from_token)

def test_models_exist():
    """モデルクラスの存在確認"""
    from app.models import User, ChatSession, Message
    
    # モデルクラスが存在することを確認
    assert User is not None
    assert ChatSession is not None
    assert Message is not None

if __name__ == "__main__":
    pytest.main([__file__])

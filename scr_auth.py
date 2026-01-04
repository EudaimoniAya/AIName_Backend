# test_jwt.py
import jwt
from datetime import datetime, timedelta
from core.auth import TokenTypeEnum, AuthHandler


def test_manual():
    """手动测试 JWT 生成和解析"""
    secret = "111ashffejkabczlqosdfgerturtusdfwegssdg"
    user_id = 4

    # 生成 payload
    payload = {
        "iss": str(user_id),  # 字符串
        "sub": TokenTypeEnum.ACCESS_TOKEN.value,  # 字符串
        "iat": int(datetime.utcnow().timestamp()),
        "exp": int((datetime.utcnow() + timedelta(days=15)).timestamp()),
        "type": TokenTypeEnum.ACCESS_TOKEN.value
    }

    # 生成 token
    token = jwt.encode(payload, secret, algorithm="HS256")
    print(f"Generated token: {token}")

    # 解码
    decoded = jwt.decode(token, secret, algorithms=["HS256"])
    print(f"Decoded payload: {decoded}")

    # 测试获取用户ID
    try:
        user_id_from_token = int(decoded.get("iss", 0))
        print(f"User ID from token: {user_id_from_token}")
    except Exception as e:
        print(f"Error extracting user ID: {e}")


def test_auth_handler():
    """测试 AuthHandler"""
    handler = AuthHandler()

    # 生成 token
    tokens = handler.encode_login_token(4)
    print(f"Access token: {tokens['access_token']}")
    print(f"Refresh token: {tokens['refresh_token']}")

    # 解码验证
    try:
        user_id = handler.decode_access_token(tokens['access_token'])
        print(f"Decoded user ID: {user_id}")
    except Exception as e:
        print(f"Error decoding access token: {e}")

    # 解码 refresh token
    try:
        user_id = handler.decode_refresh_token(tokens['refresh_token'])
        print(f"Decoded user ID from refresh: {user_id}")
    except Exception as e:
        print(f"Error decoding refresh token: {e}")


if __name__ == "__main__":
    print("=== Manual Test ===")
    test_manual()
    print("\n=== AuthHandler Test ===")
    test_auth_handler()
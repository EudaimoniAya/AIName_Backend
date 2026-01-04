"""
在登录成功后，要根据用户id创建一个JWToken返回给用户，后期用户访问一些需要登录的接口时，
再把这个JWToken放到请求头中，来实现身份验证。
"""
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from enum import Enum
from settings import settings
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN
import jwt
from threading import Lock


class SingletonMeta(type):
    _instances = {}
    _lock = Lock()

    def __call__(cls, *args, **kwargs):
        with cls._lock:
            if cls not in cls._instances:
                instance = super().__call__(*args, **kwargs)
                cls._instances[cls] = instance
        return cls._instances[cls]


class TokenTypeEnum(Enum):
    ACCESS_TOKEN = "access_token"
    REFRESH_TOKEN = "refresh_token"


class AuthHandler(metaclass=SingletonMeta):
    security = HTTPBearer()

    def __init__(self):
        self.secret = settings.jwt_secret_key
        self.algorithm = "HS256"

    def _encode_token(self, user_id: int, token_type: TokenTypeEnum):
        """生成 JWT Token"""
        now = datetime.utcnow()

        if token_type == TokenTypeEnum.ACCESS_TOKEN:
            expires_delta = settings.jwt_access_token_expires
        else:
            expires_delta = settings.jwt_refresh_token_expires

        expire = now + expires_delta

        payload = {
            "iss": str(user_id),  # 用户ID转为字符串
            "sub": token_type.value,  # 使用枚举值（字符串）
            "iat": int(now.timestamp()),  # 签发时间
            "exp": int(expire.timestamp()),  # 过期时间
            "type": token_type.value  # 明确标注token类型
        }

        return jwt.encode(
            payload,
            self.secret,
            algorithm=self.algorithm
        )

    def encode_login_token(self, user_id: int):
        """生成登录 Token 对"""
        access_token = self._encode_token(user_id, TokenTypeEnum.ACCESS_TOKEN)
        refresh_token = self._encode_token(user_id, TokenTypeEnum.REFRESH_TOKEN)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    def encode_update_token(self, user_id: int):
        """生成更新的 Access Token"""
        access_token = self._encode_token(user_id, TokenTypeEnum.ACCESS_TOKEN)
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

    def decode_access_token(self, token: str):
        """解码并验证 Access Token"""
        try:
            payload = jwt.decode(
                token,
                self.secret,
                algorithms=[self.algorithm],
                options={"require": ["exp", "iat", "iss", "sub"]}
            )

            # 验证 Token 类型
            if payload.get("sub") != TokenTypeEnum.ACCESS_TOKEN.value:
                raise HTTPException(
                    status_code=HTTP_403_FORBIDDEN,
                    detail="Invalid token type: not an access token"
                )

            # 返回用户 ID
            try:
                user_id = int(payload.get("iss", 0))
                if user_id <= 0:
                    raise HTTPException(
                        status_code=HTTP_403_FORBIDDEN,
                        detail="Invalid user ID"
                    )
                return user_id
            except (ValueError, TypeError):
                raise HTTPException(
                    status_code=HTTP_403_FORBIDDEN,
                    detail="Invalid user ID format"
                )

        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN,
                detail="Access token has expired"
            )
        except jwt.InvalidTokenError as e:
            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN,
                detail=f"Invalid access token: {str(e)}"
            )

    def decode_refresh_token(self, token: str):
        """解码并验证 Refresh Token"""
        try:
            payload = jwt.decode(
                token,
                self.secret,
                algorithms=[self.algorithm],
                options={"require": ["exp", "iat", "iss", "sub"]}
            )

            # 验证 Token 类型
            if payload.get("sub") != TokenTypeEnum.REFRESH_TOKEN.value:
                raise HTTPException(
                    status_code=HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type: not a refresh token"
                )

            # 返回用户 ID
            try:
                user_id = int(payload.get("iss", 0))
                if user_id <= 0:
                    raise HTTPException(
                        status_code=HTTP_401_UNAUTHORIZED,
                        detail="Invalid user ID"
                    )
                return user_id
            except (ValueError, TypeError):
                raise HTTPException(
                    status_code=HTTP_401_UNAUTHORIZED,
                    detail="Invalid user ID format"
                )

        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired"
            )
        except jwt.InvalidTokenError as e:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED,
                detail=f"Invalid refresh token: {str(e)}"
            )

    def auth_access_dependency(self, auth: HTTPAuthorizationCredentials = Depends(security)):
        """Access Token 验证依赖"""
        return self.decode_access_token(auth.credentials)

    def auth_refresh_dependency(self, auth: HTTPAuthorizationCredentials = Depends(security)):
        """Refresh Token 验证依赖"""
        return self.decode_refresh_token(auth.credentials)


# 创建全局实例
auth_handler = AuthHandler()

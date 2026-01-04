from datetime import datetime

import jwt
from fastapi import APIRouter, HTTPException
from core.auth import AuthHandler

router = APIRouter()
auth_handler = AuthHandler()


@router.get("/debug/token/{user_id}")
async def debug_token(user_id: int):
    """生成测试 Token"""
    tokens = auth_handler.encode_login_token(user_id)

    # 解码以验证
    try:
        payload = jwt.decode(
            tokens["access_token"],
            auth_handler.secret,
            algorithms=["HS256"]
        )
        return {
            "tokens": tokens,
            "decoded": payload,
            "expires_at": datetime.fromtimestamp(payload["exp"]).isoformat()
        }
    except Exception as e:
        return {"error": str(e), "tokens": tokens}


@router.post("/debug/verify")
async def verify_token(token: str):
    """验证 Token"""
    try:
        payload = auth_handler.decode_access_token(token)
        return {"valid": True, "user_id": payload}
    except HTTPException as e:
        return {"valid": False, "error": e.detail}
"""
웹 관리자 포털용 로그인 처리
"""
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from config import JWT_CONFIG
from tools.auth_db import get_user, record_login
from tools.auth_utils import verify_password, generate_jwt

COOKIE_NAME = "satc_admin_token"


def authenticate_web_login(
    username: str,
    password: str,
    admin_only: bool = True,
    ip_address: Optional[str] = None,
) -> Dict[str, Any]:
    """ID/PW 로그인 후 JWT 발급 (웹 포털용)"""
    username = (username or "").strip()
    if not username or not password:
        return {"status": "error", "message": "아이디와 비밀번호를 입력하세요."}

    user_data = get_user(username)
    if not user_data:
        record_login(username, None, ip_address, "failed: user not found")
        return {"status": "error", "message": "사용자 이름 또는 비밀번호가 올바르지 않습니다."}

    if not verify_password(password, user_data["password_hash"], user_data["salt"]):
        record_login(username, None, ip_address, "failed: invalid password")
        return {"status": "error", "message": "사용자 이름 또는 비밀번호가 올바르지 않습니다."}

    role = user_data["role"]
    if admin_only and role != "admin":
        record_login(username, None, ip_address, "failed: not admin")
        return {"status": "error", "message": "관리자(admin) 계정만 웹 포털에 로그인할 수 있습니다."}

    expiry_days = JWT_CONFIG["expiry_days"]
    token = generate_jwt(username, role=role, expires_in_days=expiry_days)
    record_login(username, None, ip_address, "success")

    return {
        "status": "success",
        "message": f"로그인 성공. '{username}'님 환영합니다!",
        "token": token,
        "username": username,
        "role": role,
        "token_type": "Bearer",
        "expires_in_days": expiry_days,
        "cookie_name": COOKIE_NAME,
        "cookie_max_age": expiry_days * 86400,
    }

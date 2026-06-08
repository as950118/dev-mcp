"""
관리자 권한 검증 헬퍼
"""
from typing import Any, Dict, Optional, Tuple

from tools.auth_utils import authenticate_session_or_token


def require_admin(
    session_id: Optional[str],
    token: Optional[str],
) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
    """
    관리자 권한 확인
    Returns: (is_admin, user_info, error_message)
    """
    is_auth, user_info = authenticate_session_or_token(session_id, token)
    if not is_auth:
        return False, None, "인증이 필요합니다. login 도구로 로그인하거나 token을 제공하세요."
    if user_info.get("role") != "admin":
        return False, user_info, "관리자(admin) 권한이 필요합니다."
    return True, user_info, None


def extract_auth_from_context(ctx, token: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    session_id = getattr(ctx, "session_id", None) if ctx else None
    return session_id, token

"""
감사 로그용 보조 도구들.
"""
import logging
from typing import Any, Dict

from fastmcp import Context

from primitives.audit_middleware import register_session_user

logger = logging.getLogger(__name__)


def setup_audit_tools(mcp):
    """Audit 관련 MCP Tool 등록."""

    def _register(user_id: str, ctx: Context | None) -> Dict[str, Any]:
        session_id = getattr(ctx, "session_id", None) if ctx else None
        if not session_id:
            return {
                "status": "error",
                "message": "세션 ID를 확인할 수 없습니다.",
            }
        register_session_user(str(session_id), user_id)
        return {
            "status": "success",
            "message": f"session={str(session_id)[:8]}... 에 user_id='{user_id}' 등록 완료",
            "session_id": str(session_id),
            "user_id": user_id,
        }

    @mcp.tool()
    def login(user_id: str, ctx: Context = None) -> Dict[str, Any]:
        """
        현재 MCP 세션에 사용자 ID를 등록합니다 (audit 보조용).

        **권장:** Cursor MCP 연결 시 OAuth 로그인(/oauth/login)을 사용하면
        mcp_audit_log.user_id 에 CMP login_id 가 자동 기록됩니다.

        OAuth 없이 세션만 식별해야 할 때 이 tool 을 호출하세요.
        Cursor는 turn 마다 MCP 세션이 바뀔 수 있어, 필요 시 매 turn 재호출이 안전합니다.

        Args:
            user_id: 사용자 식별자 (login_id 또는 이메일, 예: 'imchaewon')
        """
        return _register(user_id, ctx)

    @mcp.tool()
    def audit_identify(user_id: str, ctx: Context = None) -> Dict[str, Any]:
        """`login`의 별칭. 동일 동작."""
        return _register(user_id, ctx)

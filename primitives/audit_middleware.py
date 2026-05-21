"""
모든 MCP tool 호출을 감사 로그로 기록하는 FastMCP 미들웨어.

- 사용자 식별 우선순위:
    1) HTTP 헤더 X-User-Email (Cursor mcp.json의 headers 블록에서 주입)
    2) 환경변수 SATC_USER
    3) "unknown"
- args에 토큰/비밀번호류는 마스킹(`***`)
- 응답 본문은 저장하지 않고 status/duration/에러만 기록 (용량 절감)
- DB 쓰기는 fail-open: 실패해도 tool 호출 자체는 영향 없음
"""
import logging
import os
import time
from typing import Any, Tuple

from fastmcp.server.middleware import Middleware, MiddlewareContext

try:
    from fastmcp.server.dependencies import get_http_headers, get_http_request
except Exception:  # pragma: no cover - 안전망
    def get_http_headers():
        return {}

    def get_http_request():
        return None

from clients.audit_log_client import audit_log_client
from primitives.user_path_middleware import current_user_var

logger = logging.getLogger("AuditMiddleware")

# 키 이름에 이 substring이 포함되면 값 마스킹 (대소문자 무시)
_SENSITIVE_KEY_SUBSTRINGS = (
    "token",
    "password",
    "passwd",
    "secret",
    "api_key",
    "apikey",
    "private",
    "auth",
    "credential",
)

_MASK = "***"


def _is_sensitive_key(key: str) -> bool:
    k = key.lower()
    return any(s in k for s in _SENSITIVE_KEY_SUBSTRINGS)


def _mask(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            k: (_MASK if _is_sensitive_key(k) else _mask(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [_mask(v) for v in value]
    if isinstance(value, tuple):
        return tuple(_mask(v) for v in value)
    return value


def _identify_user() -> Tuple[str, str]:
    """반환: (user_id, source) — source는 'header' | 'query' | 'path' | 'env' | 'unknown'

    우선순위:
      1) HTTP 헤더 X-User-Email / X-User
      2) URL 쿼리 ?user=... 또는 ?user_email=...
      3) URL path  /mcp/u/{user_id}/...  (UserPathASGIMiddleware가 contextvar에 세팅)
      4) 환경변수 SATC_USER
      5) "unknown"
    """
    # 1) 헤더
    try:
        headers = get_http_headers() or {}
        for key in ("x-user-email", "X-User-Email", "x-user", "X-User"):
            value = headers.get(key)
            if value:
                return value.strip(), "header"
    except Exception:
        pass

    # 2) URL 쿼리스트링
    try:
        request = get_http_request()
        if request is not None:
            qp = request.query_params
            for key in ("user_email", "user"):
                value = qp.get(key)
                if value:
                    return value.strip(), "query"
    except Exception:
        pass

    # 3) URL path 프리픽스 (/mcp/u/<user_id>)
    try:
        path_user = current_user_var.get()
        if path_user:
            return path_user, "path"
    except Exception:
        pass

    # 4) 환경변수
    env_user = os.getenv("SATC_USER")
    if env_user:
        return env_user.strip(), "env"

    return "unknown", "unknown"


def _extract_session_id(context: MiddlewareContext) -> Any:
    fmcp_ctx = getattr(context, "fastmcp_context", None)
    if fmcp_ctx is None:
        return None
    return getattr(fmcp_ctx, "session_id", None)


class AuditMiddleware(Middleware):
    """모든 tool 호출 전후로 감사 로그를 기록."""

    async def on_call_tool(self, context, call_next):
        message = context.message
        tool_name = getattr(message, "name", "<unknown>")
        raw_args = getattr(message, "arguments", None) or {}
        # raw_args가 dict가 아닐 수도 있어 보호
        try:
            masked_args = _mask(dict(raw_args))
        except Exception:
            masked_args = {"_unparseable": True}

        user_id, user_source = _identify_user()
        session_id = _extract_session_id(context)

        start = time.monotonic()
        status = "success"
        error_message = None

        try:
            result = await call_next(context)
            return result
        except Exception as e:
            status = "error"
            error_message = f"{type(e).__name__}: {e}"
            raise
        finally:
            duration_ms = int((time.monotonic() - start) * 1000)
            try:
                audit_log_client.record(
                    user_id=user_id,
                    user_source=user_source,
                    session_id=str(session_id) if session_id is not None else None,
                    tool_name=tool_name,
                    args=masked_args,
                    status=status,
                    duration_ms=duration_ms,
                    error_message=error_message,
                )
            except Exception as e:
                # 어떤 경우든 미들웨어가 tool 응답을 깨면 안 됨
                logger.warning(f"audit log 처리 실패 ({tool_name}): {e}")

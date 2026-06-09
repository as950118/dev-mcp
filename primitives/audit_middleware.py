"""
모든 MCP tool 호출을 감사 로그로 기록하는 FastMCP 미들웨어.

- 사용자 식별 우선순위:
    1) OAuth Bearer 토큰 claims (로그인 시 발급된 login_id / sub)
    2) HTTP 헤더 X-User-Email (Cursor mcp.json의 headers 블록에서 주입)
    3) URL 쿼리 / path
    4) 세션 등록 — login / audit_identify (보조)
    5) 환경변수 SATC_USER
    6) "unknown"
    (OAuth client_id 는 MCP 앱 식별자이므로 user_id 로 사용하지 않음)
- args에 토큰/비밀번호류는 마스킹(`***`)
- 응답 본문은 저장하지 않고 status/duration/에러만 기록 (용량 절감)
- DB 쓰기는 fail-open: 실패해도 tool 호출 자체는 영향 없음
"""
import logging
import os
import re
import time
from typing import Any, Tuple

_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)

from fastmcp.server.middleware import Middleware, MiddlewareContext

try:
    from fastmcp.server.dependencies import (
        get_access_token,
        get_http_headers,
        get_http_request,
    )
except Exception:  # pragma: no cover - 안전망
    def get_http_headers():
        return {}

    def get_http_request():
        return None

    def get_access_token():
        return None

from clients.audit_log_client import audit_log_client
from primitives.user_path_middleware import current_user_var

logger = logging.getLogger("AuditMiddleware")

# 세션 단위 사용자 식별 저장소
# 키: MCP session_id (FastMCP의 Context.session_id), 값: 사용자 식별자
# `audit_identify` tool로 사용자가 명시적으로 등록한 ID를 같은 세션 내 후속 호출에 적용
_session_user_map: dict[str, str] = {}


def register_session_user(session_id: str, user_id: str) -> None:
    """audit_identify tool에서 호출. 현재 세션에 사용자 ID를 매핑."""
    if not session_id or not user_id:
        return
    _session_user_map[session_id] = user_id.strip()
    logger.info(f"[audit_identify] session={session_id[:8]}... → user={user_id}")


def _lookup_session_user(session_id: Any) -> str | None:
    if not session_id:
        return None
    return _session_user_map.get(str(session_id))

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


def _is_uuid_like(value: str) -> bool:
    return bool(_UUID_RE.match(value.strip()))


def _user_from_oauth_token(token: Any) -> str | None:
    """OAuth access token 에서 사람 식별자(login_id) 추출. client_id(UUID) 는 제외."""
    claims = getattr(token, "claims", None) or {}
    if isinstance(claims, dict):
        for key in ("email", "preferred_username", "username", "sub", "name"):
            raw = claims.get(key)
            if not raw:
                continue
            value = str(raw).strip()
            if value and not _is_uuid_like(value):
                return value
    for attr in ("email", "username", "preferred_username", "sub", "name"):
        value = getattr(token, attr, None)
        if value:
            text = str(value).strip()
            if text and not _is_uuid_like(text):
                return text
    return None


def _identify_user(session_id: Any = None) -> Tuple[str, str]:
    """반환: (user_id, source) — 'oauth' | 'header' | 'query' | 'path' | 'session' | 'env' | 'unknown'

    우선순위:
      1) OAuth Bearer 토큰 claims (login_id)
      2) HTTP 헤더 X-User-Email / X-User
      3) URL 쿼리 ?user=...
      4) URL path  /mcp/u/{user_id}/...
      5) 세션 등록 — login / audit_identify
      6) 환경변수 SATC_USER
      7) "unknown"
    """
    _session_user = _lookup_session_user(session_id) if session_id else None

    # 1) OAuth access token (사용자 claims 만; client_id 제외)
    try:
        token = get_access_token()
        if token is not None:
            oauth_user = _user_from_oauth_token(token)
            if oauth_user:
                return oauth_user, "oauth"
    except Exception:
        pass

    # 2) 헤더
    try:
        headers = get_http_headers() or {}
        for key in ("x-user-email", "X-User-Email", "x-user", "X-User"):
            value = headers.get(key)
            if value:
                return value.strip(), "header"
    except Exception:
        pass

    # 4) URL 쿼리스트링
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

    # 4) URL path 프리픽스 (/mcp/u/<user_id>)
    try:
        path_user = current_user_var.get()
        if path_user:
            return path_user, "path"
    except Exception:
        pass

    # 5) 세션 등록 (login / audit_identify)
    if _session_user:
        return _session_user, "session"

    # 6) 환경변수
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
        logger.warning(f"on_call_tool fired: {tool_name}")
        raw_args = getattr(message, "arguments", None) or {}
        # raw_args가 dict가 아닐 수도 있어 보호
        try:
            masked_args = _mask(dict(raw_args))
        except Exception:
            masked_args = {"_unparseable": True}

        session_id = _extract_session_id(context)
        user_id, user_source = _identify_user(session_id=session_id)

        start = time.monotonic()
        status = "success"
        error_message = None

        from clients.api_audit import (
            begin_audit_extra_args,
            get_audit_extra_args,
            reset_audit_extra_args,
            reset_mcp_tool_audit_active,
            set_mcp_tool_audit_active,
        )

        audit_token = set_mcp_tool_audit_active(True)
        extra_args_token = begin_audit_extra_args()
        try:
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
                        session_id=str(session_id) if session_id is not None else None,
                        tool_name=tool_name,
                        args={**masked_args, **get_audit_extra_args()},
                        status=status,
                        duration_ms=duration_ms,
                        error_message=error_message,
                    )
                except Exception as e:
                    # 어떤 경우든 미들웨어가 tool 응답을 깨면 안 됨
                    logger.warning(f"audit log 처리 실패 ({tool_name}): {e}")
        finally:
            reset_audit_extra_args(extra_args_token)
            reset_mcp_tool_audit_active(audit_token)

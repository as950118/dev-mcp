"""
HTTP path 기반 사용자 식별 ASGI 미들웨어.

각 Cursor 사용자가 본인 mcp.json에 다음과 같이 자기 식별자를 박은 URL을 사용:

    "url": "http://127.0.0.1:5555/mcp/u/cw.im@okestro.com"

이 미들웨어가 path에서 user_id를 잘라 contextvar에 저장하고, 실제 MCP 핸들러로
forward할 때는 path를 /mcp 로 rewrite해서 FastMCP의 기본 라우트(/mcp)에 매칭되게 함.

audit_middleware._identify_user()가 이 contextvar를 읽어서 user_source='path'로 기록.
"""
import logging
import re
from contextvars import ContextVar
from typing import Optional
from urllib.parse import unquote

logger = logging.getLogger("UserPathMiddleware")

# [DEBUG] 진단용 파일 로그 (Cursor가 보내는 path 캡처)
_DEBUG_LOG_PATH = "/tmp/satc-path-debug.log"
try:
    _fh = logging.FileHandler(_DEBUG_LOG_PATH, mode="a", encoding="utf-8")
    _fh.setLevel(logging.INFO)
    _fh.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    logger.addHandler(_fh)
    logger.setLevel(logging.INFO)
except Exception:
    pass

# 현재 요청의 사용자 식별자 (없으면 None)
current_user_var: ContextVar[Optional[str]] = ContextVar("current_user_var", default=None)

# /mcp/u/{user_id}[/...rest...] 패턴
# user_id에 @, . 등 일반 이메일 문자 허용. / 만 구분자로 사용.
_USER_PATH_RE = re.compile(r"^(/mcp)/u/([^/]+)(/.*)?$")


class UserPathASGIMiddleware:
    """ASGI 미들웨어: /mcp/u/{user}/... → /mcp/... 로 rewrite + user_id를 contextvar에 저장."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        # [DEBUG] PoC용: path + Authorization 헤더 존재 여부 캡처
        _has_auth = "no"
        try:
            for hk, hv in scope.get("headers") or []:
                if hk == b"authorization":
                    # 토큰 자체는 길어서 prefix 일부만 (마스킹)
                    val = hv.decode("latin-1", "replace")
                    _has_auth = val[:25] + ("..." if len(val) > 25 else "")
                    break
        except Exception:
            _has_auth = "parse-error"
        logger.info(
            f"[DEBUG] incoming path={path!r} method={scope.get('method')} auth={_has_auth!r}"
        )
        match = _USER_PATH_RE.match(path)
        if not match:
            await self.app(scope, receive, send)
            return

        base = match.group(1)              # "/mcp"
        user_raw = match.group(2)          # "cw.im@okestro.com" (URL-encoded이면 디코드)
        rest = match.group(3) or ""        # "/..." or ""

        try:
            user_id = unquote(user_raw).strip()
        except Exception:
            user_id = user_raw

        new_path = base + rest             # "/mcp" + (optional "/...")
        new_scope = dict(scope)
        new_scope["path"] = new_path
        new_scope["raw_path"] = new_path.encode("utf-8")

        token = current_user_var.set(user_id if user_id else None)
        try:
            await self.app(new_scope, receive, send)
        finally:
            current_user_var.reset(token)

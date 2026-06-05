"""
MariaDB(bzcm_user) 기반 OAuth + 로그인 화면.

Cursor MCP OAuth 연결 시 /authorize → /oauth/login 에서 CMP 계정으로 로그인하고,
발급된 access token claims.sub 에 login_id 가 들어가 audit 에 기록된다.
"""
from __future__ import annotations

import html
import json
import logging
import os
import re
import secrets
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import quote

import pymysql
from fastmcp.server.auth.auth import AccessToken
from fastmcp.server.auth.providers.in_memory import (
    DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS,
    DEFAULT_AUTH_CODE_EXPIRY_SECONDS,
    InMemoryOAuthProvider,
)
from mcp.server.auth.provider import (
    AuthorizationCode,
    AuthorizationParams,
    AuthorizeError,
    RefreshToken,
    TokenError,
    construct_redirect_uri,
)
from mcp.server.auth.handlers.authorize import AuthorizationHandler
from mcp.server.auth.settings import ClientRegistrationOptions
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from pydantic import AnyHttpUrl
from pymysql.cursors import DictCursor
from starlette.requests import Request
from starlette.responses import HTMLResponse, Response
from starlette.routing import Route

from config import MARIADB_CONFIG
from providers.cmp_password import verify_cmp_password
from providers.oauth_success import oauth_login_success_response

logger = logging.getLogger("MariaDBAuthProvider")

_DEFAULT_CLIENT_STORE = Path(__file__).resolve().parent.parent / ".data" / "oauth_clients.json"
_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def _is_uuid_like(value: str) -> bool:
    return bool(_UUID_RE.match(value.strip()))


def _claims_for_login(login_id: str) -> dict[str, Any]:
    return {
        "sub": login_id,
        "preferred_username": login_id,
        "name": login_id,
    }


def _human_login_id_from_claims(claims: dict[str, Any] | None) -> str | None:
    if not claims:
        return None
    for key in ("sub", "preferred_username", "name", "email", "username"):
        raw = claims.get(key)
        if not raw:
            continue
        value = str(raw).strip()
        if value and not _is_uuid_like(value):
            return value
    return None


_CLIENT_NOT_FOUND_HTML = """<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"/><title>SATC MCP — 클라이언트 재등록 필요</title>
<style>body {{ font-family: system-ui,sans-serif; max-width: 520px; margin: 48px auto; line-height: 1.5; }}
ol {{ padding-left: 1.2rem; }}</style></head>
<body>
  <h2>MCP OAuth 클라이언트를 찾을 수 없습니다</h2>
  <p>서버가 재시작되면서 이전에 등록된 Cursor 클라이언트 정보가 사라졌습니다.
     (client_id: <code>{client_id}</code>)</p>
  <p><strong>Cursor에서 아래 순서로 다시 연결하세요.</strong></p>
  <ol>
    <li>Cursor <strong>Settings → Tools &amp; MCP</strong></li>
    <li><strong>satc</strong> 서버 <strong>끄기(Off)</strong></li>
    <li>Cursor <strong>완전 종료 후 재실행</strong> (권장)</li>
    <li><strong>satc</strong> 다시 <strong>켜기(On)</strong> → Connect</li>
    <li>이 페이지(로그인 화면)가 나오면 CMP 계정으로 로그인</li>
  </ol>
  <p>그래도 안 되면 <code>~/.cursor/mcp.json</code> 에서 satc 항목을 잠시 제거했다가 다시 추가하세요.</p>
</body></html>
"""


@dataclass
class _PendingAuth:
    client: OAuthClientInformationFull
    params: AuthorizationParams


_LOGIN_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8"/>
  <title>SATC MCP 로그인</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 400px; margin: 48px auto; }}
    label {{ display: block; margin: 12px 0 4px; }}
    input {{ width: 100%; padding: 8px; box-sizing: border-box; }}
    button {{ margin-top: 16px; padding: 10px 16px; width: 100%; }}
    .err {{ color: #c00; margin-top: 12px; }}
  </style>
</head>
<body>
  <h2>SATC MCP 로그인</h2>
  <p>CMP 계정으로 로그인하면 Cursor MCP 연동이 완료됩니다.</p>
  <form method="post" action="/oauth/login">
    <input type="hidden" name="state" value="{state}"/>
    <label>Login ID</label>
    <input name="username" type="text" required autocomplete="username" value="{username}"/>
    <label>Password (CMP 로그인 비밀번호)</label>
    <input name="password" type="password" required autocomplete="current-password"/>
    <button type="submit">로그인</button>
  </form>
  {error_block}
</body>
</html>
"""


def _render_login_html(*, state: str = "", username: str = "", error_block: str = "") -> str:
    return _LOGIN_HTML.format(
        state=state,
        username=html.escape(username, quote=True),
        error_block=error_block,
    )


class MariaDBAuthProvider(InMemoryOAuthProvider):
    """MariaDB 사용자 검증 + OAuth 로그인 UI."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._pending: Dict[str, _PendingAuth] = {}
        self._code_owners: Dict[str, str] = {}
        self._refresh_login_id: Dict[str, str] = {}
        self._client_store_path = Path(
            os.getenv("SATC_OAUTH_CLIENTS_FILE", str(_DEFAULT_CLIENT_STORE))
        )
        self._load_persisted_clients()

    def _load_persisted_clients(self) -> None:
        path = self._client_store_path
        if not path.exists():
            return
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return
            for client_id, data in raw.items():
                try:
                    self.clients[client_id] = OAuthClientInformationFull.model_validate(data)
                except Exception as e:
                    logger.warning(f"OAuth client 로드 스킵 ({client_id}): {e}")
            logger.info(f"OAuth client {len(self.clients)}건 복원: {path}")
        except Exception as e:
            logger.error(f"OAuth client 저장소 로드 실패 ({path}): {e}")

    def _save_persisted_clients(self) -> None:
        path = self._client_store_path
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                cid: client.model_dump(mode="json")
                for cid, client in self.clients.items()
            }
            path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except Exception as e:
            logger.error(f"OAuth client 저장 실패 ({path}): {e}")

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        await super().register_client(client_info)
        self._save_persisted_clients()
        logger.info(f"OAuth client 등록/갱신: {client_info.client_id}")

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        client = await super().get_client(client_id)
        if client is None:
            self._load_persisted_clients()
            client = await super().get_client(client_id)
        return client

    def _cmp_db_connect(self):
        """cmp_common.bzcm_user / bzcm_password 조회용 DB 연결."""
        host = os.getenv("MCP_AUDIT_HOST") or MARIADB_CONFIG.get("host", "172.10.50.30")
        port = int(os.getenv("MCP_AUDIT_PORT") or MARIADB_CONFIG.get("port", 32006))
        user = os.getenv("MCP_AUDIT_USER") or MARIADB_CONFIG.get("user", "maestro")
        password = os.getenv("MCP_AUDIT_PASSWORD") or MARIADB_CONFIG.get("password", "")
        database = os.getenv("MCP_AUDIT_DATABASE") or "cmp_common"
        return pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=True,
        )

    async def validate_user(self, username: str, password: str) -> Optional[dict[str, Any]]:
        """bzcm_user / bzcm_password — 평문 비밀번호를 PBKDF2 등으로 검증."""
        login_id = (username or "").strip()
        plain_password = password or ""
        if not login_id or not plain_password:
            return None

        try:
            connection = self._cmp_db_connect()
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT u.login_id, p.hashed_password, p.credential_data
                    FROM cmp_common.bzcm_user u
                    INNER JOIN cmp_common.bzcm_password p ON u.user_id = p.user_id
                    WHERE u.login_id = %s
                    ORDER BY p.created_at DESC
                    LIMIT 1
                    """,
                    (login_id,),
                )
                row = cursor.fetchone()
            connection.close()

            if not row:
                logger.info(f"OAuth login: user not found login_id={login_id!r}")
                return None

            if verify_cmp_password(
                plain_password,
                row["hashed_password"],
                row["credential_data"],
            ):
                resolved = row["login_id"]
                return {
                    "sub": resolved,
                    "name": resolved,
                    "preferred_username": resolved,
                }
            logger.info(f"OAuth login: password mismatch login_id={login_id!r}")
        except Exception as e:
            logger.error(f"MariaDB 인증 중 오류: {e}")
        return None

    async def authorize(
        self,
        client: OAuthClientInformationFull,
        params: AuthorizationParams,
    ) -> str:
        """즉시 code 발급 대신 로그인 페이지로 리다이렉트."""
        if client.client_id not in self.clients:
            raise AuthorizeError(
                error="unauthorized_client",
                error_description=f"Client '{client.client_id}' not registered.",
            )
        state = params.state or secrets.token_urlsafe(24)
        self._pending[state] = _PendingAuth(client=client, params=params)
        base = str(self.base_url).rstrip("/")
        return f"{base}/oauth/login?state={quote(state)}"

    async def exchange_authorization_code(
        self,
        client: OAuthClientInformationFull,
        authorization_code: AuthorizationCode,
    ) -> OAuthToken:
        if authorization_code.code not in self.auth_codes:
            raise TokenError(
                "invalid_grant", "Authorization code not found or already used."
            )

        del self.auth_codes[authorization_code.code]
        owner = self._code_owners.pop(authorization_code.code, None)
        if not owner:
            raise TokenError(
                "invalid_grant",
                "User login required. Complete CMP login at /oauth/login before connecting.",
            )

        access_token_value = f"satc_at_{secrets.token_hex(32)}"
        refresh_token_value = f"satc_rt_{secrets.token_hex(32)}"
        access_token_expires_at = int(time.time() + DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS)

        claims = _claims_for_login(owner)

        self.access_tokens[access_token_value] = AccessToken(
            token=access_token_value,
            client_id=client.client_id,
            scopes=authorization_code.scopes,
            expires_at=access_token_expires_at,
            claims=claims,
        )
        self.refresh_tokens[refresh_token_value] = RefreshToken(
            token=refresh_token_value,
            client_id=client.client_id,
            scopes=authorization_code.scopes,
            expires_at=None,
        )
        self._access_to_refresh_map[access_token_value] = refresh_token_value
        self._refresh_to_access_map[refresh_token_value] = access_token_value
        self._refresh_login_id[refresh_token_value] = owner

        logger.info(f"OAuth token issued for user sub={owner!r} client={client.client_id[:8]}...")
        return OAuthToken(
            access_token=access_token_value,
            token_type="Bearer",
            expires_in=DEFAULT_ACCESS_TOKEN_EXPIRY_SECONDS,
            refresh_token=refresh_token_value,
            scope=" ".join(authorization_code.scopes),
        )

    async def exchange_refresh_token(
        self,
        client: OAuthClientInformationFull,
        refresh_token: RefreshToken,
        scopes: list[str],
    ) -> OAuthToken:
        login_id = self._refresh_login_id.get(refresh_token.token)
        if not login_id:
            old_access = self._refresh_to_access_map.get(refresh_token.token)
            if old_access:
                old_at = self.access_tokens.get(old_access)
                if old_at:
                    login_id = _human_login_id_from_claims(getattr(old_at, "claims", None))
        if not login_id:
            raise TokenError(
                "invalid_grant",
                "Refresh token has no linked user. Reconnect MCP and sign in at /oauth/login.",
            )

        oauth_token = await super().exchange_refresh_token(client, refresh_token, scopes)
        at = self.access_tokens.get(oauth_token.access_token)
        if at:
            self.access_tokens[oauth_token.access_token] = AccessToken(
                token=at.token,
                client_id=at.client_id,
                scopes=at.scopes,
                expires_at=at.expires_at,
                claims=_claims_for_login(login_id),
            )
        if oauth_token.refresh_token:
            self._refresh_login_id[oauth_token.refresh_token] = login_id
        return oauth_token

    async def verify_token(self, token: str) -> AccessToken | None:
        at = await super().verify_token(token)
        if at is None:
            return None
        login_id = _human_login_id_from_claims(getattr(at, "claims", None))
        if not login_id:
            logger.warning("Rejecting access token without CMP login_id in claims")
            return None
        if not (getattr(at, "claims", None) or {}).get("sub"):
            self.access_tokens[at.token] = AccessToken(
                token=at.token,
                client_id=at.client_id,
                scopes=at.scopes,
                expires_at=at.expires_at,
                claims=_claims_for_login(login_id),
            )
        return self.access_tokens.get(at.token, at)

    def get_routes(self) -> list[Route]:
        routes = super().get_routes()
        patched: list[Route] = []
        for route in routes:
            if getattr(route, "path", None) == "/authorize":
                patched.append(
                    Route(
                        "/authorize",
                        endpoint=self._handle_authorize_entry,
                        methods=["GET", "POST"],
                    )
                )
            else:
                patched.append(route)
        patched.append(
            Route("/oauth/login", endpoint=self._handle_login, methods=["GET", "POST"])
        )
        patched.append(
            Route("/oauth/help", endpoint=self._handle_oauth_help, methods=["GET"])
        )
        return patched

    async def _handle_oauth_help(self, request: Request) -> Response:
        """로그인 화면이 안 보일 때 안내."""
        base = str(self.base_url).rstrip("/")
        html = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"/><title>SATC MCP OAuth 안내</title>
<style>body {{ font-family: system-ui,sans-serif; max-width: 560px; margin: 40px auto; line-height: 1.6; }}
code {{ background: #f4f4f4; padding: 2px 6px; }}</style></head>
<body>
<h2>SATC MCP — CMP 로그인</h2>
<ol>
  <li>터미널에서 <strong>구버전이 아닌</strong> 로컬 서버 실행:<br/>
      <code>cd {Path(__file__).resolve().parent.parent} && ./scripts/start-http.sh</code></li>
  <li>Cursor <strong>Settings → Tools &amp; MCP → satc → Connect</strong></li>
  <li>브라우저가 열리면 이 서버의 로그인 화면으로 이동합니다.</li>
</ol>
<p>직접 열기: <a href="{base}/oauth/login">{base}/oauth/login</a>
   (Connect 직후에만 state가 유효합니다)</p>
<p><code>uvx satc-mcp-server</code> 로 띄운 서버에는 로그인 페이지가 없습니다 (404).</p>
</body></html>"""
        return HTMLResponse(html)

    async def _handle_authorize_entry(self, request: Request) -> Response:
        """등록되지 않은 client_id 이면 안내 HTML, 아니면 표준 OAuth authorize."""
        params = (
            request.query_params
            if request.method == "GET"
            else await request.form()
        )
        client_id = params.get("client_id")
        if client_id and client_id not in self.clients:
            await self.get_client(str(client_id))
        if client_id and client_id not in self.clients:
            logger.warning(f"OAuth authorize: unknown client_id={client_id}")
            return HTMLResponse(
                _CLIENT_NOT_FOUND_HTML.format(client_id=client_id),
                status_code=400,
            )
        logger.info(
            "OAuth /authorize → /oauth/login (client_id=%s)",
            client_id or "?",
        )
        return await AuthorizationHandler(self).handle(request)

    async def _handle_login(self, request: Request) -> Response:
        state = request.query_params.get("state") if request.method == "GET" else None
        if request.method == "POST":
            form = await request.form()
            state = form.get("state")
            username = (form.get("username") or "").strip()
            password = form.get("password") or ""
            state_key = str(state) if state else ""
            pending = self._pending.get(state_key) if state_key else None
            if not pending:
                return HTMLResponse(
                    _render_login_html(
                        error_block='<p class="err">세션이 만료되었습니다. Cursor에서 MCP 연결을 다시 시도하세요.</p>',
                    ),
                    status_code=400,
                )

            user_claims = await self.validate_user(username, password)
            if not user_claims:
                return HTMLResponse(
                    _render_login_html(
                        state=quote(state_key),
                        username=username,
                        error_block='<p class="err">로그인 실패. Login ID와 CMP 비밀번호(평문)를 확인하세요.</p>',
                    ),
                    status_code=401,
                )

            self._pending.pop(state_key, None)
            login_id = user_claims["sub"]
            client = pending.client
            params = pending.params

            auth_code_value = f"satc_ac_{secrets.token_hex(16)}"
            expires_at = time.time() + DEFAULT_AUTH_CODE_EXPIRY_SECONDS
            scopes_list = list(params.scopes or [])

            self.auth_codes[auth_code_value] = AuthorizationCode(
                code=auth_code_value,
                client_id=client.client_id,
                redirect_uri=params.redirect_uri,
                redirect_uri_provided_explicitly=params.redirect_uri_provided_explicitly,
                scopes=scopes_list,
                expires_at=expires_at,
                code_challenge=params.code_challenge,
            )
            self._code_owners[auth_code_value] = login_id

            redirect_url = construct_redirect_uri(
                str(params.redirect_uri),
                code=auth_code_value,
                state=params.state,
            )
            logger.info(f"OAuth login OK: user={login_id} → redirect client")
            return oauth_login_success_response(redirect_url)

        if not state or state not in self._pending:
            return HTMLResponse(
                _render_login_html(
                    error_block='<p class="err">유효하지 않은 OAuth 요청입니다. Cursor MCP 연결부터 다시 시도하세요.</p>',
                ),
                status_code=400,
            )
        return HTMLResponse(_render_login_html(state=quote(state)))


def create_mariadb_auth_provider(
    base_url: str,
    client_registration_options: ClientRegistrationOptions | None = None,
) -> MariaDBAuthProvider:
    return MariaDBAuthProvider(
        base_url=base_url,
        client_registration_options=client_registration_options or ClientRegistrationOptions(enabled=True),
    )

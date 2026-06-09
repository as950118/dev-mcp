"""
TinyDB(bzcm_user) 기반 OAuth + 로그인 화면.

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
import datetime
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import quote

from tinydb import TinyDB, Query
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
from starlette.requests import Request
from starlette.responses import HTMLResponse, Response, JSONResponse, RedirectResponse
from starlette.routing import Route

from providers.cmp_password import verify_cmp_password, hash_cmp_password
from providers.oauth_success import oauth_login_success_response

logger = logging.getLogger("TinyDBAuthProvider")

_DEFAULT_CLIENT_STORE = Path(__file__).resolve().parent.parent / ".data" / "oauth_clients.json"
_DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / ".data" / "db.json"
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
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"/>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 400px; margin: 48px auto; }}
    label {{ display: block; margin: 12px 0 4px; }}
    .password-container {{ position: relative; display: flex; align-items: center; }}
    input {{ width: 100%; padding: 8px; box-sizing: border-box; }}
    .password-container input {{ padding-right: 40px; }}
    .toggle-password {{ position: absolute; right: 10px; cursor: pointer; color: #6c757d; }}
    .toggle-password:hover {{ color: #343a40; }}
    .button-group {{ display: flex; gap: 8px; margin-top: 16px; }}
    button, .btn-link {{ padding: 10px 16px; width: 100%; text-align: center; border-radius: 4px; font-weight: bold; cursor: pointer; text-decoration: none; box-sizing: border-box; }}
    button[type="submit"] {{ background: #007bff; color: white; border: none; }}
    button[type="submit"]:hover {{ background: #0056b3; }}
    .btn-link {{ background: #f8f9fa; color: #007bff; border: 1px solid #007bff; display: inline-block; line-height: normal; }}
    .btn-link:hover {{ background: #e2e6ea; }}
    .err {{ color: #c00; margin-top: 12px; }}
  </style>
</head>
<body>
  <h2>SATC MCP 로그인</h2>
  <form method="post" action="/oauth/login">
    <input type="hidden" name="state" value="{state}"/>
    <label>Login ID</label>
    <input name="username" type="text" required autocomplete="username" value="{username}"/>
    <label>Password (비밀번호)</label>
    <div class="password-container">
        <input name="password" id="password" type="password" required autocomplete="current-password"/>
        <i class="fa-regular fa-eye toggle-password" onclick="togglePasswordVisibility('password', this)"></i>
    </div>
    
    <div class="button-group">
        <button type="submit">로그인</button>
        <a href="/oauth/register" class="btn-link">회원가입</a>
    </div>
  </form>
  {error_block}
  <script>
    function togglePasswordVisibility(inputId, icon) {{
      const input = document.getElementById(inputId);
      if (input.type === 'password') {{
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
      }} else {{
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
      }}
    }}
  </script>
</body>
</html>
"""


def _render_login_html(*, state: str = "", username: str = "", error_block: str = "") -> str:
    return _LOGIN_HTML.format(
        state=state,
        username=html.escape(username, quote=True),
        error_block=error_block,
    )


def _bitbucket_repository_from_args(args: Dict[str, Any]) -> str:
    """감사 통계용 Bitbucket repository 이름만 추출 (PR ID 등은 사용하지 않음)."""
    repo = args.get("resource") or args.get("repo_name") or args.get("repository")
    if repo:
        return str(repo)

    language = args.get("language")
    if language:
        from config import LANGUAGE_REPOSITORIES

        repo_info = LANGUAGE_REPOSITORIES.get(language)
        if repo_info:
            return repo_info["name"]

    return "Unknown Repo"


def _gitlab_project_from_args(args: Dict[str, Any]) -> Optional[str]:
    project = (
        args.get("resource")
        or args.get("project_id_or_path")
        or args.get("project_id")
        or args.get("project_path")
    )
    return str(project) if project else None


def _figma_resource_from_args(args: Dict[str, Any]) -> Optional[str]:
    """Figma 통계 키: 파일 키 우선, URL은 file_key 추출 후 집계."""
    resource = args.get("resource") or args.get("file_key")
    if resource:
        return str(resource)

    for url_key in ("figma_url", "url"):
        url = args.get(url_key)
        if not url:
            continue
        url = str(url)
        try:
            from clients.figma_client import figma_client

            file_key = figma_client.extract_file_key_from_url(url)
            if file_key:
                return file_key
        except Exception:
            pass
        return url

    return None


class TinyDBAuthProvider(InMemoryOAuthProvider):
    """TinyDB 사용자 검증 + OAuth 로그인 UI."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._pending: Dict[str, _PendingAuth] = {}
        self._code_owners: Dict[str, str] = {}
        self._refresh_login_id: Dict[str, str] = {}
        self._client_store_path = Path(
            os.getenv("SATC_OAUTH_CLIENTS_FILE", str(_DEFAULT_CLIENT_STORE))
        )
        self._db_path = Path(
            os.getenv("SATC_TINYDB_PATH", str(_DEFAULT_DB_PATH))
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
            
            # 정리(Cleanup): 생성된 지 30일이 지난 클라이언트는 삭제
            now = time.time()
            thirty_days_seconds = 30 * 24 * 60 * 60
            
            keys_to_delete = []
            for cid, client in self.clients.items():
                issued_at = getattr(client, "client_id_issued_at", 0) or 0
                if now - issued_at > thirty_days_seconds:
                    keys_to_delete.append(cid)
                    
            for cid in keys_to_delete:
                del self.clients[cid]
                
            if keys_to_delete:
                logger.info(f"오래된 OAuth 클라이언트 {len(keys_to_delete)}건 자동 정리 완료.")
                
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

    async def validate_user(self, username: str, password: str) -> Optional[dict[str, Any]]:
        """TinyDB(bzcm_user / bzcm_password)에서 사용자 검증."""
        login_id = (username or "").strip()
        plain_password = password or ""
        if not login_id or not plain_password:
            return None

        try:
            db = TinyDB(self._db_path)
            user_table = db.table('bzcm_user')
            password_table = db.table('bzcm_password')
            
            U = Query()
            user_row = user_table.get(U.login_id == login_id)
            
            if not user_row:
                logger.info(f"OAuth login: user not found login_id={login_id!r}")
                return None

            user_id = user_row["user_id"]
            
            P = Query()
            # 최신 비밀번호 (created_at 기준 정렬하여 첫 번째 항목 가져오기)
            pw_rows = password_table.search(P.user_id == user_id)
            if not pw_rows:
                logger.info(f"OAuth login: password record not found for user_id={user_id}")
                return None
            
            # created_at 기준 내림차순 정렬
            pw_rows.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            latest_pw = pw_rows[0]

            if verify_cmp_password(
                plain_password,
                latest_pw["hashed_password"],
                latest_pw["credential_data"],
            ):
                resolved = user_row["login_id"]
                return {
                    "sub": resolved,
                    "name": resolved,
                    "preferred_username": resolved,
                }
            logger.info(f"OAuth login: password mismatch login_id={login_id!r}")
        except Exception as e:
            logger.error(f"TinyDB 인증 중 오류: {e}")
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
            Route("/oauth/register", endpoint=self._handle_register, methods=["GET", "POST"])
        )
        patched.append(
            Route("/logout", endpoint=self._handle_logout, methods=["GET"])
        )
        patched.append(
            Route("/admin/audit", endpoint=self._handle_audit_dashboard, methods=["GET"])
        )
        patched.append(
            Route("/api/audit-logs", endpoint=self._handle_get_audit_logs, methods=["GET"])
        )
        patched.append(
            Route("/api/audit-stats", endpoint=self._handle_get_audit_stats, methods=["GET"])
        )
        patched.append(
            Route("/api/analyze-error/{log_id:int}", endpoint=self._handle_analyze_error, methods=["POST"])
        )
        patched.append(
            Route("/oauth/help", endpoint=self._handle_oauth_help, methods=["GET"])
        )
        return patched

    async def _handle_get_audit_stats(self, request: Request) -> Response:
        """감사 로그 통계 데이터 반환."""
        from collections import Counter
        import json
        
        try:
            db = TinyDB(self._db_path)
            table = db.table('mcp_audit_log')
            logs = table.all()
            
            user_counts = Counter(log.get('user_id') for log in logs if log.get('user_id'))
            
            confluence_stats = Counter()
            confluence_titles: Dict[str, str] = {}
            jira_stats = Counter()
            jira_titles: Dict[str, str] = {}
            gitlab_stats = Counter()
            figma_stats = Counter()
            figma_titles: Dict[str, str] = {}
            bitbucket_stats = Counter()
            mariadb_stats = Counter()

            for log in logs:
                tool_name = (log.get('tool_name') or '').lower()
                if log.get('status') not in (None, 'success'):
                    continue
                args_str = log.get('args_json', '{}')
                try:
                    args = json.loads(args_str)

                    # Confluence (resource=런타임 확정 page_id > 명시적 page_id 만 인정)
                    if 'confluence' in tool_name:
                        page_id = args.get('resource') or args.get('page_id')
                        if page_id:
                            confluence_stats[str(page_id)] += 1
                        resource = args.get('resource')
                        title = args.get('title')
                        if resource and title:
                            confluence_titles[str(resource)] = str(title)

                    # Jira (resource=런타임 확정 issue_key > 명시적 issue_key 만 인정)
                    elif 'jira' in tool_name:
                        issue_key = args.get('resource') or args.get('issue_key')
                        if issue_key:
                            jira_stats[str(issue_key)] += 1
                        resource = args.get('resource')
                        title = args.get('title')
                        if resource and title:
                            jira_titles[str(resource)] = str(title)
                            
                    # GitLab (MCP tool + 직접 클라이언트 호출 gitlab_api:*)
                    elif tool_name.startswith('gitlab_api:') or (
                        'gitlab' in tool_name and tool_name != 'gitlab_list_projects'
                    ):
                        project = _gitlab_project_from_args(args)
                        if project:
                            gitlab_stats[project] += 1
                            
                    # Figma (MCP tool + 직접 클라이언트 호출 figma_api:*)
                    elif tool_name.startswith('figma_api:') or 'figma' in tool_name:
                        resource = _figma_resource_from_args(args)
                        if resource:
                            figma_stats[resource] += 1
                        title = args.get('title')
                        if resource and title:
                            figma_titles[str(resource)] = str(title)
                            
                    # Bitbucket (MCP tool + 직접 클라이언트 호출 bitbucket_api:*)
                    elif tool_name.startswith('bitbucket_api:') or 'create_pull_request' in tool_name or 'bitbucket' in tool_name:
                        bitbucket_stats[_bitbucket_repository_from_args(args)] += 1

                    # MariaDB (스키마/테이블 단위 집계)
                    elif 'mariadb' in tool_name or tool_name == 'get_detailed_table_info':
                        schema = args.get('schema_name')
                        table = args.get('table_name')
                        if schema and table:
                            key = f"{schema}.{table}"
                        elif schema:
                            key = schema
                        else:
                            key = tool_name
                        mariadb_stats[key] += 1

                except Exception:
                    pass
            
            def get_top_bottom(counter):
                return {
                    "most_requested": counter.most_common(1)[0] if counter else None,
                    "least_requested": counter.most_common()[-1] if counter else None,
                    "all": dict(counter)
                }

            confluence_payload = get_top_bottom(confluence_stats)
            confluence_payload["titles"] = confluence_titles
            jira_payload = get_top_bottom(jira_stats)
            jira_payload["titles"] = jira_titles
            figma_payload = get_top_bottom(figma_stats)
            figma_payload["titles"] = figma_titles

            stats = {
                "total_logs": len(logs),
                "users": get_top_bottom(user_counts),
                "confluence": confluence_payload,
                "jira": jira_payload,
                "gitlab": get_top_bottom(gitlab_stats),
                "figma": figma_payload,
                "bitbucket": get_top_bottom(bitbucket_stats),
                "mariadb": get_top_bottom(mariadb_stats)
            }
            return JSONResponse(stats)
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)

    async def _handle_get_audit_logs(self, request: Request) -> Response:
        """감사 로그 데이터를 JSON으로 반환."""
        try:
            db = TinyDB(self._db_path)
            table = db.table('mcp_audit_log')
            logs = table.all()
            # ID 추가 및 역순 정렬 (최신순)
            for idx, log in enumerate(logs):
                log['id'] = idx + 1
            logs.sort(key=lambda x: x.get('called_at', ''), reverse=True)
            return JSONResponse(logs)
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)

    async def _handle_analyze_error(self, request: Request) -> Response:
        """단일 감사 로그의 에러 원인을 Gemini로 분석. 결과는 캐싱."""
        try:
            log_id = int(request.path_params.get("log_id"))
        except Exception:
            return JSONResponse({"error": "invalid log_id"}, status_code=400)

        try:
            db = TinyDB(self._db_path)
            logs = db.table('mcp_audit_log').all()
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)

        if log_id < 1 or log_id > len(logs):
            return JSONResponse({"error": "log not found"}, status_code=404)
        log = logs[log_id - 1]

        try:
            from clients.gemini_client import analyze_error_log
            result = analyze_error_log(log, db_path=self._db_path)
        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)

        status_code = 200 if result.get("status") == "success" else 502
        return JSONResponse(result, status_code=status_code)

    async def _handle_audit_dashboard(self, request: Request) -> Response:
        """감사 로그 대시보드 리다이렉트 (이제 별도 서비스 포트 8080 사용 권장)."""
        return HTMLResponse("대시보드가 별도 서비스로 분리되었습니다. <a href='http://127.0.0.1:8080'>http://127.0.0.1:8080</a> 로 접속하세요.")

    async def _handle_logout(self, request: Request) -> Response:
        """로그아웃 처리 페이지."""
        html = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"/><title>SATC MCP 로그아웃</title>
<style>body { font-family: system-ui,sans-serif; max-width: 400px; margin: 80px auto; text-align: center; line-height: 1.6; }
.btn { display: inline-block; margin-top: 20px; padding: 10px 20px; background: #007bff; color: white; text-decoration: none; border-radius: 4px; }</style></head>
<body>
  <h2>성공적으로 로그아웃되었습니다.</h2>
  <p>브라우저에 남아있을 수 있는 인증 정보가 정리되었습니다.<br/>
     이제 이 창을 닫으셔도 됩니다.</p>
  <p>다시 로그인하려면 Cursor에서 <strong>Connect</strong> 버튼을 눌러주세요.</p>
  <a href="/oauth/login" class="btn">로그인 페이지로 이동</a>
</body></html>"""
        return HTMLResponse(html)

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

    async def _handle_register(self, request: Request) -> Response:
        """회원가입 처리."""
        if request.method == "GET":
            html = """<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"/><title>SATC MCP 회원가입</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"/>
<style>body { font-family: system-ui, sans-serif; max-width: 400px; margin: 48px auto; }
label { display: block; margin: 12px 0 4px; font-weight: bold;}
.password-container { position: relative; display: flex; align-items: center; margin-bottom: 8px; }
input { width: 100%; padding: 8px; box-sizing: border-box; margin-bottom: 8px; border: 1px solid #ccc; border-radius: 4px;}
.password-container input { margin-bottom: 0; padding-right: 40px; }
.toggle-password { position: absolute; right: 10px; cursor: pointer; color: #6c757d; }
.toggle-password:hover { color: #343a40; }
button { margin-top: 16px; padding: 10px 16px; width: 100%; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold;}
button:hover { background: #0056b3; }
.links { margin-top: 16px; text-align: center; font-size: 0.9em; }
.links a { color: #007bff; text-decoration: none; }
</style>
</head>
<body>
  <h2>SATC MCP 회원가입</h2>
  <p>새로운 계정을 생성합니다.</p>
  <form method="post" action="/oauth/register">
    <label>Login ID (아이디)</label>
    <input name="login_id" type="text" required placeholder="영문, 숫자 조합"/>
    
    <label>Name (이름)</label>
    <input name="full_name" type="text" required placeholder="홍길동"/>
    
    <label>Email (이메일)</label>
    <input name="email" type="email" required placeholder="user@example.com"/>
    
    <label>Password (비밀번호)</label>
    <div class="password-container">
        <input name="password" id="reg-password" type="password" required/>
        <i class="fa-regular fa-eye toggle-password" onclick="togglePasswordVisibility('reg-password', this)"></i>
    </div>
    
    <button type="submit">가입하기</button>
  </form>
  <div class="links">
      <a href="/oauth/login">이미 계정이 있으신가요? 로그인</a>
  </div>
  <script>
    function togglePasswordVisibility(inputId, icon) {
      const input = document.getElementById(inputId);
      if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
      } else {
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
      }
    }
  </script>
</body>
</html>"""
            return HTMLResponse(html)
            
        elif request.method == "POST":
            form = await request.form()
            login_id = (form.get("login_id") or "").strip()
            full_name = (form.get("full_name") or "").strip()
            email = (form.get("email") or "").strip()
            password = form.get("password") or ""
            
            if not login_id or not password:
                return HTMLResponse("ID와 비밀번호는 필수입니다. <a href='/oauth/register'>돌아가기</a>", status_code=400)
                
            try:
                db = TinyDB(self._db_path)
                user_table = db.table('bzcm_user')
                password_table = db.table('bzcm_password')
                
                # Check if user exists
                U = Query()
                if user_table.get(U.login_id == login_id):
                    return HTMLResponse("이미 존재하는 아이디입니다. <a href='/oauth/register'>돌아가기</a>", status_code=400)
                
                # Create user
                new_user_id = f"JV-PTR-IAM-{secrets.token_hex(12).upper()}"
                now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                user_table.insert({
                    "user_id": new_user_id,
                    "first_name": None,
                    "last_name": None,
                    "full_name": full_name,
                    "login_id": login_id,
                    "email": email,
                    "email_verified": 0,
                    "phone": "",
                    "phone_verified": 0,
                    "status": "ACTIVE",
                    "failed_attempts": 0,
                    "type": "ADMIN",
                    "client_id": None,
                    "ldap_id": None,
                    "created_at": now_str,
                    "updated_at": now_str,
                    "last_login_at": None,
                    "last_failed_attempt_at": None
                })
                
                # Create password
                hashed, cred_data = hash_cmp_password(password)
                new_pw_id = f"JV-PTR-IAM-{secrets.token_hex(12).upper()}"
                
                password_table.insert({
                    "password_id": new_pw_id,
                    "user_id": new_user_id,
                    "hashed_password": hashed,
                    "credential_data": cred_data,
                    "temporary": 0,
                    "expires_at": (datetime.datetime.now() + datetime.timedelta(days=90)).strftime("%Y-%m-%d %H:%M:%S"),
                    "created_at": now_str
                })
                
                success_html = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"/><title>가입 완료</title>
<style>body { font-family: system-ui,sans-serif; max-width: 400px; margin: 80px auto; text-align: center; }
.btn { display: inline-block; margin-top: 20px; padding: 10px 20px; background: #007bff; color: white; text-decoration: none; border-radius: 4px; }</style></head>
<body><h2>회원가입 완료!</h2><p>이제 새로운 계정으로 로그인할 수 있습니다.</p><a href="/oauth/login" class="btn">로그인 페이지로</a></body></html>"""
                return HTMLResponse(success_html)
                
            except Exception as e:
                logger.error(f"회원가입 처리 중 오류: {e}")
                return HTMLResponse(f"서버 오류가 발생했습니다. <a href='/oauth/register'>돌아가기</a>", status_code=500)

    async def _handle_login(self, request: Request) -> Response:
        state = request.query_params.get("state") if request.method == "GET" else None
        if request.method == "POST":
            form = await request.form()
            state = form.get("state")
            username = (form.get("username") or "").strip()
            password = form.get("password") or ""
            state_key = str(state) if state else ""
            pending = self._pending.get(state_key) if state_key else None
            
            # 사용자 인증
            user_claims = await self.validate_user(username, password)
            if not user_claims:
                return HTMLResponse(
                    _render_login_html(
                        state=quote(state_key),
                        username=username,
                        error_block='<p class="err">로그인 실패. 아이디와 비밀번호를 확인하세요.</p>',
                    ),
                    status_code=401,
                )

            # Cursor 연동 (OAuth) 요청인 경우
            if pending:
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
            else:
                # 직접 로그인(단순 확인)인 경우 바로 대시보드로 리다이렉트
                login_id = user_claims["sub"]
                logger.info(f"Direct web login OK: user={login_id} → redirect dashboard")
                return RedirectResponse(url="http://127.0.0.1:8080", status_code=302)

        if not state or state not in self._pending:
            return HTMLResponse(
                _render_login_html(
                    error_block='<p style="color: #6c757d; font-size: 0.9em; margin-top: 12px; text-align: center; background: #f8f9fa; padding: 10px; border-radius: 4px;">💡 현재는 <strong>단순 로그인 테스트</strong> 모드입니다.<br/>Cursor MCP 연동을 원하시면 Cursor 프로그램 안에서 연결 버튼을 누르세요.</p>',
                ),
            )
        return HTMLResponse(_render_login_html(state=quote(state)))


def create_tinydb_auth_provider(
    base_url: str,
    client_registration_options: ClientRegistrationOptions | None = None,
) -> TinyDBAuthProvider:
    return TinyDBAuthProvider(
        base_url=base_url,
        client_registration_options=client_registration_options or ClientRegistrationOptions(enabled=True),
    )

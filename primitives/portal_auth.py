"""
HTTP MCP 서버를 OAuth 보호 리소스(RFC 9728, MCP authorization 2025-06-18)로 만든다.

MCP_AUTH_ISSUER_URL 과 MCP_PUBLIC_URL 을 둘 다 설정했을 때만 켜진다. 켜지면 토큰 없는 HTTP 요청은
401 + WWW-Authenticate(resource_metadata)로 거절되고, 클라이언트는 메타데이터에 적힌 포털(인가 서버)에서
브라우저 로그인으로 토큰을 받아 온다. 포털 JWT 는 HS256 이라 이 서버는 서명 키를 갖지 않고,
토큰 검증은 포털 /api/v1/auth/me 에 물어본다. 도구는 지금처럼 같은 Authorization 헤더로 포털을 부른다.
"""
import base64
import json
import logging
from typing import Any, Dict, Mapping, Optional

import httpx
from fastmcp.server.auth import AccessToken, RemoteAuthProvider, TokenVerifier
from pydantic import AnyHttpUrl

from clients.docs_portal_client import DEFAULT_URL

logger = logging.getLogger(__name__)


def _unverified_claims(token: str) -> Dict[str, Any]:
    """서명은 포털이 확인하므로 여기서는 aud, exp, client_id 를 읽기만 한다. JWT 가 아니면 빈 dict."""
    try:
        payload = token.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        return claims if isinstance(claims, dict) else {}
    except (IndexError, ValueError):
        return {}


def _same_url(a: str, b: str) -> bool:
    return a.rstrip("/") == b.rstrip("/")


class PortalTokenVerifier(TokenVerifier):
    def __init__(self, portal_url: str, resource_url: str, transport: Optional[httpx.AsyncBaseTransport] = None):
        super().__init__(resource_server_url=resource_url)
        self.portal_url = portal_url.rstrip("/")
        self.resource_url = resource_url
        self._transport = transport

    async def verify_token(self, token: str) -> Optional[AccessToken]:
        claims = _unverified_claims(token)
        audience = claims.get("aud")
        audiences = [audience] if isinstance(audience, str) else audience or []
        # aud 가 없는 토큰(포털 로그인 토큰)은 헤더 방식 호환을 위해 받는다. 있으면 이 서버용이어야 한다
        if audiences and not any(_same_url(a, self.resource_url) for a in audiences):
            return None
        try:
            async with httpx.AsyncClient(transport=self._transport, timeout=10) as http:
                response = await http.get(f"{self.portal_url}/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
            body = response.json()
        except (httpx.HTTPError, ValueError) as e:
            logger.warning("포털 토큰 검증 요청 실패: %s", type(e).__name__)
            return None
        if response.status_code != 200 or body.get("status") != 200 or not isinstance(body.get("data"), dict):
            return None
        user = body["data"]
        return AccessToken(
            token=token,
            client_id=claims.get("client_id") or "docs-portal",
            scopes=[],
            expires_at=claims.get("exp"),
            resource=audiences[0] if audiences else None,
            subject=user.get("username"),
            claims={"username": user.get("username"), "roles": user.get("roles") or []},
        )


def build_auth(env: Mapping[str, str]) -> Optional[RemoteAuthProvider]:
    issuer = env.get("MCP_AUTH_ISSUER_URL", "").strip()
    public_url = env.get("MCP_PUBLIC_URL", "").strip()
    if not issuer and not public_url:
        return None
    if not issuer or not public_url:
        raise ValueError("OAuth 를 켜려면 MCP_AUTH_ISSUER_URL(포털 백엔드 공개 주소)과 MCP_PUBLIC_URL(이 MCP 서버 공개 주소)을 둘 다 설정하세요.")
    portal_url = env.get("DOCS_PORTAL_URL") or DEFAULT_URL
    return RemoteAuthProvider(
        token_verifier=PortalTokenVerifier(portal_url, public_url),
        authorization_servers=[AnyHttpUrl(issuer)],
        resource_server_url=public_url,
        resource_name="SATC MCP",
    )

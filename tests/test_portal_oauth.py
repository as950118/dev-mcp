"""OAuth 보호 리소스 모드 검증 — 실제 streamable-http 서버에 인증 미들웨어를 켜고 401 챌린지, 메타데이터, 토큰 검증을 본다"""
import asyncio
import base64
import json
import threading
import time

import httpx
import pytest
import uvicorn
from fastmcp import Client, FastMCP
from fastmcp.client.transports import StreamableHttpTransport
from fastmcp.server.auth import RemoteAuthProvider
from pydantic import AnyHttpUrl

from clients.docs_portal_client import DocsPortalClient
from primitives.portal_auth import PortalTokenVerifier, build_auth
from primitives.tool_errors import ToolErrorMiddleware
from tests.test_portal_auth import FakePortal, IDENTITIES, free_port
from tools import spec_workflow_tools

ISSUER = "http://localhost:8080"


def jwt(claims):
    part = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
    return f"{part({'alg': 'HS256'})}.{part(claims)}.sig"


class FakeMe:
    """포털 /api/v1/auth/me — 아는 토큰이면 HTTP 200 + body status 200, 아니면 포털처럼 HTTP 200 + body status 401"""

    def __init__(self, identities):
        self.identities = identities
        self.calls = 0

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.calls += 1
        assert request.url.path == "/api/v1/auth/me"
        user = self.identities.get(request.headers.get("authorization", "").removeprefix("Bearer "))
        if user is None:
            return httpx.Response(200, json={"status": 401, "data": None, "errorMessage": "유효하지 않은 세션입니다."})
        return httpx.Response(200, json={"status": 200, "data": {"username": user, "roles": ["PLANNER", "USER"]}})


@pytest.fixture
def secured(monkeypatch):
    port = free_port()
    public_url = f"http://127.0.0.1:{port}"
    oauth_planner = jwt({"sub": "planner", "aud": public_url, "client_id": "c1", "exp": int(time.time()) + 7 * 86400})
    foreign = jwt({"sub": "planner", "aud": "http://elsewhere:1", "exp": int(time.time()) + 3600})
    me = FakeMe({"planner-token": "planner", oauth_planner: "planner", foreign: "planner"})
    portal = FakePortal()
    monkeypatch.setitem(IDENTITIES, oauth_planner, "planner")
    monkeypatch.setattr(
        spec_workflow_tools, "DocsPortalClient",
        lambda token=None: DocsPortalClient("http://p", session=portal, token=token),
    )
    auth = RemoteAuthProvider(
        token_verifier=PortalTokenVerifier("http://portal", public_url, transport=httpx.MockTransport(me)),
        authorization_servers=[AnyHttpUrl(ISSUER)],
        resource_server_url=public_url,
    )
    mcp = FastMCP("t", auth=auth)
    mcp.add_middleware(ToolErrorMiddleware())
    spec_workflow_tools.setup_spec_workflow_tools(mcp)

    uv = uvicorn.Server(uvicorn.Config(mcp.http_app(), host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=uv.run, daemon=True)
    thread.start()
    while not uv.started:
        time.sleep(0.01)
    yield {"url": public_url, "portal": portal, "me": me, "oauth_planner": oauth_planner, "foreign": foreign}
    uv.should_exit = True
    thread.join(5)


INITIALIZE = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}}


def post_mcp(url, headers=None):
    return httpx.post(f"{url}/mcp", json=INITIALIZE,
                      headers={"Accept": "application/json, text/event-stream", **(headers or {})})


def test_missing_token_gets_401_challenge_pointing_at_resource_metadata(secured):
    response = post_mcp(secured["url"])
    assert response.status_code == 401
    challenge = response.headers["www-authenticate"]
    assert challenge.startswith("Bearer ")
    assert f'resource_metadata="{secured["url"]}/.well-known/oauth-protected-resource"' in challenge
    assert secured["portal"].calls == []


def test_protected_resource_metadata_names_the_portal(secured):
    metadata = httpx.get(f"{secured['url']}/.well-known/oauth-protected-resource").json()
    assert metadata["resource"].rstrip("/") == secured["url"]
    assert [s.rstrip("/") for s in metadata["authorization_servers"]] == [ISSUER]
    assert metadata["bearer_methods_supported"] == ["header"]


@pytest.mark.parametrize("token", ["garbage", "Bearer"])
def test_token_the_portal_rejects_is_401(secured, token):
    assert post_mcp(secured["url"], {"Authorization": f"Bearer {token}"}).status_code == 401


def test_token_for_another_resource_is_401_without_asking_the_portal(secured):
    assert post_mcp(secured["url"], {"Authorization": f"Bearer {secured['foreign']}"}).status_code == 401
    assert secured["me"].calls == 0


@pytest.mark.parametrize("oauth", [True, False], ids=["oauth-token", "portal-login-token"])
def test_verified_token_reaches_the_tool_as_the_portal_credential(secured, oauth):
    token = secured["oauth_planner"] if oauth else "planner-token"

    async def go():
        async with Client(StreamableHttpTransport(f"{secured['url']}/mcp", headers={"Authorization": f"Bearer {token}"})) as c:
            return await c.call_tool("get_spec", {"spec_id": "S1"})

    result = asyncio.run(go())
    assert result.data["data"] == {"actor": "planner"}
    assert secured["portal"].calls[-1][1] == {"Authorization": f"Bearer {token}"}
    assert secured["portal"].logins() == []


def test_auth_is_off_unless_both_urls_are_set():
    assert build_auth({}) is None
    assert build_auth({"DOCS_PORTAL_URL": "http://p"}) is None
    for partial in ({"MCP_AUTH_ISSUER_URL": ISSUER}, {"MCP_PUBLIC_URL": "http://localhost:5555"}):
        with pytest.raises(ValueError):
            build_auth(partial)
    provider = build_auth({"MCP_AUTH_ISSUER_URL": ISSUER, "MCP_PUBLIC_URL": "http://localhost:5555", "DOCS_PORTAL_URL": "http://p:8080/"})
    assert isinstance(provider, RemoteAuthProvider)
    assert provider.token_verifier.portal_url == "http://p:8080"
    assert str(provider.get_resource_metadata_url()) == "http://localhost:5555/.well-known/oauth-protected-resource"


def test_without_auth_there_is_no_metadata_and_no_challenge():
    mcp = FastMCP("t", auth=build_auth({}))
    port = free_port()
    uv = uvicorn.Server(uvicorn.Config(mcp.http_app(), host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=uv.run, daemon=True)
    thread.start()
    while not uv.started:
        time.sleep(0.01)
    try:
        url = f"http://127.0.0.1:{port}"
        assert httpx.get(f"{url}/.well-known/oauth-protected-resource").status_code == 404
        assert post_mcp(url).status_code == 200
    finally:
        uv.should_exit = True
        thread.join(5)

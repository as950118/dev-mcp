"""요청자별 포털 토큰 전달 검증 — 실제 streamable-http 서버에 헤더를 실어 MCP 도구를 부른다"""
import asyncio
import json
import socket
import threading
import time

import pytest
import uvicorn
from fastmcp import Client, FastMCP
from fastmcp.client.transports import StreamableHttpTransport

from clients.docs_portal_client import DocsPortalClient, PortalError
from primitives.tool_errors import ToolErrorMiddleware
from tools import spec_workflow_tools

ENV_TOKEN = "env-token"
IDENTITIES = {"planner-token": "planner", "backend-token": "backend", ENV_TOKEN: "env-user"}


class FakeResponse:
    def __init__(self, status, data=None, error=None):
        self.status_code = status
        self._body = {"status": status, "data": data, "errorMessage": error}

    def json(self):
        return self._body


class FakePortal:
    """토큰으로 사용자를 식별해 응답에 actor로 돌려주는 가짜 포털"""

    def __init__(self):
        self.calls = []

    def request(self, method, url, headers=None, **kwargs):
        self.calls.append((url, headers))
        if url.endswith("/api/v1/auth/login"):
            return FakeResponse(200, {"token": ENV_TOKEN})
        actor = IDENTITIES.get((headers or {}).get("Authorization", "").removeprefix("Bearer "))
        if actor is None:
            return FakeResponse(401, error="유효하지 않은 토큰입니다.")
        return FakeResponse(200, {"actor": actor})

    def logins(self):
        return [c for c in self.calls if c[0].endswith("/auth/login")]


def test_request_token_is_sent_without_login():
    portal = FakePortal()
    client = DocsPortalClient("http://p", "planner", "pw", portal, token="backend-token")
    assert client.get("S1") == {"actor": "backend"}
    assert portal.calls == [("http://p/api/v1/specs/S1", {"Authorization": "Bearer backend-token"})]


def test_rejected_request_token_raises_401_without_env_login():
    portal = FakePortal()
    client = DocsPortalClient("http://p", "planner", "pw", portal, token="garbage")
    with pytest.raises(PortalError) as e:
        client.get("S1")
    assert e.value.status == 401 and "세션이 만료" in str(e.value)
    assert portal.logins() == []


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def server(monkeypatch):
    portal = FakePortal()
    monkeypatch.setenv("DOCS_PORTAL_USER", "env-user")
    monkeypatch.setenv("DOCS_PORTAL_PASSWORD", "pw")
    monkeypatch.setattr(
        spec_workflow_tools, "DocsPortalClient",
        lambda token=None: DocsPortalClient("http://p", session=portal, token=token),
    )
    mcp = FastMCP("t")
    mcp.add_middleware(ToolErrorMiddleware())
    spec_workflow_tools.setup_spec_workflow_tools(mcp)

    port = free_port()
    uv = uvicorn.Server(uvicorn.Config(mcp.http_app(), host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=uv.run, daemon=True)
    thread.start()
    while not uv.started:
        time.sleep(0.01)
    yield f"http://127.0.0.1:{port}/mcp", portal, mcp
    uv.should_exit = True
    thread.join(5)


async def get_spec(url, headers=None, spec_id="S1"):
    async with Client(StreamableHttpTransport(url, headers=headers)) as c:
        return await c.call_tool("get_spec", {"spec_id": spec_id}, raise_on_error=False)


def test_header_token_is_used_and_env_account_is_not(server):
    url, portal, _ = server
    result = asyncio.run(get_spec(url, {"Authorization": "Bearer planner-token"}))
    assert not result.is_error
    assert result.data["data"] == {"actor": "planner"}
    assert portal.logins() == []
    assert portal.calls[-1][1] == {"Authorization": "Bearer planner-token"}


def test_no_header_falls_back_to_env_account(server):
    url, portal, _ = server
    result = asyncio.run(get_spec(url))
    assert result.data["data"] == {"actor": "env-user"}
    assert len(portal.logins()) == 1


def test_no_header_over_stdio_style_in_memory_client_uses_env(server):
    _, _, mcp = server

    async def go():
        async with Client(mcp) as c:
            return await c.call_tool("get_spec", {"spec_id": "S1"}, raise_on_error=False)

    assert asyncio.run(go()).data["data"] == {"actor": "env-user"}


@pytest.mark.parametrize("header", ["Bearer garbage", "Basic dXNlcjpwdw==", "Bearer"])
def test_bad_header_is_401_and_never_acts_as_env_user(server, header):
    url, portal, _ = server
    result = asyncio.run(get_spec(url, {"Authorization": header}))
    assert result.is_error
    payload = json.loads(result.content[0].text)
    assert payload["http_status"] == 401
    assert portal.logins() == []
    assert all(h != {"Authorization": f"Bearer {ENV_TOKEN}"} for _, h in portal.calls)


def test_concurrent_requests_keep_their_own_identity(server):
    url, _, _ = server

    async def go():
        async def session(token, n):
            async with Client(StreamableHttpTransport(url, headers={"Authorization": f"Bearer {token}"})) as c:
                results = await asyncio.gather(*[c.call_tool("get_spec", {"spec_id": f"S{i}"}) for i in range(n)])
                return [r.data["data"]["actor"] for r in results]

        return await asyncio.gather(session("planner-token", 20), session("backend-token", 20))

    planner, backend = asyncio.run(go())
    assert planner == ["planner"] * 20
    assert backend == ["backend"] * 20

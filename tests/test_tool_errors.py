"""Tool 실패 payload가 MCP 오류(isError)로 노출되는지 검증 (in-memory MCP 클라이언트)"""
import asyncio
import json

import pytest
from fastmcp import Client, FastMCP

from clients.docs_portal_client import PortalError
from primitives.tool_errors import ToolErrorMiddleware, is_error_payload


@pytest.mark.parametrize("payload", [
    {"status": "error", "message": "x"},
    {"status": "figma_api_error"},
    {"status": "workflow_failed"},
    {"success": False, "error": "x"},
])
def test_error_payloads_detected(payload):
    assert is_error_payload(payload)


@pytest.mark.parametrize("payload", [
    {"status": "success", "data": {}},
    {"status": "no_specifications"},
    {"success": True},
    {"status": "completed", "error_count": 0},
    ["error"],
    "error",
    None,
])
def test_non_error_payloads_ignored(payload):
    assert not is_error_payload(payload)


def call(mcp, name, args=None):
    async def go():
        async with Client(mcp) as c:
            return await c.call_tool(name, args or {}, raise_on_error=False)
    return asyncio.run(go())


class StubPortal:
    def get_template(self):
        return {"markdown": "# 양식"}

    def approve(self, spec_id, comment):
        raise PortalError("현재 문서 상태에서는 수행할 수 없습니다: 이미 잠긴 문서", 409)


@pytest.fixture
def mcp(monkeypatch):
    from clients.mariadb_client import mariadb_client
    from tools import spec_workflow_tools
    from tools.mariadb_tools import setup_mariadb_tools

    monkeypatch.setattr(spec_workflow_tools, "DocsPortalClient", StubPortal)
    monkeypatch.setattr(mariadb_client, "test_connection", lambda: False)
    server = FastMCP("t")
    server.add_middleware(ToolErrorMiddleware())
    spec_workflow_tools.setup_spec_workflow_tools(server)
    setup_mariadb_tools(server)
    return server


def test_spec_tool_error_is_mcp_error_with_message(mcp):
    result = call(mcp, "approve_prd", {"spec_id": "S1"})
    assert result.is_error
    payload = json.loads(result.content[0].text)
    assert payload["status"] == "error"
    assert payload["http_status"] == 409
    assert "이미 잠긴 문서" in payload["message"]


def test_spec_tool_success_is_not_error(mcp):
    result = call(mcp, "get_prd_template")
    assert not result.is_error
    assert result.data == {"status": "success", "data": {"markdown": "# 양식"}}


def test_non_spec_tool_error_is_mcp_error_with_message(mcp):
    result = call(mcp, "get_mariadb_schemas")
    assert result.is_error
    assert "MariaDB 연결에 실패했습니다" in result.content[0].text


def test_non_spec_tool_success_is_not_error(mcp, monkeypatch):
    from clients.mariadb_client import mariadb_client

    monkeypatch.setattr(mariadb_client, "test_connection", lambda: True)
    monkeypatch.setattr(mariadb_client, "get_schemas", lambda: {"status": "success", "schemas": ["a"]})
    result = call(mcp, "get_mariadb_schemas")
    assert not result.is_error
    assert result.data["schemas"] == ["a"]

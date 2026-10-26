"""스펙 워크플로우 클라이언트·CLI·MCP 도구 테스트 (HTTP는 가짜 세션으로 대체)"""
import pytest

from clients.docs_portal_client import DocsPortalClient, PortalError
from cli import specs as cli


class FakeResponse:
    def __init__(self, status, data=None, error=None):
        self.status_code = status
        self._body = {"status": status, "data": data, "errorMessage": error}

    def json(self):
        return self._body


class FakeSession:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def request(self, method, url, headers=None, **kwargs):
        self.calls.append((method, url, headers, kwargs))
        return self.responses.pop(0)


LOGIN = FakeResponse(200, {"token": "t1"})


def make(*responses):
    session = FakeSession(*responses)
    return DocsPortalClient("http://p:8080/", "planner", "pw", session), session


def test_login_once_then_token_reused():
    client, s = make(LOGIN, FakeResponse(200, {"markdown": "# T"}), FakeResponse(200, []))
    client.get_template()
    client.list()
    urls = [c[1] for c in s.calls]
    assert urls == [
        "http://p:8080/api/v1/auth/login",
        "http://p:8080/api/v1/specs/templates/prd",
        "http://p:8080/api/v1/specs",
    ]
    assert s.calls[0][3]["json"] == {"username": "planner", "password": "pw", "rememberMe": False}
    assert s.calls[1][2] == {"Authorization": "Bearer t1"}


def test_relogin_once_on_401_then_succeeds():
    client, s = make(
        LOGIN, FakeResponse(401, error="expired"),
        FakeResponse(200, {"token": "t2"}), FakeResponse(200, {"id": "S1"}),
    )
    assert client.get("S1") == {"id": "S1"}
    assert s.calls[-1][2] == {"Authorization": "Bearer t2"}


def test_second_401_is_raised_not_looped():
    client, s = make(
        LOGIN, FakeResponse(401), FakeResponse(200, {"token": "t2"}), FakeResponse(401, error="no"),
    )
    with pytest.raises(PortalError) as e:
        client.get("S1")
    assert e.value.status == 401
    assert len(s.calls) == 4


@pytest.mark.parametrize("status,needle", [
    (400, "올바르지 않"), (403, "PLANNER"), (404, "찾을 수 없"), (409, "수행할 수 없"),
])
def test_error_mapping_includes_server_message(status, needle):
    client, _ = make(LOGIN, FakeResponse(status, error="서버 사유"))
    with pytest.raises(PortalError) as e:
        client.approve("S1")
    assert needle in str(e.value) and "서버 사유" in str(e.value)
    assert e.value.status == status


def test_login_failure_reported_in_envelope_with_http_200():
    class Http200Failure(FakeResponse):
        def __init__(self):
            super().__init__(200, None, "사용자명 또는 비밀번호가 올바르지 않습니다.")
            self._body["status"] = 401

    client, _ = make(Http200Failure(), Http200Failure())
    with pytest.raises(PortalError) as e:
        client.list()
    assert e.value.status == 401 and "비밀번호가 올바르지" in str(e.value)


def test_missing_credentials_message():
    client = DocsPortalClient("http://p", None, None, FakeSession())
    client.username = client.password = None
    with pytest.raises(PortalError, match="DOCS_PORTAL_USER"):
        client.list()


def test_operations_send_expected_requests():
    client, s = make(
        LOGIN, FakeResponse(200, {}), FakeResponse(200, {}), FakeResponse(200, {}),
        FakeResponse(200, []), FakeResponse(200, []),
    )
    client.create("제목", "본문")
    client.update("S1", "새 본문")
    client.approve("S1", "ok")
    client.list(kind="PRD", status="DRAFT")
    client.list()
    reqs = [(c[0], c[1].split("8080")[1], {k: v for k, v in c[3].items() if k != "timeout"}) for c in s.calls[1:]]
    assert reqs[0] == ("POST", "/api/v1/specs", {"json": {"title": "제목", "body": "본문"}})
    assert reqs[1] == ("PUT", "/api/v1/specs/S1", {"json": {"body": "새 본문"}})
    assert reqs[2] == ("POST", "/api/v1/specs/S1/approve", {"json": {"comment": "ok"}})
    assert reqs[3][2] == {"params": {"kind": "PRD", "status": "DRAFT"}}
    assert reqs[4][2] == {"params": {}}


def test_cli_template_create_and_error(tmp_path, capsys):
    body = tmp_path / "prd.md"
    body.write_text("## 배경\n내용", encoding="utf-8")
    client, s = make(LOGIN, FakeResponse(200, {"markdown": "# 양식"}), FakeResponse(200, {"id": "S1", "status": "DRAFT"}))
    assert cli.main(["template"], client) == 0
    assert capsys.readouterr().out.strip() == "# 양식"
    assert cli.main(["create", "--title", "T", "--body-file", str(body)], client) == 0
    assert '"id": "S1"' in capsys.readouterr().out
    assert s.calls[-1][3]["json"]["body"] == "## 배경\n내용"

    client, _ = make(LOGIN, FakeResponse(409, error="승인된 문서는 수정할 수 없습니다"))
    assert cli.main(["update", "S1", "--body-file", str(body)], client) == 1
    assert "승인된 문서는 수정할 수 없습니다" in capsys.readouterr().err


def test_cli_update_reads_stdin(monkeypatch, capsys):
    import io
    monkeypatch.setattr("sys.stdin", io.StringIO("stdin 본문"))
    client, s = make(LOGIN, FakeResponse(200, {"id": "S1"}))
    assert cli.main(["update", "S1", "--title", "새 제목"], client) == 0
    assert s.calls[-1][3]["json"] == {"body": "stdin 본문", "title": "새 제목"}


def test_mcp_tools_wrap_success_and_error():
    from fastmcp import FastMCP
    import asyncio
    from tools import spec_workflow_tools as mod

    client, _ = make(LOGIN, FakeResponse(200, {"markdown": "# 양식"}), FakeResponse(403, error="역할 부족"))
    mod.DocsPortalClient = lambda: client
    mcp = FastMCP("t")
    mod.setup_spec_workflow_tools(mcp)

    async def go():
        tools = await mcp.get_tools()
        assert {"get_prd_template", "create_prd", "update_prd", "approve_prd", "list_specs", "get_spec"} <= set(tools)
        return tools

    tools = asyncio.run(go())
    ok = tools["get_prd_template"].fn()
    assert ok == {"status": "success", "data": {"markdown": "# 양식"}}
    err = tools["create_prd"].fn("T", "B")
    assert err["status"] == "error" and err["http_status"] == 403 and "역할 부족" in err["message"]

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


def _req(call):
    return call[0], call[1].split("8080")[1], {k: v for k, v in call[3].items() if k != "timeout"}


def test_tech_operations_send_expected_requests():
    client, s = make(LOGIN, *[FakeResponse(200, {}) for _ in range(8)])
    client.set_tech_areas("P1", ["BE", "FE"])
    client.get_tech_template("BE")
    client.create_tech_doc("P1", "BE", "T", "B")
    client.list_tech_docs("P1")
    client.submit("D1")
    client.request_changes("D1", "보완")
    client.add_comment("D1", "질문")
    client.list(kind="TECH_BE", prd_id="P1")
    got = [_req(c) for c in s.calls[1:]]
    assert got == [
        ("PUT", "/api/v1/specs/P1/tech-areas", {"json": {"areas": ["BE", "FE"]}}),
        ("GET", "/api/v1/specs/templates/tech/BE", {}),
        ("POST", "/api/v1/specs/P1/tech-docs", {"json": {"area": "BE", "title": "T", "body": "B"}}),
        ("GET", "/api/v1/specs/P1/tech-docs", {}),
        ("POST", "/api/v1/specs/D1/submit", {"json": {"comment": None}}),
        ("POST", "/api/v1/specs/D1/request-changes", {"json": {"comment": "보완"}}),
        ("POST", "/api/v1/specs/D1/comments", {"json": {"comment": "질문"}}),
        ("GET", "/api/v1/specs", {"params": {"kind": "TECH_BE", "prdId": "P1"}}),
    ]


@pytest.mark.parametrize("call", [
    lambda c: c.set_tech_areas("P1", ["BE"]),
    lambda c: c.create_tech_doc("P1", "BE", "T", "B"),
    lambda c: c.submit("D1"),
    lambda c: c.request_changes("D1", "x"),
    lambda c: c.approve("D1"),
])
def test_tech_409_guard_message_shows_through(call):
    client, _ = make(LOGIN, FakeResponse(409, error="선언되지 않은 영역입니다: DATA"))
    with pytest.raises(PortalError) as e:
        call(client)
    assert e.value.status == 409 and "선언되지 않은 영역입니다: DATA" in str(e.value)


def test_tech_403_mentions_area_roles():
    client, _ = make(LOGIN, FakeResponse(403, error="FRONTEND 역할이 필요합니다"))
    with pytest.raises(PortalError) as e:
        client.approve("D1")
    assert "FRONTEND 역할이 필요합니다" in str(e.value) and "BACKEND/FRONTEND/DATA" in str(e.value)


def test_cli_tech_commands(tmp_path, capsys):
    body = tmp_path / "be.md"
    body.write_text("## API", encoding="utf-8")
    client, s = make(
        LOGIN, FakeResponse(200, {"status": "PRD_APPROVED", "techAreas": ["BE", "FE"]}),
        FakeResponse(200, {"kind": "TECH_BE", "markdown": "# BE 양식"}),
        FakeResponse(200, {"id": "D1", "kind": "TECH_BE", "prdId": "P1", "status": "DRAFT"}),
        FakeResponse(200, [{"id": "D1"}]), FakeResponse(200, {"status": "IN_REVIEW"}),
        FakeResponse(200, {"status": "CHANGES_REQUESTED"}), FakeResponse(200, {"id": "D1"}),
    )
    assert cli.main(["tech-areas", "P1", "BE, fe"], client) == 0
    assert '"techAreas"' in capsys.readouterr().out
    assert s.calls[-1][3]["json"] == {"areas": ["BE", "fe"]}
    assert cli.main(["tech-template", "BE"], client) == 0
    assert capsys.readouterr().out.strip() == "# BE 양식"
    assert cli.main(["tech-create", "P1", "BE", "--title", "T", "--body-file", str(body)], client) == 0
    assert '"prdId": "P1"' in capsys.readouterr().out
    assert s.calls[-1][3]["json"] == {"area": "BE", "title": "T", "body": "## API"}
    assert cli.main(["tech-list", "P1"], client) == 0
    assert cli.main(["submit", "D1"], client) == 0
    assert cli.main(["request-changes", "D1", "--comment", "보완"], client) == 0
    assert '"CHANGES_REQUESTED"' in capsys.readouterr().out
    assert cli.main(["comment", "D1", "--comment", "질문"], client) == 0
    assert s.calls[-1][3]["json"] == {"comment": "질문"}
    capsys.readouterr()


def test_cli_tech_create_reads_stdin_and_409(monkeypatch, capsys):
    import io
    monkeypatch.setattr("sys.stdin", io.StringIO("stdin 본문"))
    client, s = make(LOGIN, FakeResponse(409, error="PRD가 승인되지 않았습니다"))
    assert cli.main(["tech-create", "P1", "FE", "--title", "T"], client) == 1
    assert s.calls[-1][3]["json"]["body"] == "stdin 본문"
    assert "PRD가 승인되지 않았습니다" in capsys.readouterr().err


def test_mcp_tech_tools_registered_and_map_errors():
    from fastmcp import FastMCP
    import asyncio
    from tools import spec_workflow_tools as mod

    client, s = make(LOGIN, FakeResponse(200, {"techAreas": ["BE"]}), FakeResponse(409, error="이미 존재하는 영역입니다"))
    mod.DocsPortalClient = lambda: client
    mcp = FastMCP("t")
    mod.setup_spec_workflow_tools(mcp)
    tools = asyncio.run(mcp.get_tools())
    assert {"update_spec", "set_tech_areas", "get_tech_template", "create_tech_doc", "list_tech_docs",
            "submit_tech_doc", "approve_tech_doc", "request_tech_doc_changes", "add_spec_comment"} <= set(tools)
    assert tools["set_tech_areas"].fn("P1", ["BE"])["status"] == "success"
    err = tools["create_tech_doc"].fn("P1", "BE", "T", "B")
    assert err["http_status"] == 409 and "이미 존재하는 영역입니다" in err["message"]


def test_implementation_operations_send_expected_requests():
    client, s = make(LOGIN, *[FakeResponse(200, {}) for _ in range(5)])
    client.start_implementation("D1")
    client.link_pr("D1", "https://github.com/o/r/pull/1")
    client.submit_implementation("D1", "끝")
    client.approve_implementation("D1", "ok")
    client.request_implementation_changes("D1", "테스트 보강")
    assert [_req(c) for c in s.calls[1:]] == [
        ("POST", "/api/v1/specs/D1/start-implementation", {"json": {"comment": None}}),
        ("POST", "/api/v1/specs/D1/pr-links", {"json": {"url": "https://github.com/o/r/pull/1"}}),
        ("POST", "/api/v1/specs/D1/submit-implementation", {"json": {"comment": "끝"}}),
        ("POST", "/api/v1/specs/D1/approve-implementation", {"json": {"comment": "ok"}}),
        ("POST", "/api/v1/specs/D1/request-implementation-changes", {"json": {"comment": "테스트 보강"}}),
    ]


@pytest.mark.parametrize("call,status,msg", [
    (lambda c: c.submit_implementation("D1"), 409, "연결된 PR 이 없습니다. 먼저 PR 링크를 추가하세요."),
    (lambda c: c.link_pr("D1", "ftp://x"), 400, "PR URL 은 http 또는 https 여야 합니다"),
    (lambda c: c.start_implementation("D1"), 409, "부모 PRD 가 SPEC_APPROVED 상태가 아닙니다"),
    (lambda c: c.approve_implementation("D1"), 403, "REVIEWER 역할이 필요합니다"),
    (lambda c: c.request_implementation_changes("D1", ""), 400, "코멘트는 필수입니다"),
])
def test_implementation_errors_show_server_message(call, status, msg):
    client, _ = make(LOGIN, FakeResponse(status, error=msg))
    with pytest.raises(PortalError) as e:
        call(client)
    assert e.value.status == status and msg in str(e.value)


def test_403_message_mentions_reviewer():
    client, _ = make(LOGIN, FakeResponse(403))
    with pytest.raises(PortalError, match="REVIEWER"):
        client.approve_implementation("D1")


def test_cli_implementation_commands_and_get_shows_pr_links(capsys):
    links = [{"url": "https://github.com/o/r/pull/1", "linkedBy": "backend", "linkedAt": "2026-10-27T00:00:00"}]
    client, s = make(
        LOGIN, FakeResponse(200, {"status": "IN_IMPLEMENTATION"}), FakeResponse(200, {"prLinks": links}),
        FakeResponse(200, {"status": "IMPL_IN_REVIEW"}), FakeResponse(200, {"status": "IMPLEMENTED"}),
        FakeResponse(200, {"status": "IN_IMPLEMENTATION"}), FakeResponse(200, {"prLinks": links}),
    )
    assert cli.main(["start-impl", "D1", "--comment", "시작"], client) == 0
    assert s.calls[-1][3]["json"] == {"comment": "시작"}
    assert cli.main(["link-pr", "D1", "https://github.com/o/r/pull/1"], client) == 0
    assert s.calls[-1][3]["json"] == {"url": "https://github.com/o/r/pull/1"}
    assert cli.main(["submit-impl", "D1"], client) == 0
    assert cli.main(["approve-impl", "D1"], client) == 0
    assert cli.main(["request-impl-changes", "D1", "--comment", "보강"], client) == 0
    capsys.readouterr()
    assert cli.main(["get", "D1"], client) == 0
    out = capsys.readouterr().out
    assert "prLinks" in out and "https://github.com/o/r/pull/1" in out and "backend" in out


def test_cli_submit_impl_without_pr_prints_409(capsys):
    client, _ = make(LOGIN, FakeResponse(409, error="연결된 PR 이 없습니다. 먼저 PR 링크를 추가하세요."))
    assert cli.main(["submit-impl", "D1"], client) == 1
    assert "연결된 PR 이 없습니다. 먼저 PR 링크를 추가하세요." in capsys.readouterr().err


def test_mcp_implementation_tools_registered_and_map_errors():
    from fastmcp import FastMCP
    import asyncio
    from tools import spec_workflow_tools as mod

    client, _ = make(LOGIN, FakeResponse(200, {"status": "IN_IMPLEMENTATION"}), FakeResponse(403, error="REVIEWER 역할이 필요합니다"))
    mod.DocsPortalClient = lambda: client
    mcp = FastMCP("t")
    mod.setup_spec_workflow_tools(mcp)
    tools = asyncio.run(mcp.get_tools())
    assert {"start_implementation", "link_pr", "submit_implementation", "approve_implementation",
            "request_implementation_changes"} <= set(tools)
    assert tools["start_implementation"].fn("D1")["data"]["status"] == "IN_IMPLEMENTATION"
    err = tools["approve_implementation"].fn("D1")
    assert err["http_status"] == 403 and "REVIEWER" in err["message"]


def test_404_does_not_double_prefix_when_server_message_already_says_it():
    client, _ = make(LOGIN, FakeResponse(404, error="스펙 문서를 찾을 수 없습니다: nope"))
    with pytest.raises(PortalError) as e:
        client.get("nope")
    assert str(e.value) == "스펙 문서를 찾을 수 없습니다: nope"


def test_cli_usage_uses_installed_command_name(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"], None)
    assert "usage: satc-specs" in capsys.readouterr().out


def _spec_tools():
    from fastmcp import FastMCP
    import asyncio
    from tools import spec_workflow_tools as mod

    mod.DocsPortalClient = lambda: None
    mcp = FastMCP("t")
    mod.setup_spec_workflow_tools(mcp)
    return asyncio.run(mcp.get_tools())


def test_spec_tool_schemas_describe_every_argument_and_constrain_area():
    tools = _spec_tools()
    for name, tool in tools.items():
        for arg, prop in tool.parameters["properties"].items():
            assert prop.get("description"), f"{name}.{arg}"
    assert tools["create_tech_doc"].parameters["properties"]["area"]["enum"] == ["BE", "FE", "DATA"]
    assert tools["get_tech_template"].parameters["properties"]["area"]["enum"] == ["BE", "FE", "DATA"]
    assert tools["set_tech_areas"].parameters["properties"]["areas"]["items"]["enum"] == ["BE", "FE", "DATA"]


def test_server_instructions_cover_spec_workflow_without_dead_tool():
    from primitives.prompts import MCP_INSTRUCTIONS

    assert "project_meta" not in MCP_INSTRUCTIONS
    assert "set_tech_areas" in MCP_INSTRUCTIONS and "SPEC_APPROVED" in MCP_INSTRUCTIONS


def test_unlink_pr_sends_delete_with_url_query():
    client, s = make(LOGIN, FakeResponse(200, {"prLinks": []}))
    assert client.unlink_pr("D1", "https://github.com/o/r/pull/1") == {"prLinks": []}
    assert _req(s.calls[-1]) == ("DELETE", "/api/v1/specs/D1/pr-links", {"params": {"url": "https://github.com/o/r/pull/1"}})


def test_cli_unlink_pr_and_409_after_submit(capsys):
    client, s = make(LOGIN, FakeResponse(200, {"status": "IN_IMPLEMENTATION", "prLinks": []}),
                     FakeResponse(409, error="현재 상태(IMPL_IN_REVIEW)에서는 UNLINK_PR 할 수 없습니다."))
    assert cli.main(["unlink-pr", "D1", "https://github.com/o/r/pull/1"], client) == 0
    assert '"prLinks": []' in capsys.readouterr().out
    assert s.calls[-1][0] == "DELETE" and s.calls[-1][3]["params"] == {"url": "https://github.com/o/r/pull/1"}
    assert cli.main(["unlink-pr", "D1", "https://github.com/o/r/pull/1"], client) == 1
    assert "IMPL_IN_REVIEW" in capsys.readouterr().err


def test_mcp_unlink_pr_tool_maps_success_and_403():
    from fastmcp import FastMCP
    import asyncio
    from tools import spec_workflow_tools as mod

    client, _ = make(LOGIN, FakeResponse(200, {"prLinks": []}), FakeResponse(403, error="이 작업을 수행할 역할이 없습니다: UNLINK_PR"))
    mod.DocsPortalClient = lambda: client
    mcp = FastMCP("t")
    mod.setup_spec_workflow_tools(mcp)
    tools = asyncio.run(mcp.get_tools())
    assert tools["unlink_pr"].fn("D1", "https://github.com/o/r/pull/1") == {"status": "success", "data": {"prLinks": []}}
    err = tools["unlink_pr"].fn("D1", "https://github.com/o/r/pull/1")
    assert err["status"] == "error" and err["http_status"] == 403 and "UNLINK_PR" in err["message"]


def test_version_operations_send_expected_requests():
    client, s = make(LOGIN, *[FakeResponse(200, {}) for _ in range(6)])
    client.create_prd_version("P1")
    client.acknowledge_prd_change("D1", "영향 없음")
    client.reopen("D1", "설계 오류")
    client.acknowledge_sibling_change("D2")
    client.list(kind="PRD", all_versions=True)
    client.list(kind="PRD")
    assert [_req(c) for c in s.calls[1:]] == [
        ("POST", "/api/v1/specs/P1/new-version", {"json": {}}),
        ("POST", "/api/v1/specs/D1/acknowledge-prd-change", {"json": {"comment": "영향 없음"}}),
        ("POST", "/api/v1/specs/D1/reopen", {"json": {"comment": "설계 오류"}}),
        ("POST", "/api/v1/specs/D2/acknowledge-sibling-change", {"json": {"comment": None}}),
        ("GET", "/api/v1/specs", {"params": {"kind": "PRD", "allVersions": "true"}}),
        ("GET", "/api/v1/specs", {"params": {"kind": "PRD"}}),
    ]


def test_cli_version_commands(capsys):
    client, s = make(
        LOGIN, FakeResponse(200, {"id": "P2", "revision": 2, "supersedesId": "P1", "status": "DRAFT"}),
        FakeResponse(200, [{"id": "P2"}, {"id": "P1", "status": "SUPERSEDED"}]),
        FakeResponse(200, {"id": "D1", "prdChanged": False}),
        FakeResponse(200, {"id": "D1", "status": "DRAFT"}), FakeResponse(200, {"id": "D2", "siblingChanged": False}),
        FakeResponse(409, error="현재 상태(SUPERSEDED)에서는 NEW_VERSION 할 수 없습니다."),
    )
    assert cli.main(["new-version", "P1"], client) == 0
    assert '"supersedesId": "P1"' in capsys.readouterr().out
    assert cli.main(["list", "--kind", "PRD", "--all-versions"], client) == 0
    assert s.calls[-1][3]["params"] == {"kind": "PRD", "allVersions": "true"}
    assert cli.main(["ack-prd-change", "D1", "--comment", "확인"], client) == 0
    assert s.calls[-1][3]["json"] == {"comment": "확인"}
    assert cli.main(["reopen", "D1", "--comment", "설계 오류"], client) == 0
    assert s.calls[-1][1].endswith("/api/v1/specs/D1/reopen") and s.calls[-1][3]["json"] == {"comment": "설계 오류"}
    assert cli.main(["ack-sibling", "D2"], client) == 0
    assert s.calls[-1][1].endswith("/api/v1/specs/D2/acknowledge-sibling-change") and s.calls[-1][3]["json"] == {"comment": None}
    capsys.readouterr()
    assert cli.main(["new-version", "P1"], client) == 1
    assert "SUPERSEDED" in capsys.readouterr().err


def test_mcp_version_tools_registered_and_map_errors():
    from fastmcp import FastMCP
    import asyncio
    from tools import spec_workflow_tools as mod

    client, s = make(
        LOGIN, FakeResponse(200, {"id": "P2", "revision": 2}), FakeResponse(409, error="IN_REVIEW에서는 ACKNOWLEDGE_PRD_CHANGE 할 수 없습니다."),
        FakeResponse(200, []),
    )
    mod.DocsPortalClient = lambda: client
    mcp = FastMCP("t")
    mod.setup_spec_workflow_tools(mcp)
    tools = asyncio.run(mcp.get_tools())
    assert tools["create_prd_version"].fn("P1") == {"status": "success", "data": {"id": "P2", "revision": 2}}
    assert {"reopen_tech_doc", "acknowledge_sibling_change"} <= set(tools)
    err = tools["acknowledge_prd_change"].fn("D1")
    assert err["status"] == "error" and err["http_status"] == 409 and "ACKNOWLEDGE_PRD_CHANGE" in err["message"]
    assert tools["list_specs"].fn("PRD", None, None, True)["status"] == "success"
    assert s.calls[-1][3]["params"] == {"kind": "PRD", "allVersions": "true"}
    assert tools["list_specs"].parameters["properties"]["all_versions"]["default"] is False


def test_server_instructions_cover_prd_versions():
    from primitives.prompts import MCP_INSTRUCTIONS

    assert "create_prd_version" in MCP_INSTRUCTIONS and "acknowledge_prd_change" in MCP_INSTRUCTIONS
    assert "reopen_tech_doc" in MCP_INSTRUCTIONS and "acknowledge_sibling_change" in MCP_INSTRUCTIONS


def test_export_openspec_request_and_cli_writes_files_under_default_dir(tmp_path, monkeypatch, capsys):
    export = {
        "changeName": "prd-16b41143-r1",
        "files": [
            {"path": "proposal.md", "content": "# 제안\n"},
            {"path": "specs/inventory-work-label/spec.md", "content": "## ADDED Requirements\n"},
        ],
        "lint": [],
    }
    client, s = make(LOGIN, FakeResponse(200, export), FakeResponse(200, export))
    monkeypatch.chdir(tmp_path)
    assert cli.main(["export-openspec", "P1"], client) == 0
    assert (s.calls[-1][0], s.calls[-1][1]) == ("GET", "http://p:8080/api/v1/specs/P1/export/openspec")
    base = tmp_path / "openspec" / "changes" / "prd-16b41143-r1"
    assert (base / "proposal.md").read_text(encoding="utf-8") == "# 제안\n"
    assert (base / "specs" / "inventory-work-label" / "spec.md").read_text(encoding="utf-8") == "## ADDED Requirements\n"
    assert "change: prd-16b41143-r1" in capsys.readouterr().out

    out = tmp_path / "elsewhere"
    assert cli.main(["export-openspec", "P1", "--out", str(out)], client) == 0
    assert (out / "proposal.md").exists()


def test_cli_export_openspec_refuses_paths_outside_the_folder(tmp_path, capsys):
    export = {"changeName": "prd-x-r1", "files": [{"path": "../evil.md", "content": "x"}], "lint": []}
    client, _ = make(LOGIN, FakeResponse(200, export))
    assert cli.main(["export-openspec", "P1", "--out", str(tmp_path / "out")], client) == 1
    assert "폴더 밖" in capsys.readouterr().err
    assert not (tmp_path / "evil.md").exists()


def test_cli_export_openspec_shows_lint_on_422_and_writes_nothing(tmp_path, monkeypatch, capsys):
    client, _ = make(LOGIN, FakeResponse(422, error="PRD 를 OpenSpec 으로 내보낼 수 없습니다: 4절에 `### AC-n: 이름` 형식의 승인 기준이 없다"))
    monkeypatch.chdir(tmp_path)
    assert cli.main(["export-openspec", "P1"], client) == 1
    assert "4절에 `### AC-n: 이름` 형식의 승인 기준이 없다" in capsys.readouterr().err
    assert not (tmp_path / "openspec").exists()


def test_mcp_export_tool_uses_request_token_and_maps_errors(monkeypatch):
    from fastmcp import FastMCP
    import asyncio
    from tools import spec_workflow_tools as mod

    export = {"changeName": "prd-a-r1", "files": [{"path": "proposal.md", "content": "x"}], "lint": []}
    session = FakeSession(FakeResponse(200, export), FakeResponse(409, error="현재 상태(DRAFT)의 PRD 는 내보낼 수 없습니다."))
    monkeypatch.setattr(mod, "request_token", lambda: "user-token")
    monkeypatch.setattr(mod, "DocsPortalClient", lambda token=None: DocsPortalClient("http://p:8080", session=session, token=token))
    mcp = FastMCP("t")
    mod.setup_spec_workflow_tools(mcp)
    tools = asyncio.run(mcp.get_tools())
    assert tools["export_prd_openspec"].fn("P1") == {"status": "success", "data": export}
    assert session.calls[0][2] == {"Authorization": "Bearer user-token"}
    assert [c[1] for c in session.calls] == ["http://p:8080/api/v1/specs/P1/export/openspec"]
    err = tools["export_prd_openspec"].fn("P2")
    assert err["status"] == "error" and err["http_status"] == 409 and "DRAFT" in err["message"]


def test_server_instructions_cover_openspec_export():
    from primitives.prompts import MCP_INSTRUCTIONS

    assert "export_prd_openspec" in MCP_INSTRUCTIONS and "openspec archive" in MCP_INSTRUCTIONS

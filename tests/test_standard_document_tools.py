"""표준문서 업로드 도구 테스트 (포털 HTTP는 가짜 세션으로 대체)"""
import hashlib

import pytest

from clients.docs_portal_client import DocsPortalClient
from tools.standard_document_tools import (
    StandardDocumentError, build_markdown, build_source_key, history_impl,
    upload_standard_document_impl as upload,
)

ENV = {}
URL = "https://okestro.atlassian.net/wiki/spaces/PCD/pages/1956020601"
SAMPLE = "# MNRP-BE-1 개발 가이드\n\n## 패키지 구조\n- controller / service / repository\n"


class FakeResponse:
    def __init__(self, status=200, data=None, error=None):
        self.status_code = status
        self._body = {"status": status, "data": data, "errorMessage": error}

    def json(self):
        return self._body


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def request(self, method, url, headers=None, **kwargs):
        self.calls.append((method, url, headers, kwargs))
        return self.response


def client_for(session):
    return DocsPortalClient("http://portal:8080/", token="user-tok", session=session)


def ok(result="created", by="alice"):
    return FakeResponse(200, {"documentId": "D1", "result": result, "status": "INDEXING",
                              "createdByUserId": 7, "createdBy": "alice", "updatedByUserId": 8, "updatedBy": by, "updatedAt": "2026-11-03T00:00:00Z"})


def run(session, title="T", content=SAMPLE, url=URL, **kw):
    return upload(client_for(session), title, content, url, env=kw.pop("env", ENV), **kw)


def test_sends_user_token_request_with_markdown_and_returns_uploader():
    s = FakeSession(ok())
    out = run(s, "MNRP-BE-1 : 개발 가이드 정의", SAMPLE, URL + "/", category="BE 개발가이드", tags=["java", "spring"])
    method, url, headers, kw = s.calls[0]
    assert (method, url) == ("PUT", "http://portal:8080/api/v1/docs/standard")
    assert headers == {"Authorization": "Bearer user-tok"}  # 공용 동기화 토큰이 아니라 사용자 토큰
    name, body, ctype = kw["files"]["file"]
    assert name == "[표준문서] MNRP-BE-1 : 개발 가이드 정의.md" and ctype == "text/markdown"
    text = body.decode("utf-8")
    assert text.startswith("---\n") and 'category: "BE 개발가이드"' in text and '"spring"' in text and SAMPLE.strip() in text
    form = kw["data"]
    assert form["sourceKey"] == "standard:" + URL
    assert form["contentHash"] == hashlib.sha256(body).hexdigest()
    assert len(form["sourceCommit"]) <= 40 and "parentId" not in form
    assert out["created_by"] == "alice" and out["updated_by"] == "alice"
    assert out["created_by_user_id"] == 7 and out["updated_by_user_id"] == 8 and out["result"] == "created"
    assert out["source_key"] == "standard:" + URL


def test_same_input_is_byte_identical_so_portal_reports_unchanged():
    a, b = FakeSession(ok()), FakeSession(ok("unchanged"))
    run(a)
    r = run(b, url=URL + "#section")
    assert a.calls[0][3]["data"] == b.calls[0][3]["data"]
    assert r["result"] == "unchanged"


def test_changed_content_changes_hash_but_not_source_key():
    a, b = FakeSession(ok()), FakeSession(ok("updated", "bob"))
    run(a)
    r = run(b, content=SAMPLE + "\n- 추가")
    fa, fb = a.calls[0][3]["data"], b.calls[0][3]["data"]
    assert fa["sourceKey"] == fb["sourceKey"] and fa["contentHash"] != fb["contentHash"]
    assert r["updated_by"] == "bob"


def test_parent_id_from_env_and_title_sanitized():
    s = FakeSession(ok())
    run(s, "A/B\\C", env={"DOCS_STANDARD_PARENT_ID": "F1"})
    assert s.calls[0][3]["data"]["parentId"] == "F1"
    assert s.calls[0][3]["files"]["file"][0] == "[표준문서] A-B-C.md"


@pytest.mark.parametrize("kwargs,status", [
    ({"title": " "}, 400),
    ({"content": "  "}, 400),
    ({"url": "ftp://x/y"}, 400),
    ({"url": "not a url"}, 400),
    ({"content": "x" * (2 * 1024 * 1024 + 1)}, 413),
])
def test_validation_errors_never_call_portal(kwargs, status):
    s = FakeSession(ok())
    with pytest.raises(StandardDocumentError) as e:
        run(s, **kwargs)
    assert e.value.http_status == status and not s.calls


@pytest.mark.parametrize("status,hint", [(401, "세션"), (403, "권한")])
def test_portal_auth_failures_are_reported_with_status(status, hint):
    with pytest.raises(StandardDocumentError) as e:
        run(FakeSession(FakeResponse(status, error="표준문서를 등록할 권한(역할)이 없습니다." if status == 403 else "세션이 필요합니다.")))
    assert e.value.http_status == status and hint in str(e.value)
    assert "PLANNER, 해당 영역" not in str(e.value)


def test_history_queries_by_source_key():
    s = FakeSession(FakeResponse(200, {"createdByUserId": 7, "createdBy": "alice", "updatedByUserId": 8, "updatedBy": "bob",
                                       "events": [{"action": "CREATED", "userId": 7, "actor": "alice"}, {"action": "UPDATED", "userId": 8, "actor": "bob"}]}))
    h = history_impl(client_for(s), URL + "/")
    method, url, headers, kw = s.calls[0]
    assert (method, url) == ("GET", "http://portal:8080/api/v1/docs/standard/history")
    assert kw["params"] == {"sourceKey": "standard:" + URL}
    assert [e["actor"] for e in h["events"]] == ["alice", "bob"]
    assert [e["userId"] for e in h["events"]] == [7, 8]


def test_history_404_is_error():
    with pytest.raises(StandardDocumentError) as e:
        history_impl(client_for(FakeSession(FakeResponse(404, error="등록된 표준문서가 없습니다."))), URL)
    assert e.value.http_status == 404


def test_markdown_front_matter_escapes_quotes():
    assert 'title: "a \\"b\\""' in build_markdown('a "b"', "x", URL, None, [])
    assert build_source_key(URL.upper().replace("HTTPS", "https", 1)).startswith("standard:https://okestro.atlassian.net")

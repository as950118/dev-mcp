"""SEARCH_BACKEND 설정과 query_functional_specification 의 백엔드별 동작 (indexing HTTP 는 가짜로 대체)"""
import asyncio
import importlib
import json
import sys
from urllib.parse import unquote

import pytest
import requests
from fastmcp import Client, FastMCP

import config
from clients import search_backend as sb
from clients.search_backend import IndexingSearchBackend

HITS = [
    {
        "document_id": "doc-1",
        "title": "코딩 스타일 가이드",
        "score": 3.2,
        "metadata": {"filename": "coding-style.md", "category": "standard"},
        "highlight": {"title": [], "content": ["<em>코딩</em> 스타일"]},
    },
    {
        "document_id": "doc-2",
        "title": "배포 절차",
        "score": 1.1,
        "metadata": {},
        "highlight": {},
    },
]


class FakeResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} error")

    def json(self):
        return self._payload


class FakeIndexing:
    """indexing 서비스 대역. 호출 내역을 calls 에 남긴다."""

    def __init__(self, hits=HITS, search_status=200, missing=()):
        self.hits = hits
        self.search_status = search_status
        self.missing = set(missing)
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append((url, params))
        if url.endswith("/api/v1/search-documents"):
            if self.search_status != 200:
                return FakeResponse(self.search_status, {"detail": "boom"})
            results = self.hits[: params["size"]]
            return FakeResponse(200, {
                "query": params["q"],
                "total_results": len(self.hits),
                "returned_results": len(results),
                "max_score": 3.2,
                "results": results,
            })
        doc_id = unquote(url.split("/api/v1/documents/", 1)[1])
        if doc_id in self.missing:
            return FakeResponse(404, {"detail": "not found"})
        hit = next(h for h in self.hits if h["document_id"] == doc_id)
        return FakeResponse(200, {"document_id": doc_id, "title": hit["title"], "content": "본문", "metadata": hit["metadata"]})


class FakeEsClient:
    """기존 ElasticSearchClient 와 같은 두 메서드를 내는 대역"""

    def __init__(self, hits=HITS):
        self.hits = hits

    def search_documents(self, query, size=10, from_=0):
        results = self.hits[:size]
        return {"total_results": len(self.hits), "returned_results": len(results), "max_score": 3.2, "results": results}

    def get_document(self, document_id):
        return {"document_id": document_id, "content": "본문"}


@pytest.fixture
def reload_config(monkeypatch):
    def _reload(**env):
        for key, value in env.items():
            monkeypatch.setenv(key, value)
        return importlib.reload(config)

    yield _reload
    monkeypatch.undo()
    importlib.reload(config)


@pytest.fixture
def clean_search_env(monkeypatch):
    monkeypatch.delenv("SEARCH_BACKEND", raising=False)
    monkeypatch.delenv("INDEXING_API_URL", raising=False)


def test_backend_defaults_to_es(reload_config, clean_search_env):
    assert reload_config().SEARCH_CONFIG["backend"] == "es"


@pytest.mark.parametrize("raw,expected", [
    ("", "es"),
    ("   ", "es"),
    ("es", "es"),
    (" ES ", "es"),
    ("postgres", "postgres"),
    (" Postgres ", "postgres"),
])
def test_backend_value_is_normalized(reload_config, clean_search_env, raw, expected):
    assert reload_config(SEARCH_BACKEND=raw).SEARCH_CONFIG["backend"] == expected


@pytest.mark.parametrize("raw", ["elastic", "pg", "postgresql", "true"])
def test_invalid_backend_refuses_to_start_and_lists_allowed_values(reload_config, clean_search_env, raw):
    with pytest.raises(ValueError) as exc:
        reload_config(SEARCH_BACKEND=raw)
    assert "es" in str(exc.value) and "postgres" in str(exc.value)
    assert raw in str(exc.value)


def test_indexing_url_default_blank_and_trailing_slash(reload_config, clean_search_env):
    assert reload_config().SEARCH_CONFIG["indexing_api_url"] == "http://localhost:8000"
    assert reload_config(INDEXING_API_URL="").SEARCH_CONFIG["indexing_api_url"] == "http://localhost:8000"
    assert reload_config(INDEXING_API_URL="http://indexing:8000/").SEARCH_CONFIG["indexing_api_url"] == "http://indexing:8000"


def test_es_backend_is_the_existing_client(monkeypatch):
    monkeypatch.setitem(sb.SEARCH_CONFIG, "backend", "es")
    from clients.elasticsearch_client import elasticsearch_client

    assert sb.create_search_backend() is elasticsearch_client


def test_postgres_backend_does_not_load_the_es_client(monkeypatch):
    monkeypatch.setitem(sb.SEARCH_CONFIG, "backend", "postgres")
    monkeypatch.setitem(sb.SEARCH_CONFIG, "indexing_api_url", "http://indexing:8000")
    monkeypatch.delitem(sys.modules, "clients.elasticsearch_client", raising=False)

    backend = sb.create_search_backend()

    assert isinstance(backend, IndexingSearchBackend)
    assert "clients.elasticsearch_client" not in sys.modules


def test_indexing_search_sends_query_and_size():
    http = FakeIndexing()
    backend = IndexingSearchBackend("http://indexing:8000/", session=http)

    result = backend.search_documents("코딩 스타일을", size=3)

    assert http.calls[0] == ("http://indexing:8000/api/v1/search-documents", {"q": "코딩 스타일을", "size": 3, "from": 0})
    assert [r["document_id"] for r in result["results"]] == ["doc-1", "doc-2"]


def test_indexing_get_document_returns_none_on_404_and_escapes_id():
    http = FakeIndexing(missing={"gone"})
    backend = IndexingSearchBackend("http://indexing:8000", session=http)

    assert backend.get_document("gone") is None
    backend.get_document("doc-1")
    assert http.calls[-1][0] == "http://indexing:8000/api/v1/documents/doc-1"

    http = FakeIndexing(hits=[{**HITS[0], "document_id": "a b/c"}])
    IndexingSearchBackend("http://indexing:8000", session=http).get_document("a b/c")
    assert http.calls[0][0] == "http://indexing:8000/api/v1/documents/a%20b%2Fc"


def test_indexing_server_error_is_raised_not_swallowed():
    backend = IndexingSearchBackend("http://indexing:8000", session=FakeIndexing(search_status=500))
    with pytest.raises(requests.HTTPError):
        backend.search_documents("x")


@pytest.fixture
def run_tool(monkeypatch):
    from primitives import tools

    def _run(backend):
        monkeypatch.setattr(tools, "search_backend", backend)
        server = FastMCP("t")
        tools.setup_tools(server)

        async def go():
            async with Client(server) as c:
                return await c.call_tool(
                    "query_functional_specification",
                    {"user_input": "코딩 스타일을", "language": "Java"},
                    raise_on_error=False,
                )

        return asyncio.run(go())

    return _run


def test_postgres_and_es_return_the_same_response_fields(run_tool):
    es = run_tool(FakeEsClient()).data
    pg = run_tool(IndexingSearchBackend("http://indexing:8000", session=FakeIndexing())).data

    es.pop("session_id")
    pg.pop("session_id")
    assert pg == es
    assert pg["status"] == "completed"
    assert set(pg["specifications"][0]) == {"filename", "title", "document_id", "score", "metadata"}


def test_postgres_response_values(run_tool):
    data = run_tool(IndexingSearchBackend("http://indexing:8000", session=FakeIndexing())).data

    first, second = data["specifications"]
    assert (first["filename"], first["document_id"], first["score"]) == ("coding-style.md", "doc-1", 3.2)
    assert second["filename"] == "doc-2"


def test_postgres_search_requests_top_three(run_tool):
    http = FakeIndexing()
    run_tool(IndexingSearchBackend("http://indexing:8000", session=http))
    assert http.calls[0][1]["size"] == 3


def test_postgres_no_hits_is_no_specifications(run_tool):
    data = run_tool(IndexingSearchBackend("http://indexing:8000", session=FakeIndexing(hits=[]))).data
    assert data["status"] == "no_specifications"


def test_postgres_skips_hits_whose_document_is_missing(run_tool):
    data = run_tool(IndexingSearchBackend("http://indexing:8000", session=FakeIndexing(missing={"doc-1"}))).data
    assert [s["document_id"] for s in data["specifications"]] == ["doc-2"]


def test_postgres_indexing_failure_is_functional_specification_error(run_tool):
    result = run_tool(IndexingSearchBackend("http://indexing:8000", session=FakeIndexing(search_status=500)))
    payload = json.loads(result.content[0].text)
    assert result.is_error
    assert payload["status"] == "error"
    assert payload["language"] == "Java"
    assert "500" in payload["error"]

"""
표준문서 업로드 MCP 도구 — Confluence 등에 있는 개발 가이드/코딩 컨벤션을 docs-portal 에 등록한다

포털의 사용자 토큰 API(PUT /api/v1/docs/standard, GET /api/v1/docs/standard/history)를 부른다.
스펙 워크플로우 도구와 같은 방식으로 인증한다: HTTP 요청의 Authorization: Bearer <포털 토큰>(MCP OAuth 토큰 포함)을 그대로 전달하고,
헤더가 없는 stdio 에서는 DOCS_PORTAL_USER/DOCS_PORTAL_PASSWORD 로 로그인한다. 포털이 등록자·수정자·수정 이력을 그 사용자로 기록한다.
같은 출처 URL 로 다시 올리면 포털이 같은 문서를 갱신(upsert)하고, 본문이 같으면 unchanged 로 응답한다.
올라간 문서는 인덱서가 색인하므로 query_functional_specification 이 그대로 찾는다.
스펙 워크플로우(PRD/기술문서 승인 상태 전이)와는 무관한 일반 문서 경로다.

환경변수 DOCS_STANDARD_PARENT_ID 가 있으면 새 문서를 그 폴더에 둔다.
"""
import hashlib
import logging
import os
import re
from typing import Annotated, Any, Dict, List, Optional
from urllib.parse import urlsplit, urlunsplit

from pydantic import Field

from clients.docs_portal_client import DocsPortalClient, PortalError
from tools.spec_workflow_tools import request_token

logger = logging.getLogger(__name__)

SOURCE_REPO = "standard-docs"
TITLE_PREFIX = "[표준문서]"
MAX_CONTENT_BYTES = 2 * 1024 * 1024
MAX_TITLE_LENGTH = 150


class StandardDocumentError(Exception):
    def __init__(self, message: str, http_status: Optional[int] = None):
        super().__init__(message)
        self.http_status = http_status


def canonical_source_url(source_url: str) -> str:
    """http(s) URL 만 받고, fragment 와 끝 슬래시를 떼어 같은 문서가 같은 키가 되게 한다."""
    parts = urlsplit((source_url or "").strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise StandardDocumentError("source_url 은 http(s) URL 이어야 합니다.", 400)
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path.rstrip("/"), parts.query, ""))


def build_source_key(source_url: str) -> str:
    return f"standard:{canonical_source_url(source_url)}"


def safe_title(title: str) -> str:
    """포털 문서 제목(파일명)이 된다. 경로 구분자와 제어문자는 쓸 수 없다."""
    cleaned = re.sub(r"[\\/\x00-\x1f]", "-", (title or "").strip())
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned:
        raise StandardDocumentError("title 이(가) 필요합니다.", 400)
    return cleaned[:MAX_TITLE_LENGTH]


def _yaml_text(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_markdown(title: str, content: str, source_url: str, category: Optional[str], tags: List[str]) -> str:
    """출처·분류를 front matter 로 본문 앞에 붙인다. 본문이 같으면 항상 같은 바이트(타임스탬프 없음)."""
    lines = ["---", f"title: {_yaml_text(title)}", f"source_url: {_yaml_text(source_url)}", "doc_type: 표준문서"]
    if category:
        lines.append(f"category: {_yaml_text(category)}")
    if tags:
        lines.append("tags: [" + ", ".join(_yaml_text(t) for t in tags) + "]")
    lines += ["---", "", content.strip(), ""]
    return "\n".join(lines)


def _message(e: PortalError) -> str:
    # 포털 클라이언트의 403 기본 문구는 스펙 워크플로우 역할 안내라 표준문서에는 맞지 않는다
    if e.status == 403:
        return "표준문서를 등록할 권한(역할)이 없습니다. UPLOADER, ADMIN, PLANNER, BACKEND, FRONTEND, DATA, REVIEWER 중 하나의 역할이 필요합니다."
    return str(e)


def upload_standard_document_impl(
    client: DocsPortalClient,
    title: str,
    content: str,
    source_url: str,
    category: Optional[str] = None,
    tags: Optional[List[str]] = None,
    parent_id: Optional[str] = None,
    env: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    env = os.environ if env is None else env
    if not (content or "").strip():
        raise StandardDocumentError("content 가 비어 있습니다.", 400)
    canonical = canonical_source_url(source_url)
    clean_title = safe_title(title)
    clean_category = (category or "").strip() or None
    clean_tags = [t.strip() for t in (tags or []) if t and t.strip()]

    body = build_markdown(clean_title, content, canonical, clean_category, clean_tags).encode("utf-8")
    if len(body) > MAX_CONTENT_BYTES:
        raise StandardDocumentError(f"본문이 너무 큽니다 ({len(body)} bytes > {MAX_CONTENT_BYTES}).", 413)
    digest = hashlib.sha256(body).hexdigest()

    form = {
        "sourceKey": build_source_key(canonical),
        "sourceRepo": SOURCE_REPO,
        "sourcePath": canonical,
        "sourceCommit": f"upload-{digest[:12]}",
        "contentHash": digest,
    }
    parent = (parent_id or env.get("DOCS_STANDARD_PARENT_ID") or "").strip()
    if parent:
        form["parentId"] = parent

    try:
        data = client.put_standard_document(form, f"{TITLE_PREFIX} {clean_title}.md", body)
    except PortalError as e:
        raise StandardDocumentError(_message(e), e.status)

    return {
        "document_id": data.get("documentId"),
        "result": data.get("result"),  # created | updated | unchanged
        "indexing_status": data.get("status"),
        "created_by": data.get("createdBy"),
        "created_by_user_id": data.get("createdByUserId"),
        "updated_by": data.get("updatedBy"),
        "updated_by_user_id": data.get("updatedByUserId"),
        "updated_at": data.get("updatedAt"),
        "source_key": form["sourceKey"],
        "title": f"{TITLE_PREFIX} {clean_title}",
    }


def history_impl(client: DocsPortalClient, source_url: str) -> Dict[str, Any]:
    try:
        return client.standard_document_history(build_source_key(source_url))
    except PortalError as e:
        raise StandardDocumentError(str(e), e.status)


def setup_standard_document_tools(mcp):
    env_client = DocsPortalClient()

    def run(call) -> Dict[str, Any]:
        try:
            token = request_token()
            return {"status": "success", "data": call(DocsPortalClient(token=token) if token else env_client)}
        except (StandardDocumentError, PortalError) as e:
            logger.error(f"표준문서 API 실패: {e}")
            return {"status": "error", "http_status": getattr(e, "http_status", None) or getattr(e, "status", None),
                    "message": str(e)}

    @mcp.tool()
    def upload_standard_document(
        title: Annotated[str, Field(description="문서 제목 (예: 'MNRP-BE-1 : 개발 가이드 정의')")],
        content: Annotated[str, Field(description="문서 전체 본문(markdown). 변경분이 아니라 전체여야 한다")],
        source_url: Annotated[str, Field(description="원문 출처 URL (예: Confluence 페이지 주소). 같은 URL 로 다시 올리면 같은 문서를 갱신한다")],
        category: Annotated[Optional[str], Field(description="분류 (예: 'BE 개발가이드', '코딩 컨벤션') (선택)")] = None,
        tags: Annotated[Optional[List[str]], Field(description="검색에 쓸 태그 목록 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        표준문서(개발 가이드, 코딩 컨벤션 등)를 docs-portal 에 등록하거나 갱신한다. 등록된 문서는 색인 후
        query_functional_specification 으로 검색된다. PRD/기술문서 워크플로우와는 별개이며 승인 단계가 없다.
        로그인한 사용자 계정으로 호출되며 등록자(created_by, created_by_user_id)·최종 수정자(updated_by, updated_by_user_id)·수정 이력이 그 사용자로 기록된다.
        조회 전용 계정은 403 이다. 출처 URL 이 같으면 같은 문서를 갱신(result=updated)하고, 본문이 같으면 아무것도 바꾸지 않는다(unchanged).
        제목은 처음 등록할 때의 값이 유지된다. 본문 앞에 출처·분류·태그가 front matter 로 붙는다.
        사용자가 업로드를 명시적으로 요청했을 때만 호출한다. 호출하면 포털에 문서가 만들어지거나 바뀐다.
        """
        return run(lambda c: upload_standard_document_impl(c, title, content, source_url, category, tags))

    @mcp.tool()
    def get_standard_document_history(
        source_url: Annotated[str, Field(description="등록할 때 쓴 원문 출처 URL")],
    ) -> Dict[str, Any]:
        """
        등록된 표준문서의 등록자, 최종 수정자(사용자 id와 username), 수정 이력(누가 언제 어떤 해시로 등록·갱신했는지)을 조회한다. 업로드하려면 포털 UPLOADER 등 쓰기 역할이 필요하다. 읽기 전용이다.
        """
        return run(lambda c: history_impl(c, source_url))

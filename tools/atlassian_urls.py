"""
Atlassian 참조 정보에서 클릭 가능한 URL 생성
"""
import os
from typing import Any, Dict, List, Optional
from config import ATLASSIAN_CONFIG


def get_atlassian_host() -> str:
    return (os.getenv("ATLASSIAN_HOST") or ATLASSIAN_CONFIG.get("host") or "").rstrip("/")


def build_jira_issue_url(issue_key: str) -> Optional[str]:
    host = get_atlassian_host()
    if not host or not issue_key:
        return None
    return f"{host}/browse/{issue_key}"


def build_confluence_page_url(page_id: Optional[str] = None, web_path: Optional[str] = None) -> Optional[str]:
    host = get_atlassian_host()
    if not host:
        return None
    if web_path:
        if web_path.startswith("http"):
            return web_path
        if not web_path.startswith("/"):
            web_path = f"/{web_path}"
        if web_path.startswith("/wiki"):
            return f"{host}{web_path}"
        return f"{host}/wiki{web_path}"
    if page_id:
        return f"{host}/wiki/pages/viewpage.action?pageId={page_id}"
    return None


def enrich_reference_with_url(reference: Dict[str, Any]) -> Dict[str, Any]:
    """참조 문서 dict에 url, link_label 필드 추가"""
    enriched = dict(reference)
    source = reference.get("source", "")

    if reference.get("url"):
        enriched["url"] = reference["url"]
    elif source in ("atlassian_jira",) or reference.get("key"):
        issue_key = reference.get("key") or (
            reference.get("value") if reference.get("type") in ("issue_key", "issue") else None
        )
        url = build_jira_issue_url(issue_key) if issue_key else None
        if url:
            enriched["url"] = url
            enriched["link_label"] = issue_key or reference.get("title") or "Jira Issue"
    elif source in ("atlassian_confluence", "atlassian_url"):
        url = build_confluence_page_url(
            page_id=reference.get("id") or (
                reference.get("value") if reference.get("type") == "page_id" else None
            ),
            web_path=reference.get("url"),
        )
        if url:
            enriched["url"] = url
            enriched["link_label"] = reference.get("title") or reference.get("id") or "Confluence Page"
    elif source == "atlassian_url" and reference.get("url"):
        enriched["url"] = reference["url"]
        enriched["link_label"] = reference.get("title") or reference["url"]

    if not enriched.get("link_label"):
        enriched["link_label"] = (
            reference.get("title")
            or reference.get("filename")
            or reference.get("key")
            or reference.get("uri")
            or reference.get("document_id")
            or "Reference"
        )
    return enriched


def enrich_references(references: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [enrich_reference_with_url(ref) for ref in references]

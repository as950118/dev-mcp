"""
MCP 도구 호출 결과에서 참조 문서/리소스 정보를 추출하는 유틸리티
"""
import json
import re
from typing import Any, Dict, List, Optional

ATLASSIAN_TOOL_PREFIXES = ("jira_", "confluence_")
DOCUMENT_TOOL_NAMES = {
    "query_functional_specification",
    "request_cursor_development",
    "query_figma_design",
}


def _safe_get(data: Any, *keys: str) -> Any:
    current = data
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _parse_tool_payload(result: Any) -> Optional[Any]:
    """ToolResult 또는 dict에서 구조화된 페이로드를 추출"""
    if result is None:
        return None

    structured = getattr(result, "structured_content", None)
    if structured is not None:
        return structured

    content = getattr(result, "content", None)
    if content is None and isinstance(result, dict):
        return result

    if isinstance(content, list):
        for block in content:
            text = getattr(block, "text", None)
            if not text:
                continue
            try:
                return json.loads(text)
            except (json.JSONDecodeError, TypeError):
                continue
    return None


def _extract_atlassian_from_args(tool_name: str, arguments: Dict[str, Any]) -> List[Dict[str, Any]]:
    refs: List[Dict[str, Any]] = []

    if tool_name.startswith("jira_"):
        for key in ("issue_key", "project_key", "jql"):
            value = arguments.get(key)
            if value:
                refs.append({"source": "atlassian_jira", "type": key, "value": value})

    if tool_name.startswith("confluence_"):
        for key in ("page_id", "query", "space_key", "title", "parent_id"):
            value = arguments.get(key)
            if value:
                refs.append({"source": "atlassian_confluence", "type": key, "value": value})

    return refs


def _extract_atlassian_from_result(tool_name: str, payload: Any) -> List[Dict[str, Any]]:
    refs: List[Dict[str, Any]] = []
    if not isinstance(payload, dict):
        return refs

    if tool_name == "jira_search_issues":
        for issue in payload.get("issues", []) or []:
            if isinstance(issue, dict) and issue.get("key"):
                refs.append({
                    "source": "atlassian_jira",
                    "type": "issue",
                    "key": issue.get("key"),
                    "title": issue.get("summary"),
                })

    if tool_name == "jira_get_issue":
        issue = payload.get("issue") or payload
        if isinstance(issue, dict) and issue.get("key"):
            fields = issue.get("fields", {})
            refs.append({
                "source": "atlassian_jira",
                "type": "issue",
                "key": issue.get("key"),
                "title": fields.get("summary") if isinstance(fields, dict) else None,
            })

    if tool_name == "jira_create_issue":
        issue = payload.get("issue")
        if isinstance(issue, dict) and issue.get("key"):
            refs.append({
                "source": "atlassian_jira",
                "type": "created_issue",
                "key": issue.get("key"),
            })

    if tool_name == "confluence_search_pages":
        for page in payload.get("pages", []) or []:
            if isinstance(page, dict):
                refs.append({
                    "source": "atlassian_confluence",
                    "type": "page",
                    "id": page.get("id"),
                    "title": page.get("title"),
                    "url": page.get("web_url"),
                })

    if tool_name in ("confluence_get_page", "confluence_create_page", "confluence_update_page"):
        page = payload.get("page") or payload
        if isinstance(page, dict):
            links = page.get("_links", {}) if isinstance(page.get("_links"), dict) else {}
            refs.append({
                "source": "atlassian_confluence",
                "type": "page",
                "id": page.get("id"),
                "title": page.get("title"),
                "url": links.get("webui") or page.get("web_url"),
                "version": _safe_get(page, "version", "number") or payload.get("version"),
            })

    return refs


def _extract_local_documents(tool_name: str, arguments: Dict[str, Any], payload: Any) -> List[Dict[str, Any]]:
    refs: List[Dict[str, Any]] = []

    if tool_name == "query_functional_specification" and isinstance(payload, dict):
        specs = payload.get("specifications") or payload.get("standards_docs") or []
        for spec in specs:
            if not isinstance(spec, dict):
                continue
            refs.append({
                "source": "functional_spec",
                "document_id": spec.get("document_id"),
                "filename": spec.get("filename"),
                "title": spec.get("title"),
                "score": spec.get("score"),
            })

    if tool_name == "request_cursor_development":
        standards = arguments.get("standards_docs")
        if isinstance(standards, dict):
            root = standards.get("standards_docs", standards)
            spec = standards.get("specification") or (root.get("specification") if isinstance(root, dict) else None)
            if isinstance(spec, dict):
                refs.append({
                    "source": "development_standard",
                    "filename": spec.get("filename"),
                    "title": spec.get("title"),
                    "document_id": spec.get("document_id"),
                })
            applied = standards.get("standards_applied")
            if isinstance(applied, list):
                for title in applied:
                    refs.append({"source": "development_standard", "title": title})

    return refs


def extract_resource_reference(resource_uri: str) -> Dict[str, Any]:
    """MCP 리소스 URI에서 문서 참조 정보 추출"""
    ref: Dict[str, Any] = {"source": "mcp_resource", "uri": resource_uri}

    if "atlassian.net" in resource_uri or "confluence" in resource_uri.lower():
        ref["source"] = "atlassian_confluence"
    elif "DevelopmentStandardsDefinition" in resource_uri:
        ref["source"] = "development_standard"
        ref["path"] = resource_uri
    elif "FunctionalSpecification" in resource_uri:
        ref["source"] = "functional_spec"
        ref["path"] = resource_uri

    return ref


def extract_usage_summary(
    tool_name: str,
    arguments: Optional[Dict[str, Any]],
    result: Any = None,
) -> Dict[str, Any]:
    """도구 호출에서 추출 가능한 참조 문서/리소스 요약"""
    args = arguments or {}
    payload = _parse_tool_payload(result)

    references: List[Dict[str, Any]] = []
    references.extend(_extract_atlassian_from_args(tool_name, args))
    references.extend(_extract_atlassian_from_result(tool_name, payload))
    references.extend(_extract_local_documents(tool_name, args, payload))

    # 응답 본문에 포함된 Atlassian URL 탐지
    if payload is not None:
        text_blob = json.dumps(payload, ensure_ascii=False)
        for url in re.findall(r"https?://[^\s\"']*atlassian\.net[^\s\"']*", text_blob):
            references.append({"source": "atlassian_url", "url": url})

    # 중복 제거
    unique_refs: List[Dict[str, Any]] = []
    seen = set()
    for ref in references:
        key = json.dumps(ref, sort_keys=True, ensure_ascii=False)
        if key not in seen:
            seen.add(key)
            unique_refs.append(ref)

    summary: Dict[str, Any] = {"references": unique_refs}
    if payload is not None and isinstance(payload, dict):
        summary["result_status"] = payload.get("status")
    return summary

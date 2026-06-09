"""
Atlassian (Jira + Confluence) tools for MCP server
"""
import logging
from typing import Any, Dict, List, Optional, Union

from fastmcp import Context

from clients.api_audit import merge_audit_extra_args
from clients.atlassian_client import atlassian_client

logger = logging.getLogger(__name__)


def setup_atlassian_tools(mcp):
    """Atlassian (Jira + Confluence) MCP Tool들을 등록하는 함수"""

    # ============================================================ Jira

    @mcp.tool()
    def jira_search_issues(
        jql: str,
        limit: int = 20,
        fields: Optional[List[str]] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        JQL로 Jira 이슈를 검색하는 도구
        Args:
            jql: Jira Query Language 쿼리 (예: 'project = ABC AND status = "To Do"')
            limit: 결과 최대 개수 (기본 20)
            fields: 반환할 필드 리스트 (None이면 summary, status, assignee, priority, issuetype, updated)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Jira 이슈 검색: jql={jql!r}, limit={limit}")
        result = atlassian_client.jira_search_issues(jql=jql, limit=limit, fields=fields)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"{result.get('returned', 0)}/{result.get('total', 0)}건 조회",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def jira_get_issue(issue_key: str, ctx: Context = None) -> Dict[str, Any]:
        """
        Jira 이슈 단건 상세 조회
        Args:
            issue_key: 이슈 키 (예: 'ABC-123')
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Jira 이슈 조회: {issue_key}")
        result = atlassian_client.jira_get_issue(issue_key)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        merge_audit_extra_args({"resource": issue_key, "title": result.get("summary")})
        return {
            "status": "success",
            "message": f"{issue_key}: {result.get('summary')}",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def jira_create_issue(
        project_key: str,
        summary: str,
        description: Optional[str] = None,
        issue_type: str = "Task",
        assignee_account_id: Optional[str] = None,
        labels: Optional[List[str]] = None,
        priority: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Jira 이슈 생성
        Args:
            project_key: 프로젝트 키 (예: 'ABC')
            summary: 이슈 제목
            description: 본문 (plain text — 자동으로 ADF로 변환됨)
            issue_type: 'Task' | 'Bug' | 'Story' | 'Epic' 등 (기본 'Task')
            assignee_account_id: 담당자 accountId (선택)
            labels: 라벨 리스트 (선택)
            priority: 우선순위 이름 (예: 'High', 'Medium')
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Jira 이슈 생성: {project_key} / {summary}")
        result = atlassian_client.jira_create_issue(
            project_key=project_key,
            summary=summary,
            description=description,
            issue_type=issue_type,
            assignee_account_id=assignee_account_id,
            labels=labels,
            priority=priority,
        )

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"이슈 생성됨: {result.get('key')}",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def jira_update_issue(
        issue_key: str,
        fields: Dict[str, Any],
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Jira 이슈 수정 (필드 단위 update)
        Args:
            issue_key: 이슈 키 (예: 'ABC-123')
            fields: 수정할 필드 dict. 예시:
                {"summary": "new title"}
                {"description": "plain text"}  ← 자동 ADF 변환
                {"labels": ["urgent"]}
                {"priority": {"name": "High"}}
                {"assignee": {"accountId": "..."}}
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Jira 이슈 수정: {issue_key} fields={list(fields.keys())}")
        result = atlassian_client.jira_update_issue(issue_key=issue_key, fields=fields)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"{issue_key} 수정 완료: {result.get('updated_fields')}",
            "data": result,
            "session_id": session_id,
        }

    # ====================================================== Confluence

    @mcp.tool()
    def confluence_search_pages(
        cql: str,
        limit: int = 20,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        CQL로 Confluence 페이지 검색
        Args:
            cql: Confluence Query Language (예: 'space = DEV AND title ~ "회의록"')
            limit: 결과 최대 개수 (기본 20)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Confluence 검색: cql={cql!r}, limit={limit}")
        result = atlassian_client.confluence_search_pages(cql=cql, limit=limit)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"{result.get('returned', 0)}건 조회",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def confluence_get_page(
        page_id: str,
        expand: str = "body.storage,version,space",
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Confluence 페이지 단건 조회 (storage 포맷 본문 포함)
        Args:
            page_id: 페이지 ID
            expand: Confluence expand 파라미터 (기본 'body.storage,version,space')
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Confluence 페이지 조회: {page_id}")
        result = atlassian_client.confluence_get_page(page_id=page_id, expand=expand)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        merge_audit_extra_args({"resource": page_id, "title": result.get("title")})
        return {
            "status": "success",
            "message": f"{result.get('title')} (v{result.get('version')})",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def confluence_create_page(
        space: str,
        title: str,
        body: str,
        parent_id: Optional[str] = None,
        representation: str = "storage",
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Confluence 페이지 생성
        Args:
            space: 스페이스 키 (예: 'DEV')
            title: 페이지 제목
            body: 페이지 본문. representation에 따라 형식 결정
            parent_id: 부모 페이지 ID (선택)
            representation: 'storage' (XHTML, 기본) | 'wiki' | 'editor'
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Confluence 페이지 생성: space={space}, title={title!r}")
        result = atlassian_client.confluence_create_page(
            space=space,
            title=title,
            body=body,
            parent_id=parent_id,
            representation=representation,
        )

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"페이지 생성됨: {result.get('title')}",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def confluence_update_page(
        page_id: str,
        title: str,
        body: str,
        representation: str = "storage",
        minor_edit: bool = False,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Confluence 페이지 수정
        Args:
            page_id: 페이지 ID
            title: 새 제목 (기존과 동일해도 필수)
            body: 새 본문
            representation: 'storage' (기본) | 'wiki' | 'editor'
            minor_edit: True면 알림 없는 minor 수정으로 처리
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"Confluence 페이지 수정: {page_id}")
        result = atlassian_client.confluence_update_page(
            page_id=page_id,
            title=title,
            body=body,
            representation=representation,
            minor_edit=minor_edit,
        )

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"수정 완료: {result.get('title')} (v{result.get('version')})",
            "data": result,
            "session_id": session_id,
        }

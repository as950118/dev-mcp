"""
관리자 전용 MCP 도구 (대시보드, 통계, 리포트 export)
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Literal

from fastmcp import Context

from tools.admin_analytics import (
    get_dashboard_overview,
    get_daily_stats,
    refresh_daily_stats,
    build_atlassian_report_rows,
    search_usage_by_user as query_usage_by_user,
    search_usage_by_tool as query_usage_by_tool,
    search_usage_by_document as query_usage_by_document,
    get_usage_filter_options as fetch_usage_filter_options,
)
from tools.admin_auth import require_admin, extract_auth_from_context
from tools.report_exporter import export_usage_report as write_usage_report_file

logger = logging.getLogger("AdminTools")


def setup_admin_tools(mcp):
    """관리자 전용 MCP 도구 등록"""

    @mcp.tool()
    def get_admin_dashboard(
        days: int = 30,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        관리자 전용 사용 현황 대시보드 데이터를 조회합니다. (admin 권한 필요)

        최근 N일간 총 호출 수, 사용자/도구 Top 10, Atlassian 문서 참조 Top 10,
        일별 통계, 최근 활동 내역을 반환합니다.

        Args:
            days: 조회 기간 (일, 기본 30)
            token: JWT 인증 토큰
            ctx: MCP 실행 컨텍스트
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        dashboard = get_dashboard_overview(days=days)
        dashboard["status"] = "success"
        dashboard["requested_by"] = user_info["username"]
        return dashboard

    @mcp.tool()
    def get_daily_usage_stats(
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        refresh: bool = False,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        일별 MCP 사용 통계를 조회합니다. (admin 권한 필요)

        Args:
            start_date: 시작일 (YYYY-MM-DD, 기본: 30일 전)
            end_date: 종료일 (YYYY-MM-DD, 기본: 오늘)
            refresh: True면 캐시 무시하고 재집계
            token: JWT 인증 토큰
            ctx: MCP 실행 컨텍스트
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        if not end_date:
            end_date = datetime.now().strftime("%Y-%m-%d")
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

        stats = get_daily_stats(start_date=start_date, end_date=end_date, refresh=refresh)
        return {
            "status": "success",
            "requested_by": user_info["username"],
            "period": {"start_date": start_date, "end_date": end_date},
            "daily_stats": stats,
            "total_days": len(stats),
        }

    @mcp.tool()
    def refresh_daily_usage_stats(
        start_date: str,
        end_date: str,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        지정 기간의 일별 통계를 강제 재집계합니다. (admin 권한 필요)

        Args:
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            token: JWT 인증 토큰
            ctx: MCP 실행 컨텍스트
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        stats = refresh_daily_stats(start_date, end_date)
        return {
            "status": "success",
            "requested_by": user_info["username"],
            "refreshed_days": len(stats),
            "daily_stats": stats,
        }

    @mcp.tool()
    def export_usage_report(
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        report_format: Literal["html", "markdown", "csv"] = "html",
        limit: int = 500,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Confluence/Jira URL이 포함된 사용 내역 리포트를 export합니다. (admin 권한 필요)

        HTML 리포트는 클릭 가능한 Atlassian 링크를 포함합니다.

        Args:
            start_date: 시작일 (YYYY-MM-DD, 기본: 30일 전)
            end_date: 종료일 (YYYY-MM-DD, 기본: 오늘)
            report_format: html | markdown | csv
            limit: 포함할 Atlassian 관련 기록 수 (기본 500)
            token: JWT 인증 토큰
            ctx: MCP 실행 컨텍스트
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        if not end_date:
            end_date = datetime.now().strftime("%Y-%m-%d")
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

        result = write_usage_report_file(
            start_date=start_date,
            end_date=end_date,
            report_format=report_format,
            limit=limit,
        )
        result["status"] = "success"
        result["requested_by"] = user_info["username"]
        result["message"] = (
            f"{report_format.upper()} 리포트가 생성되었습니다: {result['filepath']}"
        )
        return result

    @mcp.tool()
    def get_atlassian_usage_report(
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 100,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Atlassian(Confluence/Jira) 문서 참조 내역을 JSON으로 조회합니다. (admin 권한 필요)

        Args:
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            limit: 최대 기록 수
            token: JWT 인증 토큰
            ctx: MCP 실행 컨텍스트
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        if not end_date:
            end_date = datetime.now().strftime("%Y-%m-%d")
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

        rows = build_atlassian_report_rows(start_date=start_date, end_date=end_date, limit=limit)
        return {
            "status": "success",
            "requested_by": user_info["username"],
            "period": {"start_date": start_date, "end_date": end_date},
            "records": rows,
            "total_records": len(rows),
        }

    @mcp.tool()
    def search_usage_by_user(
        username: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        특정 사용자의 MCP 사용 내역을 검색합니다. (admin 권한 필요)

        Args:
            username: 검색할 사용자명
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            limit: 반환 건수
            offset: 페이지 offset
            token: JWT 인증 토큰
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        data = query_usage_by_user(username, start_date, end_date, limit, offset)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return data

    @mcp.tool()
    def search_usage_by_tool(
        tool_name: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        특정 MCP 도구의 사용 내역을 검색합니다. (admin 권한 필요)

        Args:
            tool_name: 검색할 도구명 (예: confluence_get_page)
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            limit: 반환 건수
            offset: 페이지 offset
            token: JWT 인증 토큰
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        data = query_usage_by_tool(tool_name, start_date, end_date, limit, offset)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return data

    @mcp.tool()
    def search_usage_by_document(
        document_query: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        문서/이슈/파일명으로 MCP 사용 내역을 검색합니다. (admin 권한 필요)

        Confluence 페이지 제목, Jira 이슈 키, 기능명세 filename 등으로 검색합니다.

        Args:
            document_query: 문서 검색어 (예: CMP-102, MNRP-BE-7)
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            limit: 반환 건수
            offset: 페이지 offset
            token: JWT 인증 토큰
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        data = query_usage_by_document(document_query, start_date, end_date, limit, offset)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return data

    @mcp.tool()
    def get_usage_filter_options(
        limit: int = 100,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        검색 필터용 사용자/도구/문서 목록을 조회합니다. (admin 권한 필요)

        Args:
            limit: 각 목록 최대 개수
            token: JWT 인증 토큰
        """
        session_id, token = extract_auth_from_context(ctx, token)
        ok, user_info, error = require_admin(session_id, token)
        if not ok:
            return {"status": "error", "message": error}

        data = fetch_usage_filter_options(limit)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return data

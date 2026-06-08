"""
GitLab tools for MCP server
"""
import logging
from typing import Any, Dict, List, Optional, Union

from fastmcp import Context

from clients.gitlab_client import gitlab_client

logger = logging.getLogger(__name__)


def setup_gitlab_tools(mcp):
    """GitLab MCP Tool들을 등록하는 함수"""

    # ============================================================ Project

    @mcp.tool()
    def gitlab_list_projects(
        search: Optional[str] = None,
        limit: int = 20,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab 프로젝트 검색/목록
        Args:
            search: 검색어 (이름/경로). None이면 접근 가능한 프로젝트 전체에서 limit만큼
            limit: 결과 최대 개수 (기본 20)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab 프로젝트 검색: search={search!r}, limit={limit}")
        result = gitlab_client.list_projects(search=search, limit=limit)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"{result.get('returned', 0)}건 조회",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def gitlab_get_project(
        project_id_or_path: Union[int, str],
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab 프로젝트 단건 조회
        Args:
            project_id_or_path: 프로젝트 ID(int) 또는 namespace/path 문자열 (예: 'okestrolab/satc')
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab 프로젝트 조회: {project_id_or_path}")
        result = gitlab_client.get_project(project_id_or_path)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": result.get("path_with_namespace"),
            "data": result,
            "session_id": session_id,
        }

    # ============================================================= Branch

    @mcp.tool()
    def gitlab_list_branches(
        project_id_or_path: Union[int, str],
        search: Optional[str] = None,
        limit: int = 50,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab 브랜치 목록 조회
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path
            search: 브랜치명 검색어 (선택)
            limit: 결과 최대 개수 (기본 50)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab 브랜치 목록: {project_id_or_path}, search={search!r}")
        result = gitlab_client.list_branches(project_id_or_path, search=search, limit=limit)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"{result.get('returned', 0)}개 브랜치",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def gitlab_create_branch(
        project_id_or_path: Union[int, str],
        branch: str,
        ref: str,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab 브랜치 생성
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path
            branch: 새로 만들 브랜치 이름
            ref: 분기 시작점 (브랜치명, 태그명, 또는 커밋 SHA)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab 브랜치 생성: {project_id_or_path} / {branch} <- {ref}")
        result = gitlab_client.create_branch(project_id_or_path, branch=branch, ref=ref)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"브랜치 생성됨: {result.get('name')}",
            "data": result,
            "session_id": session_id,
        }

    # ============================================================= Commit

    @mcp.tool()
    def gitlab_commit_files(
        project_id_or_path: Union[int, str],
        branch: str,
        commit_message: str,
        actions: List[Dict[str, Any]],
        start_branch: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab 파일 일괄 커밋 (한 번의 API 호출로 여러 파일 변경)
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path
            branch: 커밋할 대상 브랜치 (이미 존재해야 함, 또는 start_branch와 함께 사용)
            commit_message: 커밋 메시지
            actions: 변경사항 리스트. 각 dict는:
                {"action": "create"|"update"|"delete"|"move", "file_path": "...", "content": "...", "previous_path": "..."}
                content는 create/update에만 필요. previous_path는 move에 필요
            start_branch: branch가 없을 때 분기 시작점. 지정하면 branch를 자동 생성하면서 커밋
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(
            f"GitLab 커밋: {project_id_or_path} / {branch} ({len(actions)}개 변경)"
        )
        result = gitlab_client.commit_files(
            project_id_or_path,
            branch=branch,
            commit_message=commit_message,
            actions=actions,
            start_branch=start_branch,
        )

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"커밋 생성: {result.get('short_id')} - {result.get('title')}",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def gitlab_get_commit(
        project_id_or_path: Union[int, str],
        commit_sha: str,
        include_diff: bool = True,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab 커밋 단건 상세 조회
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path (예: 'CMP3052/cmp3052-backend')
            commit_sha: 커밋 SHA (전체 또는 short SHA)
            include_diff: True면 변경 파일 diff 포함 (기본 True)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab 커밋 조회: {project_id_or_path} @ {commit_sha}")
        result = gitlab_client.get_commit(
            project_id_or_path,
            commit_sha=commit_sha,
            include_diff=include_diff,
        )

        if result.get("error"):
            return {
                "status": "error",
                "message": result["error"],
                "session_id": session_id,
                "project_id_or_path": project_id_or_path,
                "commit_sha": commit_sha,
            }

        return {
            "status": "success",
            "message": f"{result.get('short_id')}: {result.get('title')}",
            "data": result,
            "session_id": session_id,
        }

    # ==================================================== Merge Request

    @mcp.tool()
    def gitlab_list_merge_requests(
        project_id_or_path: Union[int, str],
        state: str = "opened",
        search: Optional[str] = None,
        limit: int = 20,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab MR 목록 조회
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path
            state: 'opened' | 'closed' | 'merged' | 'all' (기본 'opened')
            search: 제목/설명 검색어 (선택)
            limit: 결과 최대 개수 (기본 20)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab MR 목록: {project_id_or_path}, state={state}")
        result = gitlab_client.list_merge_requests(
            project_id_or_path, state=state, search=search, limit=limit
        )

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"{result.get('returned', 0)}건 조회",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def gitlab_get_merge_request(
        project_id_or_path: Union[int, str],
        mr_iid: int,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab MR 단건 상세 조회
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path
            mr_iid: MR의 IID (프로젝트 내 번호, MR URL의 끝자리)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab MR 조회: {project_id_or_path}!{mr_iid}")
        result = gitlab_client.get_merge_request(project_id_or_path, mr_iid=mr_iid)

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"!{mr_iid}: {result.get('title')}",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def gitlab_create_merge_request(
        project_id_or_path: Union[int, str],
        source_branch: str,
        target_branch: str,
        title: str,
        description: Optional[str] = None,
        assignee_ids: Optional[List[int]] = None,
        reviewer_ids: Optional[List[int]] = None,
        labels: Optional[List[str]] = None,
        remove_source_branch: bool = False,
        draft: bool = False,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab Merge Request 생성
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path
            source_branch: 머지할 브랜치
            target_branch: 머지될 대상 브랜치 (예: 'main')
            title: MR 제목
            description: MR 본문 (Markdown)
            assignee_ids: 담당자 user ID 리스트
            reviewer_ids: 리뷰어 user ID 리스트
            labels: 라벨 이름 리스트
            remove_source_branch: 머지 후 source 브랜치 삭제 여부
            draft: True면 Draft MR로 생성 (제목에 'Draft:' 접두사 자동 추가)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(
            f"GitLab MR 생성: {project_id_or_path} {source_branch} -> {target_branch}"
        )
        result = gitlab_client.create_merge_request(
            project_id_or_path,
            source_branch=source_branch,
            target_branch=target_branch,
            title=title,
            description=description,
            assignee_ids=assignee_ids,
            reviewer_ids=reviewer_ids,
            labels=labels,
            remove_source_branch=remove_source_branch,
            draft=draft,
        )

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"MR 생성: !{result.get('iid')} {result.get('title')}",
            "data": result,
            "session_id": session_id,
        }

    @mcp.tool()
    def gitlab_update_merge_request(
        project_id_or_path: Union[int, str],
        mr_iid: int,
        fields: Dict[str, Any],
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        GitLab MR 필드 수정
        Args:
            project_id_or_path: 프로젝트 ID 또는 namespace/path
            mr_iid: MR IID
            fields: 수정할 필드 dict. 예시:
                {"title": "new title"}
                {"description": "new body"}
                {"labels": "bug,frontend"}        # 콤마 구분 문자열
                {"state_event": "close"}          # 'close' | 'reopen'
                {"assignee_ids": [123]}
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"GitLab MR 수정: !{mr_iid} fields={list(fields.keys())}")
        result = gitlab_client.update_merge_request(
            project_id_or_path, mr_iid=mr_iid, fields=fields
        )

        if result.get("error"):
            return {"status": "error", "message": result["error"], "session_id": session_id}

        return {
            "status": "success",
            "message": f"!{mr_iid} 수정 완료: {result.get('updated_fields')}",
            "data": result,
            "session_id": session_id,
        }

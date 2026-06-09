"""
Bitbucket tools for MCP server
"""
import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from clients.bitbucket_client import create_bitbucket_client
from clients.api_audit import merge_audit_extra_args
from config import BITBUCKET_CONFIG, LANGUAGE_REPOSITORIES

logger = logging.getLogger(__name__)


def _create_bitbucket_client():
    return create_bitbucket_client(
        username=BITBUCKET_CONFIG.get("username", ""),
        app_password=BITBUCKET_CONFIG.get("app_password", ""),
        workspace=BITBUCKET_CONFIG.get("workspace", ""),
        api_token=BITBUCKET_CONFIG.get("api_token", ""),
    )


def _default_repo_names() -> List[str]:
    return [repo["name"] for repo in LANGUAGE_REPOSITORIES.values()]


def _resolve_repo_name(
    repo_name: Optional[str],
    language: Optional[str],
) -> Optional[str]:
    if repo_name:
        return repo_name

    if language:
        repo_info = LANGUAGE_REPOSITORIES.get(language)
        if not repo_info:
            return None
        return repo_info["name"]

    return None


def setup_bitbucket_tools(mcp):
    """Bitbucket MCP Tool들을 등록하는 함수"""

    @mcp.tool()
    def bitbucket_get_pull_request(
        pr_id: int,
        repo_name: Optional[str] = None,
        language: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        Bitbucket Pull Request 단건 조회

        Args:
            pr_id: PR ID (저장소 내 번호, PR URL의 숫자)
            repo_name: Repository 이름 (예: okestro-cmp-app). 생략 시 language 또는 기본 repo 목록으로 검색
            language: 프로그래밍 언어 (Java, Go, TypeScript). repo_name 대신 사용 가능
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        resolved_repo = _resolve_repo_name(repo_name, language)

        logger.info(
            f"Bitbucket PR 조회: pr_id={pr_id}, repo_name={resolved_repo!r}, language={language!r}"
        )

        client = _create_bitbucket_client()
        if not client:
            return {
                "status": "error",
                "message": "Bitbucket 클라이언트 초기화 실패",
                "session_id": session_id,
                "troubleshooting": [
                    "BITBUCKET_API_TOKEN 사용 시 Atlassian 이메일(BITBUCKET_USERNAME 또는 ATLASSIAN_USERNAME) 필요",
                    "BITBUCKET_WORKSPACE 값 확인",
                    "API token에 pullrequest:read, repository:read scope 포함 여부 확인",
                ],
            }

        if resolved_repo:
            result = client.get_pull_request(resolved_repo, pr_id)
            if result.get("error"):
                return {
                    "status": "error",
                    "message": result["error"],
                    "session_id": session_id,
                    "repository": resolved_repo,
                    "pr_id": pr_id,
                }

            merge_audit_extra_args({"resource": resolved_repo})
            return {
                "status": "success",
                "message": f"#{pr_id}: {result.get('title')}",
                "data": result,
                "session_id": session_id,
            }

        search_result = client.find_pull_request(pr_id, _default_repo_names())
        if search_result.get("error"):
            return {
                "status": "error",
                "message": search_result["error"],
                "session_id": session_id,
                "pr_id": pr_id,
                "searched_repositories": search_result.get("searched_repositories", []),
                "troubleshooting": [
                    "repo_name 또는 language 파라미터로 저장소를 지정하세요",
                    "PR ID는 저장소별로 독립적으로 부여됩니다",
                ],
            }

        matches = search_result.get("matches", [])
        if len(matches) == 1:
            match = matches[0]
            merge_audit_extra_args({"resource": match.get("repository")})
            return {
                "status": "success",
                "message": f"#{pr_id}: {match.get('title')}",
                "data": match,
                "session_id": session_id,
            }

        return {
            "status": "ambiguous",
            "message": f"PR #{pr_id}이(가) {len(matches)}개 저장소에서 발견되었습니다. repo_name 또는 language를 지정하세요.",
            "matches": matches,
            "session_id": session_id,
            "pr_id": pr_id,
        }

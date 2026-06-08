"""
GitLab API 클라이언트
"""
import logging
from typing import Any, Dict, List, Optional, Union

import gitlab
from gitlab.exceptions import GitlabError

from config import GITLAB_CONFIG

logger = logging.getLogger("GitLabClient")


def _record_gitlab_access(
    operation: str,
    project: Union[int, str],
    *,
    extra_args: Optional[Dict[str, Any]] = None,
    status: str = "success",
    error_message: Optional[str] = None,
) -> None:
    try:
        from clients.api_audit import record_gitlab_api_access

        record_gitlab_api_access(
            operation=operation,
            project=str(project),
            extra_args=extra_args,
            status=status,
            error_message=error_message,
        )
    except Exception as e:
        logger.debug(f"GitLab API audit log skip/fail: {e}")


class GitLabClient:
    """GitLab REST API 래퍼 (python-gitlab 기반)."""

    def __init__(self):
        self.url = GITLAB_CONFIG.get("url")
        self.private_token = GITLAB_CONFIG.get("private_token")
        self.default_branch = GITLAB_CONFIG.get("default_branch", "main")

        if not self.private_token:
            logger.warning(
                "GitLab 자격 정보가 설정되지 않았습니다. "
                "GITLAB_PRIVATE_TOKEN 환경변수를 설정해주세요."
            )
            self._gl: Optional[gitlab.Gitlab] = None
            return

        self._gl = gitlab.Gitlab(url=self.url, private_token=self.private_token)
        try:
            self._gl.auth()
            logger.info(f"GitLabClient 초기화 완료: {self.url}")
        except GitlabError as e:
            logger.warning(f"GitLab 인증 실패(클라이언트는 생성됨): {e}")

    # ---------------------------------------------------------------- internal

    def _get_project(self, project_id_or_path: Union[int, str]):
        return self._gl.projects.get(project_id_or_path)

    @staticmethod
    def _project_brief(p) -> Dict[str, Any]:
        return {
            "id": p.id,
            "path_with_namespace": getattr(p, "path_with_namespace", None),
            "name": getattr(p, "name", None),
            "default_branch": getattr(p, "default_branch", None),
            "web_url": getattr(p, "web_url", None),
            "visibility": getattr(p, "visibility", None),
            "description": getattr(p, "description", None),
        }

    @staticmethod
    def _mr_brief(mr) -> Dict[str, Any]:
        return {
            "iid": mr.iid,
            "id": mr.id,
            "title": mr.title,
            "state": mr.state,
            "source_branch": mr.source_branch,
            "target_branch": mr.target_branch,
            "author": (mr.author or {}).get("username") if isinstance(mr.author, dict) else getattr(mr.author, "username", None),
            "web_url": mr.web_url,
            "draft": getattr(mr, "draft", None),
            "merge_status": getattr(mr, "merge_status", None),
            "created_at": getattr(mr, "created_at", None),
            "updated_at": getattr(mr, "updated_at", None),
        }

    # ---------------------------------------------------------------- Project

    def list_projects(self, search: Optional[str] = None, limit: int = 20) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            kwargs: Dict[str, Any] = {"per_page": limit, "page": 1}
            if search:
                kwargs["search"] = search
            projects = self._gl.projects.list(**kwargs)
            return {
                "returned": len(projects),
                "projects": [self._project_brief(p) for p in projects],
            }
        except GitlabError as e:
            logger.error(f"GitLab 프로젝트 목록 실패: {e}")
            return {"error": str(e)}

    def get_project(self, project_id_or_path: Union[int, str]) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            data = self._project_brief(p)
            data["raw"] = p.attributes
            _record_gitlab_access("get_project", p.path_with_namespace)
            return data
        except GitlabError as e:
            logger.error(f"GitLab 프로젝트 조회 실패 ({project_id_or_path}): {e}")
            _record_gitlab_access(
                "get_project",
                project_id_or_path,
                status="error",
                error_message=str(e),
            )
            return {"error": str(e)}

    # ----------------------------------------------------------------- Branch

    def list_branches(
        self,
        project_id_or_path: Union[int, str],
        search: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            kwargs: Dict[str, Any] = {"per_page": limit, "page": 1}
            if search:
                kwargs["search"] = search
            branches = p.branches.list(**kwargs)
            result = {
                "project": p.path_with_namespace,
                "returned": len(branches),
                "branches": [
                    {
                        "name": b.name,
                        "commit_sha": (b.commit or {}).get("short_id"),
                        "merged": b.merged,
                        "protected": b.protected,
                        "default": b.default,
                        "web_url": b.web_url,
                    }
                    for b in branches
                ],
            }
            _record_gitlab_access("list_branches", p.path_with_namespace, extra_args={"search": search})
            return result
        except GitlabError as e:
            logger.error(f"GitLab 브랜치 목록 실패: {e}")
            _record_gitlab_access(
                "list_branches",
                project_id_or_path,
                extra_args={"search": search},
                status="error",
                error_message=str(e),
            )
            return {"error": str(e)}

    def create_branch(
        self,
        project_id_or_path: Union[int, str],
        branch: str,
        ref: str,
    ) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            b = p.branches.create({"branch": branch, "ref": ref})
            return {
                "project": p.path_with_namespace,
                "name": b.name,
                "commit_sha": (b.commit or {}).get("short_id"),
                "web_url": b.web_url,
            }
        except GitlabError as e:
            logger.error(f"GitLab 브랜치 생성 실패: {e}")
            return {"error": str(e)}

    # ----------------------------------------------------------------- Commit

    def commit_files(
        self,
        project_id_or_path: Union[int, str],
        branch: str,
        commit_message: str,
        actions: List[Dict[str, Any]],
        start_branch: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        actions 예시:
            [{"action": "create", "file_path": "README.md", "content": "..."},
             {"action": "update", "file_path": "src/a.py", "content": "..."},
             {"action": "delete", "file_path": "old.txt"}]
        """
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            data: Dict[str, Any] = {
                "branch": branch,
                "commit_message": commit_message,
                "actions": actions,
            }
            if start_branch:
                data["start_branch"] = start_branch
            commit = p.commits.create(data)
            return {
                "project": p.path_with_namespace,
                "id": commit.id,
                "short_id": commit.short_id,
                "title": commit.title,
                "web_url": commit.web_url,
            }
        except GitlabError as e:
            logger.error(f"GitLab 커밋 실패: {e}")
            return {"error": str(e)}

    def get_commit(
        self,
        project_id_or_path: Union[int, str],
        commit_sha: str,
        include_diff: bool = True,
    ) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            commit = p.commits.get(commit_sha)
            data: Dict[str, Any] = {
                "project": p.path_with_namespace,
                "id": commit.id,
                "short_id": commit.short_id,
                "title": commit.title,
                "message": commit.message,
                "author_name": commit.author_name,
                "author_email": commit.author_email,
                "committer_name": commit.committer_name,
                "committer_email": commit.committer_email,
                "authored_date": commit.authored_date,
                "committed_date": commit.committed_date,
                "web_url": commit.web_url,
                "parent_ids": commit.parent_ids,
                "stats": commit.stats,
            }

            if include_diff:
                data["files"] = [
                    {
                        "old_path": diff.get("old_path"),
                        "new_path": diff.get("new_path"),
                        "new_file": diff.get("new_file"),
                        "renamed_file": diff.get("renamed_file"),
                        "deleted_file": diff.get("deleted_file"),
                        "diff": diff.get("diff"),
                    }
                    for diff in commit.diff()
                ]

            _record_gitlab_access(
                "get_commit",
                p.path_with_namespace,
                extra_args={"commit_sha": commit_sha},
            )
            return data
        except GitlabError as e:
            logger.error(f"GitLab 커밋 조회 실패 ({commit_sha}): {e}")
            _record_gitlab_access(
                "get_commit",
                project_id_or_path,
                extra_args={"commit_sha": commit_sha},
                status="error",
                error_message=str(e),
            )
            return {"error": str(e)}

    # ---------------------------------------------------------- MergeRequest

    def list_merge_requests(
        self,
        project_id_or_path: Union[int, str],
        state: str = "opened",
        search: Optional[str] = None,
        limit: int = 20,
    ) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            kwargs: Dict[str, Any] = {"state": state, "per_page": limit, "page": 1}
            if search:
                kwargs["search"] = search
            mrs = p.mergerequests.list(**kwargs)
            result = {
                "project": p.path_with_namespace,
                "returned": len(mrs),
                "merge_requests": [self._mr_brief(mr) for mr in mrs],
            }
            _record_gitlab_access(
                "list_merge_requests",
                p.path_with_namespace,
                extra_args={"state": state, "search": search},
            )
            return result
        except GitlabError as e:
            logger.error(f"GitLab MR 목록 실패: {e}")
            _record_gitlab_access(
                "list_merge_requests",
                project_id_or_path,
                extra_args={"state": state, "search": search},
                status="error",
                error_message=str(e),
            )
            return {"error": str(e)}

    def get_merge_request(
        self,
        project_id_or_path: Union[int, str],
        mr_iid: int,
    ) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            mr = p.mergerequests.get(mr_iid)
            data = self._mr_brief(mr)
            data["description"] = mr.description
            data["labels"] = mr.labels
            data["raw"] = mr.attributes
            _record_gitlab_access(
                "get_merge_request",
                p.path_with_namespace,
                extra_args={"mr_iid": mr_iid},
            )
            return data
        except GitlabError as e:
            logger.error(f"GitLab MR 조회 실패 ({mr_iid}): {e}")
            _record_gitlab_access(
                "get_merge_request",
                project_id_or_path,
                extra_args={"mr_iid": mr_iid},
                status="error",
                error_message=str(e),
            )
            return {"error": str(e)}

    def create_merge_request(
        self,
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
    ) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            data: Dict[str, Any] = {
                "source_branch": source_branch,
                "target_branch": target_branch,
                "title": f"Draft: {title}" if draft and not title.lower().startswith("draft:") else title,
            }
            if description is not None:
                data["description"] = description
            if assignee_ids:
                data["assignee_ids"] = assignee_ids
            if reviewer_ids:
                data["reviewer_ids"] = reviewer_ids
            if labels:
                data["labels"] = ",".join(labels)
            if remove_source_branch:
                data["remove_source_branch"] = True

            mr = p.mergerequests.create(data)
            return self._mr_brief(mr)
        except GitlabError as e:
            logger.error(f"GitLab MR 생성 실패: {e}")
            return {"error": str(e)}

    def update_merge_request(
        self,
        project_id_or_path: Union[int, str],
        mr_iid: int,
        fields: Dict[str, Any],
    ) -> Dict[str, Any]:
        if not self._gl:
            return {"error": "GitLab 자격 정보가 설정되지 않았습니다"}
        try:
            p = self._get_project(project_id_or_path)
            mr = p.mergerequests.get(mr_iid)
            for key, value in fields.items():
                setattr(mr, key, value)
            mr.save()
            return {
                "iid": mr.iid,
                "updated_fields": list(fields.keys()),
                "web_url": mr.web_url,
            }
        except GitlabError as e:
            logger.error(f"GitLab MR 수정 실패 ({mr_iid}): {e}")
            return {"error": str(e)}


gitlab_client = GitLabClient()

"""
GitLab 연동을 위한 MCP 도구들
"""
import logging
import requests
import urllib.parse
from typing import Dict, Any, Optional, List
from fastmcp import Context
from config import GITLAB_CONFIG

logger = logging.getLogger("GitLabTools")
logger.setLevel(logging.INFO)

def _get_request_context(custom_token: Optional[str] = None) -> tuple[dict[str, str], str]:
    """GitLab API 호출을 위한 헤더와 호스트 주소 반환"""
    host = GITLAB_CONFIG.get("host", "https://gitlab.com").rstrip('/')
    token = custom_token or GITLAB_CONFIG.get("personal_access_token", "")
    
    headers = {}
    if token:
        headers["PRIVATE-TOKEN"] = token
        
    return headers, host

def setup_gitlab_tools(mcp):
    """GitLab MCP 도구들을 등록하는 함수"""

    @mcp.tool()
    def gitlab_list_projects(search: Optional[str] = None, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        사용자가 권한을 가진 GitLab 프로젝트(리포지토리) 목록을 조회합니다.
        
        Args:
            search: 검색어 (옵션)
            token: GitLab Personal Access Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_request_context(token)
        url = f"{host}/api/v4/projects"
        
        params = {"membership": "true", "per_page": 20}
        if search:
            params["search"] = search
            
        try:
            logger.info(f"GitLab 프로젝트 목록 조회 요청 - URL: {url}, Params: {params}")
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"GitLab API 오류: {response.text}"
                }
                
            projects = response.json()
            simplified_projects = [
                {
                    "id": p.get("id"),
                    "name": p.get("name"),
                    "path_with_namespace": p.get("path_with_namespace"),
                    "web_url": p.get("web_url"),
                    "description": p.get("description"),
                    "default_branch": p.get("default_branch")
                }
                for p in projects
            ]
            
            return {
                "status": "success",
                "projects": simplified_projects,
                "total_count": len(simplified_projects)
            }
        except Exception as e:
            logger.error(f"GitLab 프로젝트 조회 실패: {e}")
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def gitlab_get_project_details(project_id: int, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        특정 GitLab 프로젝트의 상세 정보를 조회합니다.
        
        Args:
            project_id: 프로젝트 고유 ID
            token: GitLab Personal Access Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_request_context(token)
        url = f"{host}/api/v4/projects/{project_id}"
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"GitLab API 오류: {response.text}"
                }
            return {"status": "success", "project": response.json()}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def gitlab_list_merge_requests(project_id: int, state: str = "opened", token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        프로젝트 내 머지 리퀘스트(MR) 목록을 조회합니다.
        
        Args:
            project_id: 프로젝트 고유 ID
            state: MR 상태 ('opened', 'closed', 'merged', 'all')
            token: GitLab Personal Access Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_request_context(token)
        url = f"{host}/api/v4/projects/{project_id}/merge_requests"
        params = {"state": state, "per_page": 20}
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"GitLab API 오류: {response.text}"
                }
                
            mrs = response.json()
            simplified_mrs = [
                {
                    "id": m.get("id"),
                    "iid": m.get("iid"),
                    "title": m.get("title"),
                    "state": m.get("state"),
                    "source_branch": m.get("source_branch"),
                    "target_branch": m.get("target_branch"),
                    "author": m.get("author", {}).get("username"),
                    "web_url": m.get("web_url"),
                    "created_at": m.get("created_at")
                }
                for m in mrs
            ]
            return {
                "status": "success",
                "merge_requests": simplified_mrs,
                "total_count": len(simplified_mrs)
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def gitlab_create_merge_request(
        project_id: int, 
        source_branch: str, 
        target_branch: str, 
        title: str, 
        description: Optional[str] = None, 
        token: Optional[str] = None, 
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        새로운 머지 리퀘스트(MR)를 생성합니다.
        
        Args:
            project_id: 프로젝트 고유 ID
            source_branch: 변경사항이 있는 소스 브랜치
            target_branch: 머지할 대상 브랜치
            title: MR 제목
            description: MR 상세 설명 (옵션)
            token: GitLab Personal Access Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_request_context(token)
        url = f"{host}/api/v4/projects/{project_id}/merge_requests"
        
        data = {
            "source_branch": source_branch,
            "target_branch": target_branch,
            "title": title
        }
        if description:
            data["description"] = description
            
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"GitLab API 오류: {response.text}"
                }
            return {
                "status": "success",
                "message": "머지 리퀘스트가 성공적으로 생성되었습니다.",
                "merge_request": response.json()
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def gitlab_get_file_content(project_id: int, file_path: str, ref: str = "main", token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        프로젝트 내 특정 파일의 원본(Raw) 내용을 가져옵니다.
        
        Args:
            project_id: 프로젝트 고유 ID
            file_path: 파일 상대 경로 (예: src/index.js)
            ref: 브랜치 혹은 커밋 해시 (기본값: 'main')
            token: GitLab Personal Access Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_request_context(token)
        encoded_path = urllib.parse.quote_plus(file_path)
        url = f"{host}/api/v4/projects/{project_id}/repository/files/{encoded_path}/raw"
        params = {"ref": ref}
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"GitLab API 오류: {response.text}"
                }
            return {
                "status": "success",
                "file_path": file_path,
                "ref": ref,
                "content": response.text
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def gitlab_list_issues(project_id: int, state: str = "opened", token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        프로젝트 내 이슈 목록을 조회합니다.
        
        Args:
            project_id: 프로젝트 고유 ID
            state: 이슈 상태 ('opened', 'closed', 'all')
            token: GitLab Personal Access Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_request_context(token)
        url = f"{host}/api/v4/projects/{project_id}/issues"
        params = {"state": state, "per_page": 20}
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"GitLab API 오류: {response.text}"
                }
                
            issues = response.json()
            simplified_issues = [
                {
                    "id": i.get("id"),
                    "iid": i.get("iid"),
                    "title": i.get("title"),
                    "state": i.get("state"),
                    "author": i.get("author", {}).get("username"),
                    "web_url": i.get("web_url"),
                    "created_at": i.get("created_at")
                }
                for i in issues
            ]
            return {
                "status": "success",
                "issues": simplified_issues,
                "total_count": len(simplified_issues)
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def gitlab_create_issue(
        project_id: int, 
        title: str, 
        description: Optional[str] = None, 
        token: Optional[str] = None, 
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        프로젝트에 새로운 이슈를 생성합니다.
        
        Args:
            project_id: 프로젝트 고유 ID
            title: 이슈 제목
            description: 이슈 본문 설명 (옵션)
            token: GitLab Personal Access Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_request_context(token)
        url = f"{host}/api/v4/projects/{project_id}/issues"
        
        data = {"title": title}
        if description:
            data["description"] = description
            
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"GitLab API 오류: {response.text}"
                }
            return {
                "status": "success",
                "message": "이슈가 성공적으로 생성되었습니다.",
                "issue": response.json()
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

"""
Atlassian (Jira/Confluence) 연동을 위한 MCP 도구들
"""
import logging
import requests
import base64
from typing import Dict, Any, Optional, List
from fastmcp import Context
from config import ATLASSIAN_CONFIG

logger = logging.getLogger("AtlassianTools")
logger.setLevel(logging.INFO)

def _get_atlassian_context(custom_token: Optional[str] = None) -> tuple[dict[str, str], str]:
    """Atlassian API 호출을 위한 기본인증 헤더와 호스트 주소 반환"""
    host = ATLASSIAN_CONFIG.get("host", "").rstrip('/')
    email = ATLASSIAN_CONFIG.get("email", "")
    api_token = custom_token or ATLASSIAN_CONFIG.get("api_token", "")
    
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    if email and api_token:
        auth_str = f"{email}:{api_token}"
        auth_bytes = auth_str.encode('utf-8')
        auth_b64 = base64.b64encode(auth_bytes).decode('utf-8')
        headers["Authorization"] = f"Basic {auth_b64}"
        
    return headers, host

def setup_atlassian_tools(mcp):
    """Atlassian MCP 도구들을 등록하는 함수"""

    # =================================================================
    # Jira 도구들
    # =================================================================

    @mcp.tool()
    def jira_search_issues(jql: str, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        JQL(Jira Query Language)을 사용하여 Jira 이슈들을 검색합니다.
        
        Args:
            jql: Jira 검색 쿼리 (예: 'project = CMP AND status = "To Do"')
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        url = f"{host}/rest/api/2/search"
        params = {"jql": jql, "maxResults": 20}
        
        try:
            logger.info(f"Jira 이슈 검색 요청 - URL: {url}, JQL: {jql}")
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Jira API 오류: {response.text}"
                }
                
            data = response.json()
            issues = data.get("issues", [])
            simplified_issues = []
            
            for issue in issues:
                fields = issue.get("fields", {})
                simplified_issues.append({
                    "key": issue.get("key"),
                    "summary": fields.get("summary"),
                    "status": fields.get("status", {}).get("name"),
                    "issuetype": fields.get("issuetype", {}).get("name"),
                    "assignee": fields.get("assignee", {}).get("displayName") if fields.get("assignee") else None,
                    "created": fields.get("created"),
                    "updated": fields.get("updated")
                })
                
            return {
                "status": "success",
                "issues": simplified_issues,
                "total": data.get("total", 0)
            }
        except Exception as e:
            logger.error(f"Jira 이슈 검색 실패: {e}")
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def jira_get_issue(issue_key: str, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        특정 Jira 이슈의 상세 정보를 조회합니다.
        
        Args:
            issue_key: 이슈 키 (예: 'CMP-123')
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        url = f"{host}/rest/api/2/issue/{issue_key}"
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Jira API 오류: {response.text}"
                }
            return {"status": "success", "issue": response.json()}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def jira_create_issue(
        project_key: str, 
        summary: str, 
        description: Optional[str] = None, 
        issue_type: str = "Task", 
        token: Optional[str] = None, 
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Jira에 새로운 이슈를 생성합니다.
        
        Args:
            project_key: 프로젝트 키 (예: 'CMP')
            summary: 이슈 요약/제목
            description: 이슈 본문 설명 (옵션)
            issue_type: 이슈 유형 (예: 'Task', 'Bug', 'Story')
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        url = f"{host}/rest/api/2/issue"
        
        data = {
            "fields": {
                "project": {
                    "key": project_key
                },
                "summary": summary,
                "issuetype": {
                    "name": issue_type
                }
            }
        }
        if description:
            data["fields"]["description"] = description
            
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Jira API 오류: {response.text}"
                }
            return {
                "status": "success",
                "message": "Jira 이슈가 성공적으로 생성되었습니다.",
                "issue": response.json()
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def jira_update_issue_status(issue_key: str, transition_name_or_id: str, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        Jira 이슈의 상태(Workflow status)를 업데이트합니다.
        (예: 'In Progress'나 'Done' 등으로 전환)
        
        Args:
            issue_key: 이슈 키 (예: 'CMP-123')
            transition_name_or_id: 전환할 상태 이름(예: 'Done') 또는 전환 고유 ID
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        
        # 1. 사용 가능한 트랜지션(이동경로) 목록 조회
        transitions_url = f"{host}/rest/api/2/issue/{issue_key}/transitions"
        try:
            get_res = requests.get(transitions_url, headers=headers, timeout=10)
            if get_res.status_code != 200:
                return {
                    "status": "error",
                    "message": f"트랜지션 목록을 불러오지 못했습니다: {get_res.text}"
                }
                
            transitions_data = get_res.json()
            transitions = transitions_data.get("transitions", [])
            
            # 트랜지션 매칭 검색
            target_transition_id = None
            target_transition_name = None
            
            for t in transitions:
                t_id = t.get("id")
                t_name = t.get("name", "")
                if t_id == transition_name_or_id or t_name.lower() == transition_name_or_id.lower():
                    target_transition_id = t_id
                    target_transition_name = t_name
                    break
                    
            if not target_transition_id:
                available = [f"{t.get('name')} (ID: {t.get('id')})" for t in transitions]
                return {
                    "status": "error",
                    "message": f"트랜지션 '{transition_name_or_id}'을(를) 찾을 수 없습니다. "
                             f"사용 가능한 상태 전환: {', '.join(available)}"
                }
                
            # 2. 트랜지션 실행
            transition_payload = {
                "transition": {
                    "id": target_transition_id
                }
            }
            post_res = requests.post(transitions_url, headers=headers, json=transition_payload, timeout=10)
            
            if post_res.status_code not in (200, 204):
                return {
                    "status": "error",
                    "code": post_res.status_code,
                    "message": f"상태 업데이트 실패: {post_res.text}"
                }
                
            return {
                "status": "success",
                "message": f"이슈 '{issue_key}'의 상태가 '{target_transition_name}'(으)로 업데이트되었습니다."
            }
            
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def jira_add_comment(issue_key: str, body: str, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        Jira 이슈에 댓글을 작성합니다.
        
        Args:
            issue_key: 이슈 키 (예: 'CMP-123')
            body: 댓글 내용
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        url = f"{host}/rest/api/2/issue/{issue_key}/comment"
        
        data = {"body": body}
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Jira API 오류: {response.text}"
                }
            return {
                "status": "success",
                "message": "댓글이 추가되었습니다.",
                "comment": response.json()
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}


    # =================================================================
    # Confluence 도구들
    # =================================================================

    @mcp.tool()
    def confluence_search_pages(query: str, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        Confluence에서 제목 혹은 본문에 포함된 검색어로 페이지를 검색합니다.
        
        Args:
            query: 검색어 (예: 'Figma 가이드')
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        # Confluence Query Language (CQL) 사용
        cql = f"text ~ \"{query}\" AND type = \"page\""
        url = f"{host}/wiki/rest/api/content/search"
        params = {"cql": cql, "limit": 20}
        
        try:
            logger.info(f"Confluence 페이지 검색 요청 - URL: {url}, CQL: {cql}")
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Confluence API 오류: {response.text}"
                }
                
            data = response.json()
            results = data.get("results", [])
            simplified_pages = [
                {
                    "id": p.get("id"),
                    "title": p.get("title"),
                    "type": p.get("type"),
                    "status": p.get("status"),
                    "web_url": f"{host}/wiki{p.get('_links', {}).get('webui')}" if p.get("_links") else None
                }
                for p in results
            ]
            return {
                "status": "success",
                "pages": simplified_pages,
                "total": data.get("size", 0)
            }
        except Exception as e:
            logger.error(f"Confluence 검색 실패: {e}")
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def confluence_get_page(page_id: str, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        Confluence 페이지의 상세 내용(HTML 형태) 및 버전을 조회합니다.
        
        Args:
            page_id: 페이지 고유 ID (문자열)
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        url = f"{host}/wiki/rest/api/content/{page_id}"
        params = {"expand": "body.storage,version"}
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Confluence API 오류: {response.text}"
                }
                
            page_data = response.json()
            body_html = page_data.get("body", {}).get("storage", {}).get("value", "")
            
            return {
                "status": "success",
                "id": page_data.get("id"),
                "title": page_data.get("title"),
                "version": page_data.get("version", {}).get("number"),
                "content": body_html
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def confluence_create_page(
        space_key: str, 
        title: str, 
        body: str, 
        parent_id: Optional[str] = None, 
        token: Optional[str] = None, 
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Confluence 공간(Space)에 새로운 페이지를 생성합니다.
        
        Args:
            space_key: 공간 키 (예: 'DEV')
            title: 페이지 제목
            body: 페이지 본문 내용 (HTML/Storage 형식)
            parent_id: 상위 페이지 ID (옵션)
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        url = f"{host}/wiki/rest/api/content"
        
        data = {
            "type": "page",
            "title": title,
            "space": {
                "key": space_key
            },
            "body": {
                "storage": {
                    "value": body,
                    "representation": "storage"
                }
            }
        }
        
        if parent_id:
            data["ancestors"] = [{"id": parent_id}]
            
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code not in (200, 201):
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Confluence API 오류: {response.text}"
                }
            return {
                "status": "success",
                "message": "Confluence 페이지가 성공적으로 생성되었습니다.",
                "page": response.json()
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @mcp.tool()
    def confluence_update_page(
        page_id: str, 
        title: str, 
        body: str, 
        version: int, 
        token: Optional[str] = None, 
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Confluence 페이지의 내용을 업데이트합니다.
        (업데이트하려면 현재 페이지 버전보다 +1 높은 값을 지정해야 합니다.)
        
        Args:
            page_id: 페이지 고유 ID
            title: 변경할 페이지 제목
            body: 변경할 페이지 본문 내용 (HTML/Storage 형식)
            version: 새 버전 번호 (현재 버전 + 1)
            token: Atlassian API Token (없을 시 환경변수 값 사용)
            ctx: MCP 실행 컨텍스트
        """
        headers, host = _get_atlassian_context(token)
        url = f"{host}/wiki/rest/api/content/{page_id}"
        
        data = {
            "id": page_id,
            "type": "page",
            "title": title,
            "body": {
                "storage": {
                    "value": body,
                    "representation": "storage"
                }
            },
            "version": {
                "number": version
            }
        }
        
        try:
            response = requests.put(url, headers=headers, json=data, timeout=10)
            if response.status_code != 200:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "message": f"Confluence API 오류: {response.text}"
                }
            return {
                "status": "success",
                "message": "Confluence 페이지가 성공적으로 업데이트되었습니다.",
                "page": response.json()
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

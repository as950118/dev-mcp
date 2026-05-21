"""
Atlassian (Jira + Confluence) API 클라이언트
"""
import logging
from typing import Any, Dict, List, Optional, Union

from atlassian import Confluence, Jira

from config import ATLASSIAN_CONFIG

logger = logging.getLogger("AtlassianClient")


def _text_to_adf(text: str) -> Dict[str, Any]:
    """Plain text를 Jira Cloud에서 요구하는 최소 ADF 구조로 변환."""
    return {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [{"type": "text", "text": text}],
            }
        ],
    }


class AtlassianClient:
    """Jira + Confluence Cloud REST API 래퍼."""

    def __init__(self):
        self.url = ATLASSIAN_CONFIG.get("url")
        self.username = ATLASSIAN_CONFIG.get("username")
        self.api_token = ATLASSIAN_CONFIG.get("api_token")
        self.confluence_url = ATLASSIAN_CONFIG.get("confluence_url")

        if not all([self.url, self.username, self.api_token]):
            logger.warning(
                "Atlassian 자격 정보가 설정되지 않았습니다. "
                "ATLASSIAN_URL, ATLASSIAN_USERNAME, ATLASSIAN_API_TOKEN 환경변수를 설정해주세요."
            )
            self._jira: Optional[Jira] = None
            self._confluence: Optional[Confluence] = None
            return

        self._jira = Jira(
            url=self.url,
            username=self.username,
            password=self.api_token,
            cloud=True,
        )
        self._confluence = Confluence(
            url=self.confluence_url,
            username=self.username,
            password=self.api_token,
            cloud=True,
        )
        logger.info(f"AtlassianClient 초기화 완료: {self.url}")

    # ---------------------------------------------------------------- Jira

    def jira_search_issues(
        self,
        jql: str,
        limit: int = 20,
        fields: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        if not self._jira:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            field_str = ",".join(fields) if fields else "summary,status,assignee,priority,issuetype,updated"
            result = self._jira.jql(jql, limit=limit, fields=field_str)
            issues = [
                {
                    "key": it.get("key"),
                    "summary": it.get("fields", {}).get("summary"),
                    "status": (it.get("fields", {}).get("status") or {}).get("name"),
                    "assignee": ((it.get("fields", {}).get("assignee") or {}) or {}).get("displayName"),
                    "issuetype": (it.get("fields", {}).get("issuetype") or {}).get("name"),
                    "updated": it.get("fields", {}).get("updated"),
                    "url": f"{self.url.rstrip('/')}/browse/{it.get('key')}",
                }
                for it in result.get("issues", [])
            ]
            return {
                "total": result.get("total", 0),
                "returned": len(issues),
                "issues": issues,
            }
        except Exception as e:
            logger.error(f"Jira 검색 실패: {e}")
            return {"error": str(e)}

    def jira_get_issue(self, issue_key: str) -> Dict[str, Any]:
        if not self._jira:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            issue = self._jira.issue(issue_key)
            fields = issue.get("fields", {}) or {}
            return {
                "key": issue.get("key"),
                "summary": fields.get("summary"),
                "description": fields.get("description"),
                "status": (fields.get("status") or {}).get("name"),
                "assignee": (fields.get("assignee") or {}).get("displayName"),
                "reporter": (fields.get("reporter") or {}).get("displayName"),
                "priority": (fields.get("priority") or {}).get("name"),
                "issuetype": (fields.get("issuetype") or {}).get("name"),
                "labels": fields.get("labels") or [],
                "created": fields.get("created"),
                "updated": fields.get("updated"),
                "url": f"{self.url.rstrip('/')}/browse/{issue.get('key')}",
                "raw": issue,
            }
        except Exception as e:
            logger.error(f"Jira 이슈 조회 실패 ({issue_key}): {e}")
            return {"error": str(e)}

    def jira_create_issue(
        self,
        project_key: str,
        summary: str,
        description: Optional[Union[str, Dict[str, Any]]] = None,
        issue_type: str = "Task",
        assignee_account_id: Optional[str] = None,
        labels: Optional[List[str]] = None,
        priority: Optional[str] = None,
        extra_fields: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not self._jira:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            fields: Dict[str, Any] = {
                "project": {"key": project_key},
                "summary": summary,
                "issuetype": {"name": issue_type},
            }
            if description is not None:
                fields["description"] = (
                    _text_to_adf(description) if isinstance(description, str) else description
                )
            if assignee_account_id:
                fields["assignee"] = {"accountId": assignee_account_id}
            if labels:
                fields["labels"] = labels
            if priority:
                fields["priority"] = {"name": priority}
            if extra_fields:
                fields.update(extra_fields)

            created = self._jira.create_issue(fields=fields)
            key = created.get("key")
            return {
                "key": key,
                "id": created.get("id"),
                "url": f"{self.url.rstrip('/')}/browse/{key}" if key else None,
                "raw": created,
            }
        except Exception as e:
            logger.error(f"Jira 이슈 생성 실패: {e}")
            return {"error": str(e)}

    def jira_update_issue(
        self,
        issue_key: str,
        fields: Dict[str, Any],
    ) -> Dict[str, Any]:
        if not self._jira:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            # description이 plain text면 ADF로 변환
            if "description" in fields and isinstance(fields["description"], str):
                fields = {**fields, "description": _text_to_adf(fields["description"])}
            self._jira.update_issue_field(issue_key, fields)
            return {
                "key": issue_key,
                "updated_fields": list(fields.keys()),
                "url": f"{self.url.rstrip('/')}/browse/{issue_key}",
            }
        except Exception as e:
            logger.error(f"Jira 이슈 수정 실패 ({issue_key}): {e}")
            return {"error": str(e)}

    # ---------------------------------------------------------- Confluence

    def confluence_search_pages(self, cql: str, limit: int = 20) -> Dict[str, Any]:
        if not self._confluence:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            result = self._confluence.cql(cql, limit=limit)
            pages: List[Dict[str, Any]] = []
            for it in result.get("results", []):
                content = it.get("content") or {}
                pages.append(
                    {
                        "id": content.get("id"),
                        "title": content.get("title") or it.get("title"),
                        "type": content.get("type") or it.get("entityType"),
                        "space": ((content.get("space") or {}).get("key")) or None,
                        "url": (it.get("url") or "") if not content.get("id")
                            else f"{self.confluence_url.rstrip('/')}/pages/viewpage.action?pageId={content.get('id')}",
                        "excerpt": it.get("excerpt"),
                    }
                )
            return {
                "total": result.get("size", len(pages)),
                "returned": len(pages),
                "results": pages,
            }
        except Exception as e:
            logger.error(f"Confluence 검색 실패: {e}")
            return {"error": str(e)}

    def confluence_get_page(
        self,
        page_id: str,
        expand: str = "body.storage,version,space",
    ) -> Dict[str, Any]:
        if not self._confluence:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            page = self._confluence.get_page_by_id(page_id, expand=expand)
            return {
                "id": page.get("id"),
                "title": page.get("title"),
                "type": page.get("type"),
                "space": (page.get("space") or {}).get("key"),
                "version": (page.get("version") or {}).get("number"),
                "body": ((page.get("body") or {}).get("storage") or {}).get("value"),
                "url": f"{self.confluence_url.rstrip('/')}/pages/viewpage.action?pageId={page.get('id')}",
                "raw": page,
            }
        except Exception as e:
            logger.error(f"Confluence 페이지 조회 실패 ({page_id}): {e}")
            return {"error": str(e)}

    def confluence_create_page(
        self,
        space: str,
        title: str,
        body: str,
        parent_id: Optional[str] = None,
        representation: str = "storage",
    ) -> Dict[str, Any]:
        if not self._confluence:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            page = self._confluence.create_page(
                space=space,
                title=title,
                body=body,
                parent_id=parent_id,
                representation=representation,
            )
            return {
                "id": page.get("id"),
                "title": page.get("title"),
                "space": (page.get("space") or {}).get("key"),
                "url": f"{self.confluence_url.rstrip('/')}/pages/viewpage.action?pageId={page.get('id')}",
                "raw": page,
            }
        except Exception as e:
            logger.error(f"Confluence 페이지 생성 실패: {e}")
            return {"error": str(e)}

    def confluence_update_page(
        self,
        page_id: str,
        title: str,
        body: str,
        representation: str = "storage",
        minor_edit: bool = False,
    ) -> Dict[str, Any]:
        if not self._confluence:
            return {"error": "Atlassian 자격 정보가 설정되지 않았습니다"}
        try:
            page = self._confluence.update_page(
                page_id=page_id,
                title=title,
                body=body,
                representation=representation,
                minor_edit=minor_edit,
            )
            return {
                "id": page.get("id"),
                "title": page.get("title"),
                "version": (page.get("version") or {}).get("number"),
                "url": f"{self.confluence_url.rstrip('/')}/pages/viewpage.action?pageId={page.get('id')}",
                "raw": page,
            }
        except Exception as e:
            logger.error(f"Confluence 페이지 수정 실패 ({page_id}): {e}")
            return {"error": str(e)}


atlassian_client = AtlassianClient()

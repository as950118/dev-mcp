"""
docs-portal 스펙 워크플로우 API 클라이언트 (ARCH-0004)

MCP 도구와 CLI가 공유하는 얇은 클라이언트다. 상태 전이 판단은 서버가 하므로 여기에는 없다.
"""
import os
from typing import Any, Dict, List, Optional

import requests

DEFAULT_URL = "http://localhost:8080"
TIMEOUT = 30

_ERROR_PREFIX = {
    400: "요청이 올바르지 않습니다",
    401: "로그인에 실패했거나 세션이 만료되었습니다",
    403: "이 작업을 수행할 권한(역할)이 없습니다. 작업에 맞는 계정(PLANNER, 해당 영역의 BACKEND/FRONTEND/DATA, 구현 승인은 REVIEWER)으로 로그인해야 합니다",
    404: "문서를 찾을 수 없습니다",
    409: "현재 문서 상태에서는 수행할 수 없습니다",
    422: "PRD 형식이 OpenSpec 내보내기 조건에 맞지 않습니다",
}


class PortalError(Exception):
    """사용자에게 그대로 보여줄 수 있는 한국어 메시지를 담는다."""

    def __init__(self, message: str, status: Optional[int] = None):
        super().__init__(message)
        self.status = status


class DocsPortalClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        session: Optional[requests.Session] = None,
        token: Optional[str] = None,
    ):
        self.base_url = (base_url or os.getenv("DOCS_PORTAL_URL") or DEFAULT_URL).rstrip("/")
        self.username = username or os.getenv("DOCS_PORTAL_USER")
        self.password = password or os.getenv("DOCS_PORTAL_PASSWORD")
        self._http = session or requests.Session()
        self._token: Optional[str] = None
        self._request_token = token

    def get_template(self) -> Dict[str, Any]:
        return self._call("GET", "/api/v1/specs/templates/prd")

    def create(self, title: str, body: str) -> Dict[str, Any]:
        return self._call("POST", "/api/v1/specs", json={"title": title, "body": body})

    def update(self, spec_id: str, body: str, title: Optional[str] = None) -> Dict[str, Any]:
        payload: Dict[str, Any] = {"body": body}
        if title is not None:
            payload["title"] = title
        return self._call("PUT", f"/api/v1/specs/{spec_id}", json=payload)

    def approve(self, spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/approve", json={"comment": comment})

    def list(
        self,
        kind: Optional[str] = None,
        status: Optional[str] = None,
        prd_id: Optional[str] = None,
        all_versions: bool = False,
    ) -> Any:
        params = {k: v for k, v in {"kind": kind, "status": status, "prdId": prd_id}.items() if v}
        if all_versions:
            params["allVersions"] = "true"
        return self._call("GET", "/api/v1/specs", params=params)

    def create_prd_version(self, prd_id: str) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{prd_id}/new-version", json={})

    def acknowledge_prd_change(self, spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/acknowledge-prd-change", json={"comment": comment})

    def reopen(self, spec_id: str, comment: str) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/reopen", json={"comment": comment})

    def acknowledge_sibling_change(self, spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/acknowledge-sibling-change", json={"comment": comment})

    def export_openspec(self, prd_id: str) -> Dict[str, Any]:
        return self._call("GET", f"/api/v1/specs/{prd_id}/export/openspec")

    def set_tech_areas(self, prd_id: str, areas: List[str]) -> Dict[str, Any]:
        return self._call("PUT", f"/api/v1/specs/{prd_id}/tech-areas", json={"areas": areas})

    def get_tech_template(self, area: str) -> Dict[str, Any]:
        return self._call("GET", f"/api/v1/specs/templates/tech/{area}")

    def create_tech_doc(self, prd_id: str, area: str, title: str, body: str) -> Dict[str, Any]:
        return self._call(
            "POST", f"/api/v1/specs/{prd_id}/tech-docs", json={"area": area, "title": title, "body": body}
        )

    def list_tech_docs(self, prd_id: str) -> Any:
        return self._call("GET", f"/api/v1/specs/{prd_id}/tech-docs")

    def submit(self, spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/submit", json={"comment": comment})

    def request_changes(self, spec_id: str, comment: str) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/request-changes", json={"comment": comment})

    def add_comment(self, spec_id: str, comment: str) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/comments", json={"comment": comment})

    def start_implementation(self, spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/start-implementation", json={"comment": comment})

    def link_pr(self, spec_id: str, url: str) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/pr-links", json={"url": url})

    def unlink_pr(self, spec_id: str, url: str) -> Dict[str, Any]:
        return self._call("DELETE", f"/api/v1/specs/{spec_id}/pr-links", params={"url": url})

    def submit_implementation(self, spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/submit-implementation", json={"comment": comment})

    def approve_implementation(self, spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        return self._call("POST", f"/api/v1/specs/{spec_id}/approve-implementation", json={"comment": comment})

    def request_implementation_changes(self, spec_id: str, comment: str) -> Dict[str, Any]:
        return self._call(
            "POST", f"/api/v1/specs/{spec_id}/request-implementation-changes", json={"comment": comment}
        )

    def put_standard_document(
        self, form: Dict[str, str], file_name: str, file_bytes: bytes, content_type: str = "text/markdown"
    ) -> Dict[str, Any]:
        """표준문서 등록·갱신 (같은 sourceKey 는 upsert). 등록자/수정자는 토큰의 사용자로 기록된다."""
        return self._call(
            "PUT", "/api/v1/docs/standard", data=form, files={"file": (file_name, file_bytes, content_type)}
        )

    def standard_document_history(self, source_key: str) -> Dict[str, Any]:
        return self._call("GET", "/api/v1/docs/standard/history", params={"sourceKey": source_key})

    def get(self, spec_id: str) -> Dict[str, Any]:
        return self._call("GET", f"/api/v1/specs/{spec_id}")

    def _login(self) -> str:
        if not self.username or not self.password:
            raise PortalError(
                "docs-portal 인증 정보가 없습니다. MCP 클라이언트 설정에 'Authorization: Bearer <포털 토큰>' 헤더를 넣거나 "
                "DOCS_PORTAL_USER, DOCS_PORTAL_PASSWORD 환경변수를 설정하세요.",
                401,
            )
        body = self._send(
            "POST",
            "/api/v1/auth/login",
            json={"username": self.username, "password": self.password, "rememberMe": False},
        )
        token = (body or {}).get("token")
        if not token:
            raise PortalError("로그인 응답에 토큰이 없습니다.")
        self._token = token
        return token

    def _call(self, method: str, path: str, **kwargs) -> Any:
        # 요청자가 준 토큰이 거부되면 환경변수 계정으로 바꿔 시도하지 않는다. 다른 사람으로 행동하게 되기 때문이다
        if self._request_token:
            return self._send(method, path, token=self._request_token, **kwargs)
        token = self._token or self._login()
        try:
            return self._send(method, path, token=token, **kwargs)
        except PortalError as e:
            if e.status != 401:
                raise
        # 캐시한 토큰이 만료됐을 수 있으니 한 번만 다시 로그인한다
        return self._send(method, path, token=self._login(), **kwargs)

    def _send(self, method: str, path: str, token: Optional[str] = None, **kwargs) -> Any:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            r = self._http.request(
                method, self.base_url + path, headers=headers, timeout=TIMEOUT, **kwargs
            )
        except requests.RequestException as e:
            raise PortalError(f"docs-portal({self.base_url})에 연결할 수 없습니다: {e}")
        try:
            envelope = r.json()
        except ValueError:
            envelope = {}
        # 로그인 API는 실패해도 HTTP 200에 본문 status만 401로 준다
        body_status = envelope.get("status") if isinstance(envelope, dict) else None
        status = body_status if isinstance(body_status, int) and body_status >= 400 else r.status_code
        if status >= 400:
            raise PortalError(self._message(status, envelope), status)
        return envelope.get("data")

    @staticmethod
    def _message(status: int, envelope: Any) -> str:
        detail = envelope.get("errorMessage") if isinstance(envelope, dict) else None
        prefix = _ERROR_PREFIX.get(status, f"docs-portal 오류(HTTP {status})")
        if not detail:
            return prefix
        return detail if prefix in detail else f"{prefix}: {detail}"

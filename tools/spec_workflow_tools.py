"""
스펙 워크플로우 MCP 도구 — docs-portal의 PRD 양식·저장·승인 API(ARCH-0004)를 부른다

흐름: get_prd_template → 기획자와 대화로 모든 섹션 채움 → create_prd → update_prd 반복 → 기획자 명시 승인 후 approve_prd
"""
import logging
from typing import Any, Dict, Optional

from clients.docs_portal_client import DocsPortalClient, PortalError

logger = logging.getLogger(__name__)


def setup_spec_workflow_tools(mcp):
    client = DocsPortalClient()

    def run(fn, *args, **kwargs) -> Dict[str, Any]:
        try:
            return {"status": "success", "data": fn(*args, **kwargs)}
        except PortalError as e:
            logger.error(f"스펙 API 실패: {e}")
            return {"status": "error", "http_status": e.status, "message": str(e)}

    @mcp.tool()
    def get_prd_template() -> Dict[str, Any]:
        """
        PRD(제품 요구사항 문서) 양식(markdown)을 가져온다. PRD 작성의 첫 단계로 항상 먼저 호출한다.
        양식의 모든 섹션을 기획자와의 대화로 채운 뒤 create_prd로 저장한다. 빈 섹션을 추측으로 채우지 말고 기획자에게 물어본다.
        """
        return run(client.get_template)

    @mcp.tool()
    def create_prd(title: str, body: str) -> Dict[str, Any]:
        """
        PRD를 DRAFT 상태로 저장한다. 기획자(PLANNER) 계정만 가능하다.
        get_prd_template의 양식을 따라 모든 섹션을 기획자와 합의한 내용으로 채운 body(markdown)를 넘긴다.
        반환된 id로 이후 update_prd, approve_prd를 호출한다. 이 도구는 승인하지 않는다.

        Args:
            title: PRD 제목
            body: 양식을 채운 markdown 본문
        """
        return run(client.create, title, body)

    @mcp.tool()
    def update_prd(spec_id: str, body: str, title: Optional[str] = None) -> Dict[str, Any]:
        """
        DRAFT 상태 PRD의 본문(과 제목)을 통째로 교체한다. 기획자의 피드백을 반영할 때마다 반복 호출한다.
        body는 변경 부분만이 아니라 문서 전체여야 한다. 승인된 PRD는 수정할 수 없고 409 오류가 반환된다.

        Args:
            spec_id: create_prd가 반환한 문서 id
            body: 수정된 전체 markdown 본문
            title: 제목 변경 시에만 (선택)
        """
        return run(client.update, spec_id, body, title)

    @mcp.tool()
    def approve_prd(spec_id: str, comment: Optional[str] = None) -> Dict[str, Any]:
        """
        PRD를 승인(DRAFT → PRD_APPROVED)하고 본문을 잠근다. 되돌릴 수 없다.
        기획자가 최종본을 확인하고 승인하겠다고 명시적으로 말한 뒤에만 호출한다. 기획자 확인 없이 스스로 호출하지 않는다.
        이미 승인된 문서에 다시 호출해도 성공으로 응답한다.

        Args:
            spec_id: 문서 id
            comment: 승인 코멘트 (선택)
        """
        return run(client.approve, spec_id, comment)

    @mcp.tool()
    def list_specs(kind: Optional[str] = None, status: Optional[str] = None) -> Dict[str, Any]:
        """
        스펙 문서 목록을 조회한다. 기존 PRD와 중복되는지 확인하거나 id를 찾을 때 사용한다.

        Args:
            kind: PRD (선택, 1단계는 PRD만 있다)
            status: DRAFT | PRD_APPROVED (선택)
        """
        return run(client.list, kind, status)

    @mcp.tool()
    def get_spec(spec_id: str) -> Dict[str, Any]:
        """
        스펙 문서 한 건의 본문, 상태, 버전, 변경 이력을 조회한다. 수정 전에 최신 본문을 읽을 때 사용한다.

        Args:
            spec_id: 문서 id
        """
        return run(client.get, spec_id)

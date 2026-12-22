"""
스펙 워크플로우 MCP 도구 — docs-portal의 PRD 양식·저장·승인 API(ARCH-0004)를 부른다

PRD 흐름: get_prd_template → 기획자와 대화로 모든 섹션 채움 → create_prd → update_prd 반복 → 기획자 명시 승인 후 approve_prd
기술문서 흐름: set_tech_areas → (영역마다) get_tech_template, get_spec(PRD) → create_tech_doc → update_spec 반복 → submit_tech_doc
→ 영역 담당자가 명시 결정한 뒤 approve_tech_doc 또는 request_tech_doc_changes → 모든 영역 승인 시 PRD가 SPEC_APPROVED
구현 흐름: PRD SPEC_APPROVED 후 start_implementation → 구현, PR 생성 → link_pr(잘못 붙이면 unlink_pr) → submit_implementation
→ REVIEWER가 명시 결정한 뒤 approve_implementation 또는 request_implementation_changes → 모든 영역 구현 완료 시 PRD가 IMPLEMENTED
내보내기: 승인된 PRD(PRD_APPROVED 이후)는 export_prd_openspec으로 OpenSpec change 폴더 파일을 읽어 저장소에 쓴다(읽기 전용)
승인 후 변경: create_prd_version → update_prd 반복 → 기획자 명시 승인 후 approve_prd(새 버전) → 구현 전 기술문서는 재검토,
구현 단계 기술문서는 prdChanged 표시 → 영역 담당자가 영향 확인 뒤 acknowledge_prd_change
"""
import logging
from typing import Annotated, Any, Callable, Dict, List, Literal, Optional

from fastmcp.server.dependencies import get_http_headers
from pydantic import Field

from clients.docs_portal_client import DocsPortalClient, PortalError

logger = logging.getLogger(__name__)

Area = Literal["BE", "FE", "DATA"]


def request_token() -> Optional[str]:
    """HTTP 요청의 Authorization 헤더에서 포털 토큰을 꺼낸다. stdio처럼 헤더가 없으면 None."""
    header = get_http_headers().get("authorization")
    if header is None:
        return None
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise PortalError("Authorization 헤더는 'Bearer <docs-portal 토큰>' 형식이어야 합니다.", 401)
    return token.strip()


def setup_spec_workflow_tools(mcp):
    env_client = DocsPortalClient()

    def run(call: Callable[[DocsPortalClient], Any]) -> Dict[str, Any]:
        try:
            token = request_token()
            return {"status": "success", "data": call(DocsPortalClient(token=token) if token else env_client)}
        except PortalError as e:
            logger.error(f"스펙 API 실패: {e}")
            return {"status": "error", "http_status": e.status, "message": str(e)}

    @mcp.tool()
    def get_prd_template() -> Dict[str, Any]:
        """
        PRD(제품 요구사항 문서) 양식(markdown)을 가져온다. PRD 작성의 첫 단계로 항상 먼저 호출한다.
        양식의 모든 섹션을 기획자와의 대화로 채운 뒤 create_prd로 저장한다. 빈 섹션을 추측으로 채우지 말고 기획자에게 물어본다.
        """
        return run(lambda c: c.get_template())

    @mcp.tool()
    def create_prd(
        title: Annotated[str, Field(description="PRD 제목")],
        body: Annotated[str, Field(description="양식을 채운 markdown 본문")],
    ) -> Dict[str, Any]:
        """
        PRD를 DRAFT 상태로 저장한다. 기획자(PLANNER) 계정만 가능하다.
        get_prd_template의 양식을 따라 모든 섹션을 기획자와 합의한 내용으로 채운 body(markdown)를 넘긴다.
        반환된 id로 이후 update_prd, approve_prd를 호출한다. 이 도구는 승인하지 않는다.
        """
        return run(lambda c: c.create(title, body))

    @mcp.tool()
    def update_prd(
        spec_id: Annotated[str, Field(description="create_prd가 반환한 문서 id (기술문서 id도 가능)")],
        body: Annotated[str, Field(description="수정된 전체 markdown 본문")],
        title: Annotated[Optional[str], Field(description="제목 변경 시에만 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        DRAFT 상태 PRD의 본문(과 제목)을 통째로 교체한다. 기획자의 피드백을 반영할 때마다 반복 호출한다.
        body는 변경 부분만이 아니라 문서 전체여야 한다. 승인된 PRD는 수정할 수 없고 409 오류가 반환된다.
        기술문서(DRAFT 또는 CHANGES_REQUESTED)에도 같은 동작이다. update_spec과 동일하다.
        """
        return run(lambda c: c.update(spec_id, body, title))

    @mcp.tool()
    def approve_prd(
        spec_id: Annotated[str, Field(description="문서 id")],
        comment: Annotated[Optional[str], Field(description="승인 코멘트 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        PRD를 승인(DRAFT → PRD_APPROVED)하고 본문을 잠근다. 되돌릴 수 없다.
        기획자가 최종본을 확인하고 승인하겠다고 명시적으로 말한 뒤에만 호출한다. 기획자 확인 없이 스스로 호출하지 않는다.
        이미 승인된 문서에 다시 호출해도 성공으로 응답한다.
        create_prd_version으로 만든 새 버전을 승인하면 직전 버전은 SUPERSEDED(읽기 전용)가 되고 기술문서가 새 버전으로 옮겨진다.
        이때 APPROVED 기술문서는 IN_REVIEW로 돌아가 재승인이 필요하고, 구현 단계 기술문서는 상태 그대로 prdChanged 표시만 받는다.
        """
        return run(lambda c: c.approve(spec_id, comment))

    @mcp.tool()
    def list_specs(
        kind: Annotated[Optional[str], Field(description="PRD | TECH_BE | TECH_FE | TECH_DATA (선택)")] = None,
        status: Annotated[Optional[str], Field(description="PRD는 DRAFT | PRD_APPROVED | SPEC_APPROVED | IMPLEMENTED | SUPERSEDED, 기술문서는 DRAFT | IN_REVIEW | CHANGES_REQUESTED | APPROVED | IN_IMPLEMENTATION | IMPL_IN_REVIEW | IMPLEMENTED (선택)")] = None,
        prd_id: Annotated[Optional[str], Field(description="이 PRD에 딸린 문서만 (선택)")] = None,
        all_versions: Annotated[bool, Field(description="true면 다음 버전으로 대체된 이전 PRD 버전도 포함. 기본은 최신 버전만")] = False,
    ) -> Dict[str, Any]:
        """
        스펙 문서 목록을 조회한다. 기존 PRD와 중복되는지 확인하거나 id를 찾을 때 사용한다.
        기본은 최신 버전만 나온다(revision이 버전 번호). 기술문서의 prdChanged가 true면 부모 PRD가 새 버전으로 바뀐 뒤 아직 재승인이나 영향 확인을 하지 않은 것이다.
        """
        return run(lambda c: c.list(kind, status, prd_id, all_versions))

    @mcp.tool()
    def get_spec(
        spec_id: Annotated[str, Field(description="문서 id (PRD 또는 기술문서)")],
    ) -> Dict[str, Any]:
        """
        스펙 문서 한 건의 kind, status, prdId, techAreas, prLinks(연결된 PR URL, 연결자, 시각), 본문, 버전, 변경 이력을 조회한다. 수정 전에 최신 본문을 읽을 때 사용한다.
        기술문서를 쓰기 전에 승인된 PRD 본문을 읽을 때, 그리고 모든 영역 승인 후 PRD가 SPEC_APPROVED가, 모든 영역 구현 승인 후 IMPLEMENTED가 됐는지 확인할 때도 쓴다.
        """
        return run(lambda c: c.get(spec_id))

    @mcp.tool()
    def update_spec(
        spec_id: Annotated[str, Field(description="문서 id")],
        body: Annotated[str, Field(description="수정된 전체 markdown 본문")],
        title: Annotated[Optional[str], Field(description="제목 변경 시에만 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        PRD 또는 기술문서의 본문(과 제목)을 통째로 교체한다. update_prd와 같은 동작이며 기술문서에 쓰기 자연스러운 이름이다.
        기술문서는 DRAFT 또는 CHANGES_REQUESTED에서만 수정할 수 있고 결과는 항상 DRAFT다. 검토 중(IN_REVIEW)이나 승인된 문서는 409다.
        검토자가 변경을 요청했으면 get_spec으로 이력의 코멘트를 읽고 반영한 전체 본문을 넘긴 뒤 다시 submit_tech_doc을 호출한다.
        """
        return run(lambda c: c.update(spec_id, body, title))

    @mcp.tool()
    def create_prd_version(
        prd_id: Annotated[str, Field(description="승인된(PRD_APPROVED, SPEC_APPROVED, IMPLEMENTED) PRD의 id")],
    ) -> Dict[str, Any]:
        """
        승인된 PRD를 고쳐야 할 때 현재 본문으로 새 버전(revision + 1)을 DRAFT로 만든다. 기획자(PLANNER) 계정만 가능하다.
        기획자가 승인된 PRD를 바꾸겠다고 명시한 뒤에만 호출한다. 이미 작성 중인 새 버전이 있으면 새로 만들지 않고 그 초안을 돌려준다.
        새 버전이 승인되기 전까지는 기존 버전이 유효하고 구현도 그대로 진행된다. 반환된 id로 update_prd를 반복한 뒤,
        기획자가 승인하면 approve_prd(새 버전 id)를 호출한다. DRAFT나 이미 대체된(SUPERSEDED) 버전에서는 409다.
        """
        return run(lambda c: c.create_prd_version(prd_id))

    @mcp.tool()
    def set_tech_areas(
        prd_id: Annotated[str, Field(description="PRD_APPROVED 상태 PRD의 id")],
        areas: Annotated[List[Area], Field(description="예: [\"BE\", \"FE\"]")],
    ) -> Dict[str, Any]:
        """
        기술문서 단계의 시작. PRD가 PRD_APPROVED가 된 뒤 기획자(PLANNER)에게 어떤 영역(BE, FE, DATA)의 기술문서가 필요한지 물어보고,
        답을 이 도구로 선언한다. 추측으로 영역을 정하지 않는다. 최소 1개, 대소문자 무시, 다른 값은 400이다.
        PRD는 선언된 영역이 전부 승인되면 자동으로 SPEC_APPROVED가 된다(승인 도구를 따로 부르지 않는다).
        SPEC_APPROVED 전에는 다시 호출해 영역을 바꿀 수 있다. 기획자 계정만 가능하다.
        응답의 status가 SPEC_APPROVED이면 이미 집계가 끝난 것이다.
        """
        return run(lambda c: c.set_tech_areas(prd_id, areas))

    @mcp.tool()
    def get_tech_template(
        area: Annotated[Area, Field(description="BE | FE | DATA")],
    ) -> Dict[str, Any]:
        """
        영역별 기술문서 양식(markdown)을 가져온다. 선언된 영역마다 기술문서를 쓰기 전에 먼저 호출한다.
        그다음 get_spec으로 승인된 PRD 본문을 읽고, PRD 내용에서 도출한 내용으로 양식의 모든 섹션을 채운다.
        PRD에 없는 요구사항은 지어내지 말고 담당자에게 묻는다.
        """
        return run(lambda c: c.get_tech_template(area))

    @mcp.tool()
    def create_tech_doc(
        prd_id: Annotated[str, Field(description="부모 PRD id")],
        area: Annotated[Area, Field(description="BE | FE | DATA")],
        title: Annotated[str, Field(description="기술문서 제목")],
        body: Annotated[str, Field(description="get_tech_template 양식을 PRD로 채운 markdown 본문")],
    ) -> Dict[str, Any]:
        """
        한 영역의 기술문서를 DRAFT로 저장한다. 같은 영역 문서는 PRD당 하나이고, 승인된 PRD에 set_tech_areas로 선언된 영역만 가능하다
        (아니면 409, 사유가 메시지에 나온다). 기획자나 해당 영역 담당 역할 계정으로 로그인해야 한다.
        이 AI는 로그인한 사용자의 권한으로 동작한다. 영역 담당자 계정이 아니면 그 담당자의 검토를 대신할 수 없다.
        반환된 id로 update_spec(또는 update_prd)을 반복하고, 작성자와 합의가 끝나면 submit_tech_doc을 호출한다.
        """
        return run(lambda c: c.create_tech_doc(prd_id, area, title, body))

    @mcp.tool()
    def list_tech_docs(
        prd_id: Annotated[str, Field(description="부모 PRD id")],
    ) -> Dict[str, Any]:
        """
        PRD에 딸린 기술문서 목록(영역, 상태, id)을 생성 순서로 조회한다. 어떤 영역이 아직 안 쓰였거나 검토 대기 중인지 확인할 때 쓴다.
        PRD 자체가 SPEC_APPROVED인지는 get_spec(prd_id)의 status로 확인한다.
        """
        return run(lambda c: c.list_tech_docs(prd_id))

    @mcp.tool()
    def submit_tech_doc(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        comment: Annotated[Optional[str], Field(description="제출 코멘트 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        기술문서를 검토에 제출한다(DRAFT → IN_REVIEW). 작성자가 최종본이라고 확인한 뒤에만 호출한다.
        제출하면 본문이 잠기고 영역 담당자가 검토한다. 같은 상태에서 다시 호출해도 성공이다.
        CHANGES_REQUESTED 문서는 update_spec으로 고치면 DRAFT가 되므로 그 뒤에 다시 제출한다.
        """
        return run(lambda c: c.submit(spec_id, comment))

    @mcp.tool()
    def approve_tech_doc(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        comment: Annotated[Optional[str], Field(description="승인 코멘트 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        기술문서를 검토 승인한다(IN_REVIEW → APPROVED, 본문 잠금). 해당 영역 역할(BE=BACKEND, FE=FRONTEND, DATA=DATA)을 가진
        담당자의 계정만 가능하다(다른 역할은 403). 담당자가 내용을 검토하고 승인하겠다고 명시적으로 말한 뒤에만 호출한다.
        AI가 스스로 승인을 결정하지 않는다. 마지막 영역까지 승인되면 PRD가 자동으로 SPEC_APPROVED가 되며,
        get_spec(PRD id)의 status로 확인한다. 이미 승인된 문서에 다시 호출해도 성공이다. approve_prd와 같은 API다.
        """
        return run(lambda c: c.approve(spec_id, comment))

    @mcp.tool()
    def request_tech_doc_changes(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        comment: Annotated[str, Field(description="변경이 필요한 구체적 사유 (필수)")],
    ) -> Dict[str, Any]:
        """
        검토 중인 기술문서에 변경을 요청한다(IN_REVIEW → CHANGES_REQUESTED). 영역 담당 역할 계정만 가능하다.
        담당자가 변경이 필요하다고 명시적으로 결정하고 사유를 말한 뒤에만 호출한다. 코멘트는 필수이며 비면 400이다.
        작성자는 get_spec의 이력에서 이 코멘트를 읽고 update_spec으로 고친 뒤 submit_tech_doc으로 다시 제출한다.
        """
        return run(lambda c: c.request_changes(spec_id, comment))

    @mcp.tool()
    def add_spec_comment(
        spec_id: Annotated[str, Field(description="PRD 또는 기술문서 id")],
        comment: Annotated[str, Field(description="남길 코멘트 (필수, 비어 있으면 400)")],
    ) -> Dict[str, Any]:
        """
        상태를 바꾸지 않고 PRD·기술문서에 코멘트를 남긴다. 구현 중 발견한 문제, 스펙 모호함, 질문을 기록할 때 사용한다.
        참여 역할 계정만 가능하다(아니면 403). 대체된(SUPERSEDED) PRD에는 409다. 코멘트는 get_spec 이력에 COMMENT로 남는다.
        스펙 자체를 바꿔야 하면 코멘트가 아니라 PRD는 create_prd_version, 리뷰 중 기술문서는 request_tech_doc_changes를 쓴다.
        """
        return run(lambda c: c.add_comment(spec_id, comment))

    @mcp.tool()
    def start_implementation(
        spec_id: Annotated[str, Field(description="승인된 기술문서 id")],
        comment: Annotated[Optional[str], Field(description="시작 코멘트 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        구현 단계의 시작(APPROVED → IN_IMPLEMENTATION). 부모 PRD가 SPEC_APPROVED일 때만 가능하고, 아니면 409다.
        해당 영역 담당 역할 계정(BE=BACKEND, FE=FRONTEND, DATA=DATA)만 호출한다.
        시작한 뒤에는 승인된 기술문서(get_spec)대로 구현하고, PR을 연 다음 link_pr로 그 URL을 연결하고 submit_implementation으로 제출한다.
        이미 IN_IMPLEMENTATION이면 다시 호출해도 성공이다.
        """
        return run(lambda c: c.start_implementation(spec_id, comment))

    @mcp.tool()
    def link_pr(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        url: Annotated[str, Field(description="PR URL (예: https://github.com/org/repo/pull/12)")],
    ) -> Dict[str, Any]:
        """
        IN_IMPLEMENTATION 상태 기술문서에 구현 PR의 URL을 연결한다. 영역 담당 역할 계정만 가능하다.
        http/https URL만 허용하고 형식이 틀리면 400이다. 같은 URL을 다시 연결해도 성공이다(중복 추가 없음).
        PR 링크는 사람이 가리킨 근거일 뿐이며 GitHub에서 PR의 존재나 머지 여부를 서버가 검증하지 않는다.
        연결된 링크는 get_spec 응답의 prLinks에서 확인한다. submit_implementation 전에 PR이 1개 이상 있어야 한다.
        """
        return run(lambda c: c.link_pr(spec_id, url))

    @mcp.tool()
    def unlink_pr(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        url: Annotated[str, Field(description="연결 해제할 PR URL (get_spec의 prLinks[].url 그대로)")],
    ) -> Dict[str, Any]:
        """
        IN_IMPLEMENTATION 상태 기술문서에서 잘못 연결한 PR URL 하나를 뗀다. 영역 담당 역할 계정만 가능하다(다른 역할은 403).
        구현 검토에 제출한 뒤(IMPL_IN_REVIEW, IMPLEMENTED)의 링크는 검토 근거라 뗄 수 없고 409다.
        담당자가 어떤 링크를 지울지 명시한 뒤에만 호출한다. 연결돼 있지 않은 URL이면 아무것도 바꾸지 않고 성공한다.
        해제는 이력(UNLINK_PR)에 남는다. 마지막 링크를 떼면 다시 link_pr 하기 전까지 submit_implementation이 409다.
        """
        return run(lambda c: c.unlink_pr(spec_id, url))

    @mcp.tool()
    def submit_implementation(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        comment: Annotated[Optional[str], Field(description="제출 코멘트 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        구현을 REVIEWER 검토에 제출한다(IN_IMPLEMENTATION → IMPL_IN_REVIEW). 영역 담당 역할 계정만 가능하다.
        연결된 PR이 없으면 409(먼저 link_pr)다. 구현이 끝났다고 담당자가 확인한 뒤에만 호출한다.
        이미 IMPL_IN_REVIEW이면 다시 호출해도 성공이다. 변경 요청을 받았다면 get_spec 이력의 코멘트를 반영해 고친 뒤 다시 제출한다.
        """
        return run(lambda c: c.submit_implementation(spec_id, comment))

    @mcp.tool()
    def approve_implementation(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        comment: Annotated[Optional[str], Field(description="승인 코멘트 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        구현을 승인한다(IMPL_IN_REVIEW → IMPLEMENTED). REVIEWER 역할 계정만 가능하다(다른 역할은 403).
        REVIEWER가 PR과 구현을 검토하고 승인하겠다고 명시적으로 말한 뒤에만 호출한다. AI가 스스로 승인을 결정하거나
        구현을 제출한 계정으로 우회하지 않는다. 선언된 모든 영역이 IMPLEMENTED가 되면 PRD가 자동으로 IMPLEMENTED가 되며
        get_spec(PRD id)의 status로 확인한다. 이미 IMPLEMENTED이면 다시 호출해도 성공이다.
        """
        return run(lambda c: c.approve_implementation(spec_id, comment))

    @mcp.tool()
    def export_prd_openspec(
        prd_id: Annotated[str, Field(description="승인된 PRD id (get_spec/list_specs의 id)")],
    ) -> Dict[str, Any]:
        """
        승인된 PRD(PRD_APPROVED, SPEC_APPROVED, IMPLEMENTED)와 승인된 기술문서를 OpenSpec change 폴더 파일로 읽어 온다. 포털에는 아무것도 쓰지 않는다.
        data는 {changeName, files: [{path, content}], lint}이고 path는 openspec/changes/<changeName>/ 기준 상대 경로다(proposal.md, design.md,
        tasks.md, specs/<스펙 영역>/spec.md). 받은 files를 그 폴더에 그대로 쓴다. 쓰기 전에 폴더가 이미 있으면 사용자에게 덮어쓸지 묻는다.
        PRD 4절이 `### AC-n: 이름` + 시나리오 형식이 아니면 422이고 메시지에 고칠 항목(lint)이 나온다. DRAFT, SUPERSEDED PRD는 409다.
        revision 2 이상은 직전 revision과 비교한 delta이므로 저장소에서 `openspec archive`를 실행하지 않는다.
        """
        return run(lambda c: c.export_openspec(prd_id))

    @mcp.tool()
    def acknowledge_prd_change(
        spec_id: Annotated[str, Field(description="prdChanged가 true인 구현 단계 기술문서 id")],
        comment: Annotated[Optional[str], Field(description="영향 검토 결과 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        부모 PRD가 새 버전으로 바뀐 뒤, 구현 단계(IN_IMPLEMENTATION, IMPL_IN_REVIEW, IMPLEMENTED) 기술문서의 영향을 확인했다고 기록해
        prdChanged 표시를 지운다. 상태는 바뀌지 않는다. 해당 영역 역할 계정만 가능하다.
        담당자가 get_spec으로 새 PRD 본문을 읽고 영향을 확인했다고 말한 뒤에만 호출한다. 구현 전 문서(IN_REVIEW 등)는 409이며 재승인으로 표시가 지워진다.
        표시가 없으면 아무것도 바꾸지 않고 성공한다.
        """
        return run(lambda c: c.acknowledge_prd_change(spec_id, comment))

    @mcp.tool()
    def reopen_tech_doc(
        spec_id: Annotated[str, Field(description="구현 중(IN_IMPLEMENTATION, IMPL_IN_REVIEW)인 기술문서 id")],
        comment: Annotated[str, Field(description="다시 여는 사유: 어떤 설계가 왜 틀렸는지 (필수, 비어 있으면 400)")],
    ) -> Dict[str, Any]:
        """
        구현 중 기술 설계 오류를 발견했을 때만, 사람이 기술문서를 다시 열기로 결정한 뒤 호출한다. IN_IMPLEMENTATION 또는 IMPL_IN_REVIEW 문서가
        DRAFT로 돌아가고 이력에 REOPEN이 남는다(PR 링크는 유지). 해당 영역 역할 계정 또는 REVIEWER만 가능하다(아니면 403). 다른 상태는 409다.
        이후 update_spec → submit_tech_doc → approve_tech_doc → start_implementation의 일반 흐름을 다시 밟는다.
        다시 승인되면 같은 PRD의 다른 영역 문서가 siblingChanged 표시를 받는다. 작은 문제나 질문은 reopen이 아니라 add_spec_comment를 쓰고,
        기획 자체가 바뀌면 create_prd_version을 쓴다.
        """
        return run(lambda c: c.reopen(spec_id, comment))

    @mcp.tool()
    def acknowledge_sibling_change(
        spec_id: Annotated[str, Field(description="siblingChanged가 true인 기술문서 id")],
        comment: Annotated[Optional[str], Field(description="영향 검토 결과 (선택)")] = None,
    ) -> Dict[str, Any]:
        """
        같은 PRD의 다른 영역 기술문서가 다시 열렸다 재승인된 뒤, 이 문서의 siblingChanged 표시(siblingChangedAreas에 변경된 영역)를 지운다.
        상태는 바뀌지 않는다. 해당 영역 역할 계정만 가능하다(아니면 403).
        get_spec에서 siblingChanged가 true면 다른 영역 문서의 변경을 읽어 확인하고, 이 문서에 미치는 영향을 반영한 뒤에 호출한다.
        표시가 없으면 아무것도 바꾸지 않고 성공한다.
        """
        return run(lambda c: c.acknowledge_sibling_change(spec_id, comment))

    @mcp.tool()
    def request_implementation_changes(
        spec_id: Annotated[str, Field(description="기술문서 id")],
        comment: Annotated[str, Field(description="변경이 필요한 구체적 사유 (필수)")],
    ) -> Dict[str, Any]:
        """
        검토 중인 구현에 변경을 요청한다(IMPL_IN_REVIEW → IN_IMPLEMENTATION). REVIEWER 역할 계정만 가능하다.
        REVIEWER가 변경이 필요하다고 명시적으로 결정하고 사유를 말한 뒤에만 호출한다. 코멘트는 필수이며 비면 400이다.
        담당자는 get_spec 이력에서 이 코멘트를 읽고 구현을 고친 뒤 submit_implementation으로 다시 제출한다.
        """
        return run(lambda c: c.request_implementation_changes(spec_id, comment))

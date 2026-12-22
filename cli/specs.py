"""
스펙 워크플로우 CLI — MCP 도구와 같은 clients.docs_portal_client를 쓴다

사용: python -m cli.specs template|create|update|approve|list|get
      tech-areas|tech-template|tech-create|tech-list|submit|request-changes|comment
      start-impl|link-pr|unlink-pr|submit-impl|approve-impl|request-impl-changes
      new-version|ack-prd-change|reopen|ack-sibling|export-openspec
환경변수: DOCS_PORTAL_URL/USER/PASSWORD. 동작은 로그인한 사용자의 역할을 따른다(planner, backend, frontend, data, reviewer 계정).
"""
import argparse
import json
import os
import sys
from typing import List, Optional

from clients.docs_portal_client import DocsPortalClient, PortalError


def _read_body(path: Optional[str]) -> str:
    if path and path != "-":
        with open(path, encoding="utf-8") as f:
            return f.read()
    return sys.stdin.read()


def _write_export(export: dict, out: Optional[str]) -> str:
    root = os.path.abspath(out or os.path.join("openspec", "changes", export["changeName"]))
    written = []
    for f in export["files"]:
        target = os.path.abspath(os.path.join(root, f["path"]))
        if os.path.isabs(f["path"]) or os.path.commonpath([root, target]) != root:
            raise PortalError(f"내보낸 파일 경로가 폴더 밖을 가리킵니다: {f['path']}")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(f["content"])
        written.append(target)
    return "\n".join([f"change: {export['changeName']}"] + [f"wrote {p}" for p in written])


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="satc-specs", description="docs-portal PRD 스펙 워크플로우")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("template", help="PRD 양식(markdown) 출력")

    c = sub.add_parser("create", help="PRD 생성 (DRAFT)")
    c.add_argument("--title", required=True)
    c.add_argument("--body-file", help="본문 파일. 생략하거나 -이면 stdin")

    u = sub.add_parser("update", help="DRAFT PRD 본문 수정")
    u.add_argument("id")
    u.add_argument("--title")
    u.add_argument("--body-file", help="본문 파일. 생략하거나 -이면 stdin")

    a = sub.add_parser("approve", help="PRD 승인 (본문 잠금)")
    a.add_argument("id")
    a.add_argument("--comment")

    ls = sub.add_parser("list", help="문서 목록")
    ls.add_argument("--kind", help="PRD | TECH_BE | TECH_FE | TECH_DATA")
    ls.add_argument("--status")
    ls.add_argument("--prd-id")
    ls.add_argument("--all-versions", action="store_true", help="이전(대체된) PRD 버전도 포함")

    ta = sub.add_parser("tech-areas", help="PRD의 필요 기술문서 영역 선언 (PLANNER)")
    ta.add_argument("prd_id")
    ta.add_argument("areas", help="쉼표 구분, 예: BE,FE,DATA")

    tt = sub.add_parser("tech-template", help="영역별 기술문서 양식(markdown) 출력")
    tt.add_argument("area", help="BE | FE | DATA")

    tc = sub.add_parser("tech-create", help="기술문서 생성 (DRAFT)")
    tc.add_argument("prd_id")
    tc.add_argument("area", help="BE | FE | DATA")
    tc.add_argument("--title", required=True)
    tc.add_argument("--body-file", help="본문 파일. 생략하거나 -이면 stdin")

    tl = sub.add_parser("tech-list", help="PRD의 기술문서 목록")
    tl.add_argument("prd_id")

    sm = sub.add_parser("submit", help="기술문서 검토 제출 (DRAFT → IN_REVIEW)")
    sm.add_argument("id")
    sm.add_argument("--comment")

    rc = sub.add_parser("request-changes", help="기술문서 변경 요청 (영역 담당 역할)")
    rc.add_argument("id")
    rc.add_argument("--comment", required=True)

    cm = sub.add_parser("comment", help="상태 변경 없이 PRD·기술문서에 코멘트 남기기")
    cm.add_argument("id")
    cm.add_argument("--comment", required=True)

    si = sub.add_parser("start-impl", help="구현 시작 (APPROVED → IN_IMPLEMENTATION, 영역 담당 역할)")
    si.add_argument("id")
    si.add_argument("--comment")

    lp = sub.add_parser("link-pr", help="구현 PR URL 연결 (IN_IMPLEMENTATION)")
    lp.add_argument("id")
    lp.add_argument("url")

    up = sub.add_parser("unlink-pr", help="구현 PR URL 연결 해제 (IN_IMPLEMENTATION, 영역 담당 역할)")
    up.add_argument("id")
    up.add_argument("url")

    su = sub.add_parser("submit-impl", help="구현 검토 제출 (IN_IMPLEMENTATION → IMPL_IN_REVIEW)")
    su.add_argument("id")
    su.add_argument("--comment")

    ai = sub.add_parser("approve-impl", help="구현 승인 (REVIEWER)")
    ai.add_argument("id")
    ai.add_argument("--comment")

    ri = sub.add_parser("request-impl-changes", help="구현 변경 요청 (REVIEWER)")
    ri.add_argument("id")
    ri.add_argument("--comment", required=True)

    nv = sub.add_parser("new-version", help="승인된 PRD의 새 버전 초안 생성 (PLANNER). 이미 초안이 있으면 그 초안")
    nv.add_argument("prd_id")

    ak = sub.add_parser("ack-prd-change", help="PRD 변경의 구현 영향 확인 기록 (구현 단계, 영역 담당 역할)")
    ak.add_argument("id")
    ak.add_argument("--comment")

    ro = sub.add_parser("reopen", help="구현 중 기술문서를 DRAFT로 다시 열기 (영역 담당 역할 또는 REVIEWER)")
    ro.add_argument("id")
    ro.add_argument("--comment", required=True)

    sk = sub.add_parser("ack-sibling", help="다른 영역 문서 변경 확인 기록 (영역 담당 역할)")
    sk.add_argument("id")
    sk.add_argument("--comment")

    eo = sub.add_parser("export-openspec", help="승인된 PRD를 OpenSpec change 폴더로 내려받기 (읽기 전용, 포털 변경 없음)")
    eo.add_argument("prd_id")
    eo.add_argument("--out", help="쓸 폴더. 기본값은 openspec/changes/<changeName>/")

    g = sub.add_parser("get", help="문서 상세")
    g.add_argument("id")
    return p


def run(args: argparse.Namespace, client: DocsPortalClient) -> str:
    if args.command == "template":
        return client.get_template()["markdown"]
    if args.command == "tech-template":
        return client.get_tech_template(args.area)["markdown"]
    if args.command == "create":
        data = client.create(args.title, _read_body(args.body_file))
    elif args.command == "update":
        data = client.update(args.id, _read_body(args.body_file), args.title)
    elif args.command == "approve":
        data = client.approve(args.id, args.comment)
    elif args.command == "list":
        data = client.list(args.kind, args.status, args.prd_id, args.all_versions)
    elif args.command == "tech-areas":
        data = client.set_tech_areas(args.prd_id, [a.strip() for a in args.areas.split(",") if a.strip()])
    elif args.command == "tech-create":
        data = client.create_tech_doc(args.prd_id, args.area, args.title, _read_body(args.body_file))
    elif args.command == "tech-list":
        data = client.list_tech_docs(args.prd_id)
    elif args.command == "submit":
        data = client.submit(args.id, args.comment)
    elif args.command == "request-changes":
        data = client.request_changes(args.id, args.comment)
    elif args.command == "comment":
        data = client.add_comment(args.id, args.comment)
    elif args.command == "start-impl":
        data = client.start_implementation(args.id, args.comment)
    elif args.command == "link-pr":
        data = client.link_pr(args.id, args.url)
    elif args.command == "unlink-pr":
        data = client.unlink_pr(args.id, args.url)
    elif args.command == "submit-impl":
        data = client.submit_implementation(args.id, args.comment)
    elif args.command == "approve-impl":
        data = client.approve_implementation(args.id, args.comment)
    elif args.command == "request-impl-changes":
        data = client.request_implementation_changes(args.id, args.comment)
    elif args.command == "new-version":
        data = client.create_prd_version(args.prd_id)
    elif args.command == "export-openspec":
        return _write_export(client.export_openspec(args.prd_id), args.out)
    elif args.command == "ack-prd-change":
        data = client.acknowledge_prd_change(args.id, args.comment)
    elif args.command == "reopen":
        data = client.reopen(args.id, args.comment)
    elif args.command == "ack-sibling":
        data = client.acknowledge_sibling_change(args.id, args.comment)
    else:
        data = client.get(args.id)
    return json.dumps(data, ensure_ascii=False, indent=2)


def main(argv: Optional[List[str]] = None, client: Optional[DocsPortalClient] = None) -> int:
    args = _parser().parse_args(argv)
    try:
        print(run(args, client or DocsPortalClient()))
    except PortalError as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

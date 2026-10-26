"""
스펙 워크플로우 CLI — MCP 도구와 같은 clients.docs_portal_client를 쓴다

사용: python -m cli.specs template|create|update|approve|list|get  (환경변수: DOCS_PORTAL_URL/USER/PASSWORD)
"""
import argparse
import json
import sys
from typing import List, Optional

from clients.docs_portal_client import DocsPortalClient, PortalError


def _read_body(path: Optional[str]) -> str:
    if path and path != "-":
        with open(path, encoding="utf-8") as f:
            return f.read()
    return sys.stdin.read()


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="specs", description="docs-portal PRD 스펙 워크플로우")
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
    ls.add_argument("--kind")
    ls.add_argument("--status")

    g = sub.add_parser("get", help="문서 상세")
    g.add_argument("id")
    return p


def run(args: argparse.Namespace, client: DocsPortalClient) -> str:
    if args.command == "template":
        return client.get_template()["markdown"]
    if args.command == "create":
        data = client.create(args.title, _read_body(args.body_file))
    elif args.command == "update":
        data = client.update(args.id, _read_body(args.body_file), args.title)
    elif args.command == "approve":
        data = client.approve(args.id, args.comment)
    elif args.command == "list":
        data = client.list(args.kind, args.status)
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

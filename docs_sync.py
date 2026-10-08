"""
코드 → docs-portal 문서 자동 동기화 CLI (TASK-0003)

설계: .company-os/projects/satc-docs-platform/architecture/ARCH-0001-doc-sync.md
사내망 배포: .company-os/projects/satc-docs-platform/architecture/ARCH-0002-doc-sync-intranet.md

사용법:
    python docs_sync.py generate --lang java --project ./backend --out ./.docs-sync
    DOCS_SYNC_TOKEN=... python docs_sync.py push --from-dir ./.docs-sync --portal-url https://docs.example
    DOCS_SYNC_TOKEN=... python docs_sync.py run --lang go --project . --portal-url https://docs.example

토큰은 프로세스 목록 노출을 막기 위해 환경변수(DOCS_SYNC_TOKEN)로만 받는다.
"""
import argparse
import hashlib
import importlib.util
import json
import logging
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

logger = logging.getLogger("DocsSync")

SPEC_FILE = "spec.yaml"
MANIFEST_FILE = "manifest.json"
SYNC_API_PATH = "/api/v1/docs/sync"
TOKEN_HEADER = "X-Docs-Sync-Token"

DEFAULT_FRAMEWORK = {"go": "gin", "java": "spring"}

EXIT_OK = 0
EXIT_SYNC_FAILED = 1
EXIT_GENERATE_FAILED = 2
EXIT_USAGE = 3


class DocsSyncError(Exception):
    def __init__(self, message: str, exit_code: int):
        super().__init__(message)
        self.exit_code = exit_code


def _load_generators():
    """
    primitives/openapi_generators.py 만 직접 로드한다.
    primitives 패키지 __init__ 은 tools(mcp, torch 등)를 import 하므로 CI 환경에서 피한다.
    """
    module_path = Path(__file__).resolve().parent / "primitives" / "openapi_generators.py"
    spec = importlib.util.spec_from_file_location("satc_openapi_generators", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ===== 정규화 / 해시 =====

def normalize_spec(spec_text: str) -> str:
    """키 정렬 YAML로 재직렬화 — 동일 스펙이면 항상 동일 바이트"""
    data = yaml.safe_load(spec_text)
    return yaml.safe_dump(data, sort_keys=True, allow_unicode=True, default_flow_style=False)


def content_hash(normalized: str) -> str:
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


# ===== 소스 식별 =====

def _git(args, cwd: Path) -> Optional[str]:
    try:
        out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
        return out.stdout.strip() or None
    except (OSError, subprocess.CalledProcessError):
        return None


def parse_repo_from_remote(remote_url: str) -> Optional[str]:
    """https://host/owner/repo(.git), git@host:owner/repo(.git) → owner/repo"""
    match = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", remote_url.strip())
    return match.group(1) if match else None


def resolve_source_repo(explicit: Optional[str], project: Path) -> str:
    repo = explicit or os.environ.get("DOCS_SYNC_SOURCE_REPO") or os.environ.get("GITHUB_REPOSITORY")
    if not repo:
        remote = _git(["remote", "get-url", "origin"], project)
        repo = parse_repo_from_remote(remote) if remote else None
    if not repo:
        raise DocsSyncError("레포 식별자를 알 수 없습니다: --source-repo 또는 DOCS_SYNC_SOURCE_REPO 지정", EXIT_USAGE)
    return repo


def resolve_source_commit(explicit: Optional[str], project: Path) -> str:
    commit = explicit or os.environ.get("DOCS_SYNC_SOURCE_COMMIT") or os.environ.get("GITHUB_SHA")
    commit = commit or _git(["rev-parse", "HEAD"], project)
    if not commit:
        raise DocsSyncError("커밋을 알 수 없습니다: --source-commit 또는 DOCS_SYNC_SOURCE_COMMIT 지정", EXIT_USAGE)
    return commit


def resolve_source_path(project: Path) -> str:
    """git 루트 기준 상대 경로 (posix). git 밖이면 '.'"""
    top = _git(["rev-parse", "--show-toplevel"], project)
    if not top:
        return "."
    rel = project.resolve().relative_to(Path(top).resolve()).as_posix()
    return rel or "."


def build_source_key(repo: str, source_path: str, lang: str) -> str:
    return f"{repo}:{source_path}#{lang}"


def build_file_name(repo: str, source_path: str, lang: str) -> str:
    """포털 문서 제목이 된다 (확장자 제외 부분)"""
    parts = [repo.split("/")[-1]]
    if source_path != ".":
        parts.append(source_path.replace("/", "_"))
    parts += [lang, "openapi"]
    return "-".join(parts) + ".yaml"


# ===== generate =====

def generate(
    lang: str,
    project: Path,
    out_dir: Path,
    framework: Optional[str] = None,
    source_repo: Optional[str] = None,
    source_commit: Optional[str] = None,
    allow_empty: bool = False,
) -> Dict[str, Any]:
    if lang not in DEFAULT_FRAMEWORK:
        raise DocsSyncError(f"지원하지 않는 언어: {lang} (지원: {', '.join(DEFAULT_FRAMEWORK)})", EXIT_USAGE)
    if not project.is_dir():
        raise DocsSyncError(f"프로젝트 경로가 없습니다: {project}", EXIT_USAGE)

    framework = framework or DEFAULT_FRAMEWORK[lang]
    generators = _load_generators()
    generator = generators.generate_go_openapi if lang == "go" else generators.generate_java_openapi
    result = generator(project_path=str(project), output_format="yaml", framework=framework, include_examples=True)

    if result.get("status") != "success":
        raise DocsSyncError(f"스펙 생성 실패: {result.get('error')}", EXIT_GENERATE_FAILED)
    if result["statistics"]["paths_generated"] == 0 and not allow_empty:
        # 빈 스펙으로 기존 문서를 덮어쓰는 사고 방지
        raise DocsSyncError("엔드포인트를 하나도 찾지 못했습니다 (--allow-empty 로 강제 가능)", EXIT_GENERATE_FAILED)

    normalized = normalize_spec(result["openapi_spec"])
    repo = resolve_source_repo(source_repo, project)
    source_path = resolve_source_path(project)

    manifest = {
        "sourceKey": build_source_key(repo, source_path, lang),
        "sourceRepo": repo,
        "sourcePath": source_path,
        "sourceCommit": resolve_source_commit(source_commit, project),
        "contentHash": content_hash(normalized),
        "fileName": build_file_name(repo, source_path, lang),
        "lang": lang,
        "framework": framework,
        "statistics": result["statistics"],
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / SPEC_FILE).write_text(normalized, encoding="utf-8")
    (out_dir / MANIFEST_FILE).write_text(json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    logger.info("생성 완료: %s (paths=%d, hash=%s)", manifest["sourceKey"],
                result["statistics"]["paths_generated"], manifest["contentHash"][:12])
    return manifest


# ===== push =====

def push(
    from_dir: Path,
    portal_url: Optional[str],
    parent_id: Optional[str] = None,
    ca_bundle: Optional[str] = None,
    timeout: float = 120.0,
    session=None,
) -> Dict[str, Any]:
    import requests

    portal_url = portal_url or os.environ.get("DOCS_SYNC_PORTAL_URL")
    token = os.environ.get("DOCS_SYNC_TOKEN")
    if not portal_url:
        raise DocsSyncError("--portal-url 또는 DOCS_SYNC_PORTAL_URL 필요", EXIT_USAGE)
    if not token:
        raise DocsSyncError("DOCS_SYNC_TOKEN 환경변수 필요", EXIT_USAGE)

    manifest_path, spec_path = from_dir / MANIFEST_FILE, from_dir / SPEC_FILE
    if not manifest_path.is_file() or not spec_path.is_file():
        raise DocsSyncError(f"{from_dir}에 {MANIFEST_FILE}/{SPEC_FILE} 가 없습니다 (generate 먼저 실행)", EXIT_USAGE)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    spec_bytes = spec_path.read_bytes()

    # 로컬에서 수정된 spec 이 manifest 해시와 다르면 전송 전에 중단
    if hashlib.sha256(spec_bytes).hexdigest() != manifest["contentHash"]:
        raise DocsSyncError("spec.yaml 이 manifest 의 contentHash 와 다릅니다", EXIT_USAGE)

    form = {k: manifest[k] for k in ("sourceKey", "sourceRepo", "sourcePath", "sourceCommit", "contentHash")}
    if parent_id:
        form["parentId"] = parent_id

    verify = ca_bundle or os.environ.get("DOCS_SYNC_CA_BUNDLE") or True
    http = session or requests.Session()
    try:
        response = http.put(
            portal_url.rstrip("/") + SYNC_API_PATH,
            headers={TOKEN_HEADER: token},
            data=form,
            files={"file": (manifest["fileName"], spec_bytes, "application/x-yaml")},
            timeout=timeout,
            verify=verify,
        )
    except requests.RequestException as e:
        raise DocsSyncError(f"포털 연결 실패: {e}", EXIT_SYNC_FAILED)

    try:
        body = response.json()
    except ValueError:
        body = {}
    if not response.ok or body.get("status") != 200:
        message = body.get("errorMessage") or response.text[:500]
        raise DocsSyncError(f"동기화 실패 (HTTP {response.status_code}): {message}", EXIT_SYNC_FAILED)

    data = body.get("data") or {}
    logger.info("동기화 %s: %s → documentId=%s", data.get("result"), manifest["sourceKey"], data.get("documentId"))
    return data


# ===== CLI =====

def _add_generate_args(p: argparse.ArgumentParser):
    p.add_argument("--lang", required=True, choices=sorted(DEFAULT_FRAMEWORK))
    p.add_argument("--project", required=True, type=Path, help="생성 대상 프로젝트 루트")
    p.add_argument("--framework", help="기본: go=gin, java=spring")
    p.add_argument("--source-repo", help="owner/repo (기본: GITHUB_REPOSITORY 또는 git origin)")
    p.add_argument("--source-commit", help="기본: GITHUB_SHA 또는 git HEAD")
    p.add_argument("--allow-empty", action="store_true", help="엔드포인트 0개여도 진행")


def _add_push_args(p: argparse.ArgumentParser):
    p.add_argument("--portal-url", help="기본: DOCS_SYNC_PORTAL_URL")
    p.add_argument("--parent-id", help="최초 생성 시 배치할 폴더 ID")
    p.add_argument("--ca-bundle", help="사내 사설 CA 번들 경로 (기본: DOCS_SYNC_CA_BUNDLE)")
    p.add_argument("--timeout", type=float, default=120.0)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="docs_sync", description="코드 → docs-portal 문서 동기화")
    sub = parser.add_subparsers(dest="command", required=True)

    g = sub.add_parser("generate", help="스펙 생성 + manifest 작성")
    _add_generate_args(g)
    g.add_argument("--out", required=True, type=Path)

    p = sub.add_parser("push", help="generate 결과를 포털에 동기화")
    p.add_argument("--from-dir", required=True, type=Path)
    _add_push_args(p)

    r = sub.add_parser("run", help="generate + push")
    _add_generate_args(r)
    r.add_argument("--out", type=Path, default=Path(".docs-sync"))
    _add_push_args(r)
    return parser


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    try:
        if args.command in ("generate", "run"):
            generate(args.lang, args.project, args.out, args.framework,
                     args.source_repo, args.source_commit, args.allow_empty)
        if args.command in ("push", "run"):
            push(args.from_dir if args.command == "push" else args.out,
                 args.portal_url, args.parent_id, args.ca_bundle, args.timeout)
    except DocsSyncError as e:
        logger.error(str(e))
        return e.exit_code
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())

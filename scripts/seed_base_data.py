#!/usr/bin/env python3
"""
SATC MCP 기초 데이터(사용자, 샘플 사용 내역, 일별 통계) 시드 스크립트

Usage:
  uv run python scripts/seed_base_data.py
  uv run python scripts/seed_base_data.py --force   # 기존 샘플 감사로그 재생성
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# 프로젝트 로컬 기본 경로 (실행 전 환경변수 주입)
DEFAULT_DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DEFAULT_EXPORT_DIR = os.path.join(PROJECT_ROOT, "exports")
os.environ.setdefault("AUTH_DB_PATH", os.path.join(DEFAULT_DATA_DIR, "mcp_auth.db"))
os.environ.setdefault("ADMIN_REPORT_EXPORT_DIR", DEFAULT_EXPORT_DIR)
os.environ.setdefault("JWT_SECRET_KEY", "satc-dev-jwt-secret-change-me")
os.environ.setdefault("ATLASSIAN_HOST", "https://okestro.atlassian.net")

from tools.auth_db import (  # noqa: E402
    init_auth_db,
    add_user,
    get_user,
    record_login,
    record_audit,
    get_db_connection,
)
from tools.auth_utils import hash_password, generate_jwt  # noqa: E402
from tools.admin_analytics import refresh_daily_stats  # noqa: E402


DEFAULT_USERS = [
    {"username": "admin", "password": "admin123", "role": "admin"},
    {"username": "developer1", "password": "dev123", "role": "user"},
    {"username": "developer2", "password": "dev123", "role": "user"},
]

SAMPLE_AUDIT_EVENTS = [
    {
        "username": "developer1",
        "action": "call_confluence_search_pages",
        "tool_name": "confluence_search_pages",
        "arguments": {"query": "HTTP 공통화"},
        "status": "success",
        "result_summary": {
            "references": [
                {
                    "source": "atlassian_confluence",
                    "type": "page",
                    "id": "123456",
                    "title": "MNRP-BE-7 HTTP 요청/응답 공통화",
                    "url": "/wiki/spaces/DEV/pages/123456",
                }
            ]
        },
    },
    {
        "username": "developer1",
        "action": "call_confluence_get_page",
        "tool_name": "confluence_get_page",
        "arguments": {"page_id": "123456"},
        "status": "success",
        "result_summary": {
            "references": [
                {
                    "source": "atlassian_confluence",
                    "type": "page",
                    "id": "123456",
                    "title": "MNRP-BE-7 HTTP 요청/응답 공통화",
                }
            ]
        },
    },
    {
        "username": "developer2",
        "action": "call_jira_search_issues",
        "tool_name": "jira_search_issues",
        "arguments": {"jql": "project = CMP AND status = 'In Progress'"},
        "status": "success",
        "result_summary": {
            "references": [
                {"source": "atlassian_jira", "type": "jql", "value": "project = CMP"},
                {"source": "atlassian_jira", "type": "issue", "key": "CMP-101", "title": "Login API 개선"},
                {"source": "atlassian_jira", "type": "issue", "key": "CMP-102", "title": "ACL API 설계"},
            ]
        },
    },
    {
        "username": "developer2",
        "action": "call_jira_get_issue",
        "tool_name": "jira_get_issue",
        "arguments": {"issue_key": "CMP-102"},
        "status": "success",
        "result_summary": {
            "references": [
                {"source": "atlassian_jira", "type": "issue", "key": "CMP-102", "title": "ACL API 설계"},
            ]
        },
    },
    {
        "username": "developer1",
        "action": "call_query_functional_specification",
        "tool_name": "query_functional_specification",
        "arguments": {"user_input": "ACL segment API", "language": "Java"},
        "status": "success",
        "result_summary": {
            "references": [
                {
                    "source": "functional_spec",
                    "document_id": "java_nsx_segment_api",
                    "filename": "java_NSX_segment_api.md",
                    "title": "NSX Segment API",
                }
            ]
        },
    },
    {
        "username": "admin",
        "action": "call_get_admin_dashboard",
        "tool_name": "get_admin_dashboard",
        "arguments": {"days": 30},
        "status": "success",
        "result_summary": {"references": []},
    },
    {
        "username": "developer2",
        "action": "call_confluence_get_page",
        "tool_name": "confluence_get_page",
        "arguments": {"page_id": "99999"},
        "status": "failed: Confluence API 오류: Page not found",
        "result_summary": {"references": [{"source": "atlassian_confluence", "type": "page_id", "value": "99999"}]},
    },
]


def seed_users() -> dict[str, str]:
    """기본 사용자 생성 및 JWT 토큰 반환"""
    tokens: dict[str, str] = {}
    created = []
    skipped = []

    for user in DEFAULT_USERS:
        existing = get_user(user["username"])
        if existing:
            skipped.append(user["username"])
            tokens[user["username"]] = generate_jwt(user["username"], role=existing["role"])
            continue

        hashed, salt = hash_password(user["password"])
        if add_user(user["username"], hashed, salt, user["role"]):
            created.append(user["username"])
            tokens[user["username"]] = generate_jwt(user["username"], role=user["role"])

    return {"created": created, "skipped": skipped, "tokens": tokens}


def clear_sample_audit_logs():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM audit_logs")
    cursor.execute("DELETE FROM login_history")
    cursor.execute("DELETE FROM daily_usage_stats")
    conn.commit()
    conn.close()


def seed_login_history():
    now = datetime.now()
    records = [
        ("admin", "success"),
        ("developer1", "success"),
        ("developer2", "success"),
        ("developer1", "failed: invalid password"),
        ("developer2", "success"),
    ]
    for idx, (username, status) in enumerate(records):
        login_time = (now - timedelta(days=idx % 5, hours=idx)).isoformat()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO login_history (username, session_id, ip_address, login_time, status) VALUES (?, ?, ?, ?, ?)",
            (username, f"seed-session-{idx}", "127.0.0.1", login_time, status),
        )
        conn.commit()
        conn.close()


def seed_audit_logs():
    now = datetime.now()
    for idx, event in enumerate(SAMPLE_AUDIT_EVENTS):
        ts = (now - timedelta(days=idx % 7, hours=idx * 2, minutes=idx * 3)).isoformat()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO audit_logs
               (username, action, tool_name, arguments, result_summary, session_id, timestamp, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                event["username"],
                event["action"],
                event["tool_name"],
                json.dumps(event["arguments"], ensure_ascii=False),
                json.dumps(event["result_summary"], ensure_ascii=False),
                f"seed-session-{idx}",
                ts,
                event["status"],
            ),
        )
        conn.commit()
        conn.close()


def seed_daily_stats(days: int = 14):
    end = datetime.now().strftime("%Y-%m-%d")
    start = (datetime.now() - timedelta(days=days - 1)).strftime("%Y-%m-%d")
    refresh_daily_stats(start, end)


def write_env_template():
    env_path = os.path.join(PROJECT_ROOT, ".env.local")
    if os.path.exists(env_path):
        return env_path

    content = f"""# SATC MCP 로컬 개발용 (seed_base_data.py가 생성)
MCP_TRANSPORT=streamable-http
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=5555

AUTH_DB_PATH={os.environ['AUTH_DB_PATH']}
ADMIN_REPORT_EXPORT_DIR={os.environ['ADMIN_REPORT_EXPORT_DIR']}
JWT_SECRET_KEY={os.environ['JWT_SECRET_KEY']}
ATLASSIAN_HOST={os.environ['ATLASSIAN_HOST']}
ADMIN_DASHBOARD_ENABLED=true
"""
    with open(env_path, "w", encoding="utf-8") as f:
        f.write(content)
    return env_path


def main():
    parser = argparse.ArgumentParser(description="SATC MCP 기초 데이터 시드")
    parser.add_argument("--force", action="store_true", help="기존 감사/로그인/통계 데이터를 지우고 재생성")
    parser.add_argument("--days", type=int, default=14, help="일별 통계 집계 일수")
    args = parser.parse_args()

    os.makedirs(DEFAULT_DATA_DIR, exist_ok=True)
    os.makedirs(DEFAULT_EXPORT_DIR, exist_ok=True)

    print("=== SATC MCP Base Data Setup ===")
    print(f"AUTH_DB_PATH: {os.environ['AUTH_DB_PATH']}")
    print(f"EXPORT_DIR:   {os.environ['ADMIN_REPORT_EXPORT_DIR']}")
    print(f"ATLASSIAN_HOST: {os.environ['ATLASSIAN_HOST']}")
    print()

    init_auth_db()
    user_result = seed_users()

    conn = get_db_connection()
    audit_count = conn.cursor().execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0]
    conn.close()

    if args.force:
        print("[1/4] 기존 샘플 로그 삭제...")
        clear_sample_audit_logs()
        audit_count = 0

    if audit_count == 0:
        print("[2/4] 샘플 로그인/감사 로그 생성...")
        seed_login_history()
        seed_audit_logs()
    else:
        print(f"[2/4] 기존 audit_logs {audit_count}건 유지 (--force 로 재생성 가능)")

    print("[3/4] 일별 통계 집계...")
    seed_daily_stats(days=args.days)

    env_path = write_env_template()
    print("[4/4] 완료!")
    print()
    print("--- Users ---")
    for username in ["admin", "developer1", "developer2"]:
        user = get_user(username)
        if user:
            pwd = next(u["password"] for u in DEFAULT_USERS if u["username"] == username)
            print(f"  {username} / {pwd}  (role: {user['role']})")

    print()
    print("--- Admin Token (dashboard/API) ---")
    print(user_result["tokens"].get("admin", ""))
    print()
    print("--- Next Steps ---")
    print("  1. 서버 실행:")
    print("     MCP_TRANSPORT=streamable-http uv run python main.py")
    print("  2. 대시보드:")
    print("     http://localhost:5555/admin/dashboard")
    print("  3. .env.local 파일 참고:")
    print(f"     {env_path}")

    summary_path = os.path.join(DEFAULT_DATA_DIR, "seed_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "seeded_at": datetime.now().isoformat(),
                "users": DEFAULT_USERS,
                "admin_token": user_result["tokens"].get("admin"),
                "auth_db_path": os.environ["AUTH_DB_PATH"],
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"  4. seed summary: {summary_path}")


if __name__ == "__main__":
    main()

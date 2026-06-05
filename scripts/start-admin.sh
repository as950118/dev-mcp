#!/usr/bin/env bash
# 프론트엔드(어드민 대시보드) 전용 서버 실행 스크립트
# 포트: 8080

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/admin"

echo "=========================================="
echo " SATC MCP Audit Dashboard (Frontend)"
echo " 주소: http://127.0.0.1:8080"
echo " (백엔드 포트 5555의 API를 사용합니다)"
echo "=========================================="

# 간단한 파이썬 HTTP 서버 실행
exec python3 -m http.server 8080

#!/usr/bin/env bash
# 로컬/원격 MCP HTTP 서버 (OAuth 로그인 페이지 포함) 기동
#
# 원격 서버에서 띄울 때는 .env 또는 환경변수에 아래를 설정하세요.
#   MCP_SERVER_HOST=0.0.0.0          # bind 주소 (기본 0.0.0.0)
#   MCP_SERVER_PORT=5555             # listen 포트 (기본 5555)
#   SATC_OAUTH_BASE_URL=https://mcp.example.com  # 외부에 노출되는 공개 URL
#                                                 # (OAuth authorize/callback URL이 이 값으로 발급됨)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# PORT/PUBLIC_URL을 .env 값으로도 결정할 수 있게 먼저 로드
set -a
[[ -f .env ]] && . ./.env
set +a

PORT="${MCP_SERVER_PORT:-5555}"
PUBLIC_URL="${SATC_OAUTH_BASE_URL:-http://127.0.0.1:${PORT}}"

is_local_server_pid() {
  local pid="$1"
  local args
  args="$(ps -p "$pid" -o args= 2>/dev/null || true)"
  [[ "$args" == *"${ROOT}"* ]] && [[ "$args" == *"main.py"* || "$args" == *"${ROOT}/.venv"* ]]
}

PID="$(lsof -nP -iTCP:"${PORT}" -sTCP:LISTEN -t 2>/dev/null | head -1 || true)"
if [[ -n "${PID}" ]] && ! is_local_server_pid "${PID}"; then
  echo "[WARN] 포트 ${PORT} 에 구버전 satc-mcp-server(pid=${PID})가 떠 있습니다. 종료 후 새로 띄웁니다."
  kill "${PID}" 2>/dev/null || true
  sleep 2
fi

export MCP_TRANSPORT=http

echo "=========================================="
echo " SATC MCP HTTP 모드"
echo " 공개 URL: ${PUBLIC_URL}"
echo " MCP:      ${PUBLIC_URL}/mcp"
echo " OAuth:    ${PUBLIC_URL}/authorize"
echo " 로그인:   ${PUBLIC_URL}/oauth/login"
echo " Cursor → satc Connect 후 브라우저에서 CMP 로그인"
echo "=========================================="

exec uv run python main.py

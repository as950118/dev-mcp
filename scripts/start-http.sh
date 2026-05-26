#!/usr/bin/env bash
# 로컬 git 소스의 MCP HTTP 서버 (OAuth 로그인 페이지 포함) 기동
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PORT="${MCP_SERVER_PORT:-5555}"

is_local_server_pid() {
  local pid="$1"
  local args
  args="$(ps -p "$pid" -o args= 2>/dev/null || true)"
  [[ "$args" == *"${ROOT}"* ]] && [[ "$args" == *"main.py"* || "$args" == *"${ROOT}/.venv"* ]]
}

PID="$(lsof -nP -iTCP:"${PORT}" -sTCP:LISTEN -t 2>/dev/null | head -1 || true)"
if [[ -n "${PID}" ]] && ! is_local_server_pid "${PID}"; then
  echo "[WARN] 포트 ${PORT} 에 구버전 satc-mcp-server(pid=${PID})가 떠 있습니다. 종료 후 로컬 서버를 띄웁니다."
  kill "${PID}" 2>/dev/null || true
  sleep 2
fi

set -a
[[ -f .env ]] && . ./.env
set +a

export MCP_TRANSPORT=http

echo "=========================================="
echo " SATC MCP (로컬 소스) HTTP 모드"
echo " MCP:      http://127.0.0.1:${PORT}/mcp"
echo " OAuth:    http://127.0.0.1:${PORT}/authorize"
echo " 로그인:   http://127.0.0.1:${PORT}/oauth/login"
echo " Cursor → satc Connect 후 브라우저에서 CMP 로그인"
echo "=========================================="

exec uv run python main.py

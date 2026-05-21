"""
MCP tool 호출 감사 로그 DB 클라이언트
"""
import json
import logging
import os
import threading
from typing import Any, Dict, Optional

import pymysql
from pymysql.cursors import DictCursor

from config import MARIADB_CONFIG

logger = logging.getLogger("AuditLogClient")
logger.setLevel(logging.INFO)


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS mcp_audit_log (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id VARCHAR(255) NOT NULL,
  user_source VARCHAR(32),
  session_id VARCHAR(255),
  tool_name VARCHAR(255) NOT NULL,
  args_json LONGTEXT,
  status VARCHAR(32) NOT NULL,
  duration_ms INT,
  error_message TEXT,
  called_at TIMESTAMP(3) DEFAULT CURRENT_TIMESTAMP(3),
  INDEX idx_user_called (user_id, called_at),
  INDEX idx_tool_called (tool_name, called_at),
  INDEX idx_called_at (called_at)
) DEFAULT CHARSET=utf8mb4
"""

_INSERT_SQL = (
    "INSERT INTO mcp_audit_log "
    "(user_id, user_source, session_id, tool_name, args_json, status, duration_ms, error_message) "
    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
)

_MAX_ARGS_LEN = 60000


def _truthy(v: Optional[str], default: bool = False) -> bool:
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


class AuditLogClient:
    """감사 로그 INSERT 전용 클라이언트.

    DB 접속 실패 시 fail-open: 경고만 남기고 비활성화. tool 호출은 계속 동작함.
    """

    def __init__(self):
        # MCP_AUDIT_* 가 우선, 없으면 MARIADB_CONFIG 재사용
        self.host = os.getenv("MCP_AUDIT_HOST") or MARIADB_CONFIG.get("host")
        self.port = int(os.getenv("MCP_AUDIT_PORT") or MARIADB_CONFIG.get("port") or 3306)
        self.user = os.getenv("MCP_AUDIT_USER") or MARIADB_CONFIG.get("user")
        # password는 빈 문자열도 의도된 값일 수 있으므로 명시적 None 체크
        env_pw = os.getenv("MCP_AUDIT_PASSWORD")
        self.password = env_pw if env_pw is not None else MARIADB_CONFIG.get("password", "")
        self.database = os.getenv("MCP_AUDIT_DATABASE") or MARIADB_CONFIG.get("database")

        # 명시적 비활성화 가능
        self.enabled = _truthy(os.getenv("MCP_AUDIT_ENABLED"), default=True)

        self._schema_initialized = False
        self._lock = threading.Lock()

        if not self.enabled:
            logger.info("MCP audit log 비활성화 (MCP_AUDIT_ENABLED=false)")
            return

        # 최초 연결 + 스키마 생성 시도. 실패하면 자동 비활성화.
        try:
            self._ensure_schema()
            logger.info(
                f"MCP audit log 활성화: {self.host}:{self.port}/{self.database} (table=mcp_audit_log)"
            )
        except Exception as e:
            logger.warning(
                f"감사 DB 연결/스키마 초기화 실패 → 감사 로그 비활성화: {e}"
            )
            self.enabled = False

    def _connect(self):
        return pymysql.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=True,
            connect_timeout=3,
        )

    def _ensure_schema(self):
        if self._schema_initialized:
            return
        with self._lock:
            if self._schema_initialized:
                return
            conn = self._connect()
            try:
                with conn.cursor() as cur:
                    cur.execute(_SCHEMA_SQL)
            finally:
                conn.close()
            self._schema_initialized = True

    def record(
        self,
        *,
        user_id: str,
        user_source: str,
        session_id: Optional[str],
        tool_name: str,
        args: Any,
        status: str,
        duration_ms: int,
        error_message: Optional[str],
    ) -> None:
        if not self.enabled:
            return
        try:
            args_json = json.dumps(args, ensure_ascii=False, default=str)
            if len(args_json) > _MAX_ARGS_LEN:
                args_json = args_json[:_MAX_ARGS_LEN] + "...(truncated)"

            conn = self._connect()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        _INSERT_SQL,
                        (
                            user_id,
                            user_source,
                            session_id,
                            tool_name,
                            args_json,
                            status,
                            duration_ms,
                            (error_message or "")[:8000] or None,
                        ),
                    )
            finally:
                conn.close()
        except Exception as e:
            logger.warning(f"audit log write 실패 ({tool_name}): {e}")


audit_log_client = AuditLogClient()

"""
MCP tool 호출 감사 로그 TinyDB 클라이언트
"""
import json
import logging
import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, Optional

from tinydb import TinyDB, Query

logger = logging.getLogger("AuditLogClient")
logger.setLevel(logging.INFO)

_DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / ".data" / "db.json"
_MAX_ARGS_LEN = 60000


def _truthy(v: Optional[str], default: bool = False) -> bool:
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


class AuditLogClient:
    """감사 로그 INSERT 전용 클라이언트 (TinyDB 기반).
    """

    def __init__(self):
        self._db_path = Path(
            os.getenv("SATC_TINYDB_PATH", str(_DEFAULT_DB_PATH))
        )
        # 명시적 비활성화 가능
        self.enabled = _truthy(os.getenv("MCP_AUDIT_ENABLED"), default=True)
        self._lock = threading.Lock()

        if not self.enabled:
            logger.info("MCP audit log 비활성화 (MCP_AUDIT_ENABLED=false)")
            return

        # 디렉토리 생성 확인
        try:
            self._db_path.parent.mkdir(parents=True, exist_ok=True)
            logger.info(f"MCP audit log 활성화 (TinyDB): {self._db_path}")
        except Exception as e:
            logger.warning(f"감사 로그 디렉토리 생성 실패: {e}")
            self.enabled = False

    def record(
        self,
        *,
        user_id: str,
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

            # TinyDB는 멀티 프로세스/스레드 환경에서 데이터 무결성을 위해 
            # 호출마다 새로 열거나 락을 관리하는 것이 좋음.
            with self._lock:
                db = TinyDB(self._db_path)
                table = db.table('mcp_audit_log')
                
                log_entry = {
                    "user_id": user_id,
                    "session_id": session_id,
                    "tool_name": tool_name,
                    "args_json": args_json,
                    "status": status,
                    "duration_ms": duration_ms,
                    "error_message": (error_message or "")[:8000] if error_message else None,
                    "called_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()) + f".{int(time.time() * 1000) % 1000:03d}"
                }
                
                table.insert(log_entry)
        except Exception as e:
            logger.warning(f"audit log write 실패 ({tool_name}): {e}")


audit_log_client = AuditLogClient()

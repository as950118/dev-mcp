"""
GitLab/Bitbucket API 클라이언트 호출 감사 로그.

MCP tool 경로와 uv run python 등 직접 클라이언트 호출 경로 모두 통계에 반영되도록
클라이언트 레벨에서 기록한다. MCP middleware가 tool 호출 중일 때는 중복 기록을 피한다.
"""
from __future__ import annotations

import contextvars
import logging
import os
from typing import Any, Dict, Optional

from clients.audit_log_client import audit_log_client

logger = logging.getLogger("ApiAudit")

# AuditMiddleware.on_call_tool 실행 중이면 True → 클라이언트는 별도 api 로그 생략
_mcp_tool_audit_active: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "mcp_tool_audit_active", default=False
)


def set_mcp_tool_audit_active(active: bool):
    return _mcp_tool_audit_active.set(active)


def reset_mcp_tool_audit_active(token) -> None:
    _mcp_tool_audit_active.reset(token)


def _resolve_user_id() -> str:
    try:
        from primitives.user_path_middleware import current_user_var

        user = current_user_var.get()
        if user:
            return user
    except Exception:
        pass
    return os.getenv("SATC_USER") or "system"


def record_gitlab_api_access(
    *,
    operation: str,
    project: str,
    extra_args: Optional[Dict[str, Any]] = None,
    status: str = "success",
    error_message: Optional[str] = None,
) -> None:
    if _mcp_tool_audit_active.get():
        return
    if not project:
        return

    args = {"resource": project, **(extra_args or {})}
    audit_log_client.record(
        user_id=_resolve_user_id(),
        session_id=None,
        tool_name=f"gitlab_api:{operation}",
        args=args,
        status=status,
        duration_ms=0,
        error_message=error_message,
    )


def record_bitbucket_api_access(
    *,
    operation: str,
    repository: str,
    extra_args: Optional[Dict[str, Any]] = None,
    status: str = "success",
    error_message: Optional[str] = None,
) -> None:
    if _mcp_tool_audit_active.get():
        return
    if not repository:
        return

    args = {"resource": repository, **(extra_args or {})}
    audit_log_client.record(
        user_id=_resolve_user_id(),
        session_id=None,
        tool_name=f"bitbucket_api:{operation}",
        args=args,
        status=status,
        duration_ms=0,
        error_message=error_message,
    )


def record_figma_api_access(
    *,
    operation: str,
    resource: str,
    extra_args: Optional[Dict[str, Any]] = None,
    status: str = "success",
    error_message: Optional[str] = None,
) -> None:
    if _mcp_tool_audit_active.get():
        return
    if not resource:
        return

    args = {"resource": resource, **(extra_args or {})}
    audit_log_client.record(
        user_id=_resolve_user_id(),
        session_id=None,
        tool_name=f"figma_api:{operation}",
        args=args,
        status=status,
        duration_ms=0,
        error_message=error_message,
    )

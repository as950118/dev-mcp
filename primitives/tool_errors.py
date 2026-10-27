"""
Tool 실패를 MCP 오류(isError=true)로 바꾸는 미들웨어

Tool들은 실패를 예외가 아니라 {"status": "error" | "*_error" | "*_failed", ...} 또는 {"success": false, ...}
딕셔너리로 반환한다. 그대로 두면 클라이언트가 isError만 보고 실패를 성공으로 오해하므로,
이 딕셔너리를 판별하는 곳을 is_error_payload 한 곳으로 모으고 payload를 ToolError 메시지(JSON)로 그대로 넘긴다.
"""
import json
from typing import Any

import mcp.types as mt
from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.tool import ToolResult


def is_error_payload(payload: Any) -> bool:
    if not isinstance(payload, dict):
        return False
    status = payload.get("status")
    if isinstance(status, str) and (status == "error" or status.endswith(("_error", "_failed"))):
        return True
    return payload.get("success") is False


class ToolErrorMiddleware(Middleware):
    async def on_call_tool(
        self,
        context: MiddlewareContext[mt.CallToolRequestParams],
        call_next: CallNext[mt.CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        result = await call_next(context)
        if is_error_payload(result.structured_content):
            raise ToolError(json.dumps(result.structured_content, ensure_ascii=False))
        return result

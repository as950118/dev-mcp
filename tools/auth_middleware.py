"""
도구 호출을 가로채고 인증 및 감사 로그를 남기는 FastMCP 미들웨어 모듈
"""
import logging
from fastmcp.server.middleware import Middleware, MiddlewareContext, CallNext
from fastmcp.tools.tool import ToolResult
from mcp.types import TextContent, CallToolRequestParams, ReadResourceRequestParams, ReadResourceResult
import mcp.types as mcp_types

from tools.auth_utils import authenticate_session_or_token
from tools.auth_db import record_audit
from tools.usage_extractor import extract_usage_summary, extract_resource_reference

logger = logging.getLogger("AuthMiddleware")
logger.setLevel(logging.INFO)

BYPASS_TOOLS = {"login", "register_user", "logout"}
SENSITIVE_ARG_KEYS = ("password", "token", "api_token", "app_password")


def _sanitize_arguments(arguments: dict) -> dict:
    """민감 정보가 감사 로그에 남지 않도록 인자 필터링"""
    return {
        k: v for k, v in arguments.items()
        if not any(sensitive in k.lower() for sensitive in SENSITIVE_ARG_KEYS)
    }


def _resolve_username(session_id, token, arguments: dict) -> tuple[str, bool, dict | None]:
    """세션/토큰 기반 사용자 확인. (username, is_authenticated, user_info) 반환"""
    is_auth, user_info = authenticate_session_or_token(session_id, token)
    if is_auth:
        return user_info["username"], True, user_info
    return arguments.get("username", "guest"), False, None


class AuthAndAuditMiddleware(Middleware):
    """
    모든 MCP 도구/리소스 호출에 대해 인증을 강제하고 작업을 기록하는 미들웨어
    """

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        tool_name = context.message.name
        arguments = dict(context.message.arguments or {})
        safe_args = _sanitize_arguments(arguments)
        session_id = getattr(context.fastmcp_context, "session_id", None) if context.fastmcp_context else None

        if tool_name in BYPASS_TOOLS:
            logger.info(f"인증 제외 도구 호출 허용: {tool_name}")
            try:
                result = await call_next(context)
                username = arguments.get("username", "guest")
                record_audit(
                    username, f"call_{tool_name}", tool_name, safe_args, "success",
                    result_summary=extract_usage_summary(tool_name, safe_args, result),
                    session_id=session_id,
                )
                return result
            except Exception as e:
                username = arguments.get("username", "guest")
                record_audit(
                    username, f"call_{tool_name}", tool_name, safe_args, f"failed: {str(e)}",
                    session_id=session_id,
                )
                raise

        token = arguments.pop("token", None)
        username, is_auth, user_info = _resolve_username(session_id, token, arguments)

        if not is_auth:
            logger.warning(f"미인증 도구 호출 차단: {tool_name} (Session: {session_id})")
            record_audit(
                "guest", f"unauthorized_attempt_{tool_name}", tool_name, safe_args, "unauthorized",
                session_id=session_id,
            )
            return ToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=f"Error: Unauthorized access to tool '{tool_name}'. "
                             f"Please login using the 'login' tool or provide a valid 'token' parameter.",
                    )
                ]
            )

        auth_method = user_info["auth_method"]
        logger.info(f"사용자 인증 완료: '{username}' ({auth_method}) -> 도구: '{tool_name}'")

        try:
            result = await call_next(context)
            record_audit(
                username, f"call_{tool_name}", tool_name, safe_args, "success",
                result_summary=extract_usage_summary(tool_name, safe_args, result),
                session_id=session_id,
            )
            return result
        except Exception as e:
            record_audit(
                username, f"call_{tool_name}", tool_name, safe_args, f"failed: {str(e)}",
                session_id=session_id,
            )
            raise

    async def on_read_resource(
        self,
        context: MiddlewareContext[ReadResourceRequestParams],
        call_next: CallNext[ReadResourceRequestParams, ReadResourceResult],
    ) -> ReadResourceResult:
        resource_uri = context.message.uri
        session_id = getattr(context.fastmcp_context, "session_id", None) if context.fastmcp_context else None
        is_auth, user_info = authenticate_session_or_token(session_id, None)

        if not is_auth:
            logger.warning(f"미인증 리소스 접근 차단: {resource_uri} (Session: {session_id})")
            record_audit(
                "guest", "unauthorized_read_resource", None,
                {"uri": resource_uri}, "unauthorized", session_id=session_id,
            )
            raise PermissionError(
                f"Unauthorized access to resource '{resource_uri}'. Please login first."
            )

        username = user_info["username"]
        logger.info(f"리소스 조회: '{username}' -> {resource_uri}")

        try:
            result = await call_next(context)
            record_audit(
                username, "read_resource", None,
                {"uri": resource_uri},
                "success",
                result_summary={"references": [extract_resource_reference(resource_uri)]},
                session_id=session_id,
            )
            return result
        except Exception as e:
            record_audit(
                username, "read_resource", None,
                {"uri": resource_uri}, f"failed: {str(e)}",
                session_id=session_id,
            )
            raise

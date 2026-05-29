"""
도구 호출을 가로채고 인증 및 감사 로그를 남기는 FastMCP 미들웨어 모듈
"""
import logging
from fastmcp.server.middleware import Middleware, MiddlewareContext, CallNext
from fastmcp.tools.tool import ToolResult
from mcp.types import TextContent, CallToolRequestParams
import mcp.types as mcp_types

from tools.auth_utils import authenticate_session_or_token
from tools.auth_db import record_audit

logger = logging.getLogger("AuthMiddleware")
logger.setLevel(logging.INFO)

class AuthAndAuditMiddleware(Middleware):
    """
    모든 MCP 도구 호출에 대해 인증을 강제하고 작업을 기록하는 미들웨어
    """
    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        tool_name = context.message.name
        arguments = context.message.arguments or {}
        
        # 민감 정보(비밀번호 등)가 감사 로그에 남지 않도록 인자 복사 및 필터링
        safe_args = {k: v for k, v in arguments.items() if "password" not in k.lower()}
        
        # 1. 인증 불필요 도구 예외 처리
        bypass_tools = ["login", "register_user", "logout"]
        if tool_name in bypass_tools:
            logger.info(f"인증 제외 도구 호출 허용: {tool_name}")
            try:
                result = await call_next(context)
                # 인증 도구는 'guest' 또는 입력된 username으로 감사 기록
                username = arguments.get("username", "guest")
                record_audit(username, f"call_{tool_name}", tool_name, safe_args, "success")
                return result
            except Exception as e:
                username = arguments.get("username", "guest")
                record_audit(username, f"call_{tool_name}", tool_name, safe_args, f"failed: {str(e)}")
                raise
                
        # 2. 세션 ID 및 토큰 추출
        session_id = getattr(context.fastmcp_context, "session_id", None) if context.fastmcp_context else None
        
        # 인자 딕셔너리에서 토큰을 추출하고 제거 (실제 도구 함수가 예기치 않은 인자를 받지 않도록 함)
        token = arguments.pop("token", None)
        
        # 3. 인증 수행
        is_auth, user_info = authenticate_session_or_token(session_id, token)
        
        if not is_auth:
            logger.warning(f"미인증 도구 호출 차단: {tool_name} (Session: {session_id})")
            record_audit("guest", f"unauthorized_attempt_{tool_name}", tool_name, safe_args, "unauthorized")
            return ToolResult(
                content=[
                    TextContent(
                        type="text", 
                        text=f"Error: Unauthorized access to tool '{tool_name}'. "
                             f"Please login using the 'login' tool or provide a valid 'token' parameter."
                    )
                ]
            )
            
        username = user_info["username"]
        auth_method = user_info["auth_method"]
        logger.info(f"사용자 인증 완료: '{username}' ({auth_method}) -> 도구: '{tool_name}'")
        
        # 4. 실제 도구 수행 및 감사 로그 기록
        try:
            result = await call_next(context)
            record_audit(username, f"call_{tool_name}", tool_name, safe_args, "success")
            return result
        except Exception as e:
            record_audit(username, f"call_{tool_name}", tool_name, safe_args, f"failed: {str(e)}")
            raise

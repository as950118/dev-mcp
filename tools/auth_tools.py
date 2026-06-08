"""
인증 및 감사 기능을 위한 MCP 도구들
"""
import logging
from typing import Dict, Any, Optional
from fastmcp import Context

from tools.auth_db import (
    add_user, get_user, record_login, create_session, delete_session,
    get_login_history_records, get_audit_records
)
from tools.auth_utils import hash_password, verify_password, generate_jwt, authenticate_session_or_token
from config import JWT_CONFIG
from datetime import datetime, timedelta

logger = logging.getLogger("AuthTools")

def setup_auth_tools(mcp):
    """인증 관련 MCP 도구들을 등록하는 함수"""

    @mcp.tool()
    def register_user(username: str, password: str, role: str = "user", ctx: Context = None) -> Dict[str, Any]:
        """
        신규 사용자를 데이터베이스에 등록합니다.
        
        Args:
            username: 등록할 사용자 아이디
            password: 등록할 사용자 비밀번호
            role: 사용자 권한 (user, admin)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"사용자 등록 시도: {username} (Role: {role})")
        
        if len(password) < 6:
            return {
                "status": "error",
                "message": "비밀번호는 최소 6자리 이상이어야 합니다."
            }
            
        hashed, salt = hash_password(password)
        success = add_user(username, hashed, salt, role)
        
        if success:
            return {
                "status": "success",
                "message": f"사용자 '{username}'이(가) 성공적으로 등록되었습니다."
            }
        else:
            return {
                "status": "error",
                "message": f"사용자명 '{username}'은(는) 이미 사용 중입니다."
            }

    @mcp.tool()
    def login(username: str, password: str, ctx: Context = None) -> Dict[str, Any]:
        """
        아이디/비밀번호 인증을 통해 로그인하고 JWT 토큰을 발급받습니다.
        동시에 현재 세션(session_id)에 로그인 상태를 매핑합니다.
        
        Args:
            username: 사용자 아이디
            password: 사용자 비밀번호
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"로그인 시도: {username} (Session: {session_id})")
        
        user_data = get_user(username)
        if not user_data:
            record_login(username, session_id, None, "failed: user not found")
            return {
                "status": "error",
                "message": "사용자 이름 또는 비밀번호가 올바르지 않습니다."
            }
            
        is_valid = verify_password(password, user_data["password_hash"], user_data["salt"])
        if not is_valid:
            record_login(username, session_id, None, "failed: invalid password")
            return {
                "status": "error",
                "message": "사용자 이름 또는 비밀번호가 올바르지 않습니다."
            }
            
        # 로그인 성공
        role = user_data["role"]
        
        # JWT 토큰 발급
        expiry_days = JWT_CONFIG["expiry_days"]
        token = generate_jwt(username, role=role, expires_in_days=expiry_days)
        
        # 활성 세션 기록 (session_id가 존재할 때만)
        if session_id:
            expires_at = datetime.now() + timedelta(days=expiry_days)
            create_session(session_id, username, expires_at)
            
        record_login(username, session_id, None, "success")
        
        logger.info(f"로그인 성공: {username} (Role: {role}, Token issued)")
        
        return {
            "status": "success",
            "message": f"성공적으로 로그인했습니다. '{username}'님 환영합니다!",
            "token": token,
            "username": username,
            "role": role,
            "session_id": session_id,
            "token_type": "Bearer",
            "expires_in_days": expiry_days
        }

    @mcp.tool()
    def logout(ctx: Context = None) -> Dict[str, Any]:
        """
        현재 세션을 로그아웃하여 세션 정보를 파기합니다.
        
        Args:
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"로그아웃 요청 (Session: {session_id})")
        
        if session_id:
            # 해당 세션 삭제
            delete_session(session_id)
            return {
                "status": "success",
                "message": "성공적으로 로그아웃되었습니다."
            }
        else:
            return {
                "status": "error",
                "message": "로그아웃할 활성 세션이 없습니다."
            }

    @mcp.tool()
    def get_login_history(limit: int = 50, token: Optional[str] = None, ctx: Context = None) -> Dict[str, Any]:
        """
        로그인 기록 내역을 조회합니다. (인증 필요)
        
        Args:
            limit: 반환할 기록 수 (기본값: 50)
            token: 인증 토큰 (옵션)
            ctx: MCP 실행 컨텍스트
        """
        history = get_login_history_records(limit)
        return {
            "status": "success",
            "history": history,
            "total_records": len(history)
        }

    @mcp.tool()
    def get_audit_logs(
        limit: int = 50,
        username: Optional[str] = None,
        tool_name: Optional[str] = None,
        atlassian_only: bool = False,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        감사 로그 내역을 조회합니다. (인증 필요)

        Args:
            limit: 반환할 기록 수 (기본값: 50)
            username: 특정 사용자 필터 (옵션)
            tool_name: 특정 도구 필터 (옵션, 예: 'confluence_get_page')
            atlassian_only: True면 Jira/Confluence 관련 기록만 조회
            token: 인증 토큰 (옵션)
            ctx: MCP 실행 컨텍스트
        """
        logs = get_audit_records(
            limit=limit,
            username=username,
            tool_name=tool_name,
            has_atlassian_reference=atlassian_only,
        )
        return {
            "status": "success",
            "audit_logs": logs,
            "total_records": len(logs),
        }

    @mcp.tool()
    def get_usage_history(
        limit: int = 50,
        username: Optional[str] = None,
        tool_name: Optional[str] = None,
        include_resources: bool = True,
        token: Optional[str] = None,
        ctx: Context = None,
    ) -> Dict[str, Any]:
        """
        MCP 사용 내역을 사람이 읽기 쉬운 형태로 조회합니다. (인증 필요)

        각 기록에는 사용자, 도구명, 파라미터, 참조한 문서(Atlassian/명세서/리소스) 정보가 포함됩니다.

        Args:
            limit: 반환할 기록 수 (기본값: 50)
            username: 특정 사용자 필터 (옵션)
            tool_name: 특정 도구 필터 (옵션)
            include_resources: False면 read_resource 기록 제외
            token: 인증 토큰 (옵션)
            ctx: MCP 실행 컨텍스트
        """
        logs = get_audit_records(limit=limit, username=username, tool_name=tool_name)

        usage_records = []
        for log in logs:
            action = log.get("action", "")
            if not include_resources and action == "read_resource":
                continue

            summary = log.get("result_summary") or {}
            references = summary.get("references", []) if isinstance(summary, dict) else []

            usage_records.append({
                "timestamp": log.get("timestamp"),
                "username": log.get("username"),
                "session_id": log.get("session_id"),
                "action": action,
                "tool_name": log.get("tool_name"),
                "parameters": log.get("arguments"),
                "referenced_documents": references,
                "status": log.get("status"),
            })

        return {
            "status": "success",
            "usage_history": usage_records,
            "total_records": len(usage_records),
        }

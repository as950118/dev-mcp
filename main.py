"""
MCP 서버 메인 모듈
"""

import io
import logging
import os
import sys

from fastmcp import FastMCP

# 분리된 모듈들 import
from config import MCP_SERVER_CONFIG
from primitives.prompts import MCP_INSTRUCTIONS
from primitives.resources import setup_resources
from primitives.tools import setup_tools
from utils import register_individual_document_resources

# 인코딩 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# 로깅 설정
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s  %(message)s",
    handlers=[logging.StreamHandler()],
    encoding="utf-8"
)
logger = logging.getLogger("FastMCPServer")

# OAuth provider 구성 (PoC: SATC_OAUTH_ENABLED=true 일 때만 활성)
# 목적: Cursor가 MCP OAuth flow를 따라가서 Authorization: Bearer 헤더를 forward하는지 검증
_auth_provider = None
if os.getenv("SATC_OAUTH_ENABLED") == "true":
    from mcp.server.auth.settings import ClientRegistrationOptions

    from providers.tinydb_oauth_provider import create_tinydb_auth_provider

    _oauth_base_url = os.getenv("SATC_OAUTH_BASE_URL", "http://127.0.0.1:5555")
    _auth_provider = create_tinydb_auth_provider(
        base_url=_oauth_base_url,
        client_registration_options=ClientRegistrationOptions(enabled=True),
    )
    logger.info(
        f"OAuth(TinyDBAuthProvider + /oauth/login, DCR=on) 활성화: base_url={_oauth_base_url}"
    )

# MCP 서버 인스턴스 생성
mcp = FastMCP(
    name=MCP_SERVER_CONFIG["name"],
    instructions=MCP_INSTRUCTIONS,
    auth=_auth_provider,
)

# 모든 tool 호출을 DB에 기록하는 감사 미들웨어 등록
from primitives.audit_middleware import AuditMiddleware
mcp.add_middleware(AuditMiddleware())

# 서버 시작 전 초기화
logger.info("MCP 서버 초기화 시작...")

"""======== [Resource 등록 기반 문서 관리] ===================
# 1. 개별 문서 리소스 등록
logger.info("개별 문서 리소스 등록 중...")
register_individual_document_resources(mcp)

# 2. Tool 핸들러들 등록
logger.info("Tool 핸들러 등록 중...")
setup_tools(mcp)

# 3. Resource 핸들러들 등록
logger.info("Resource 핸들러 등록 중...")
setup_resources(mcp)
======================================================"""

# =============== [문서 서버 기반 문서 관리] ===================

# 1. Tool 핸들러들 등록
logger.info("Tool 핸들러 등록 중...")
setup_tools(mcp)

logger.info("Resource 등록 중...")
setup_resources(mcp)

logger.info("MCP 서버 초기화 완료!")

logger.info("Resource 등록 중...")
setup_resources(mcp)

logger.info("Resource 등록 중...")


def main():
    """메인 엔트리포인트 함수"""
    # 환경변수로 transport 방식 결정 (기본값: stdio)
    transport = os.getenv("MCP_TRANSPORT", "stdio")

    logger.info("MCP 서버 시작...")
    logger.info(f"Transport 모드: {transport}")

    if transport == "stdio":
        # Cursor MCP용 stdio 모드
        mcp.run(transport="stdio")
    else:
        from starlette.middleware import Middleware
        from starlette.middleware.cors import CORSMiddleware
        from primitives.user_path_middleware import UserPathASGIMiddleware

        port = MCP_SERVER_CONFIG["port"]
        if _auth_provider is not None:
            routes = _auth_provider.get_routes()
            has_login = any(getattr(r, "path", None) == "/oauth/login" for r in routes)
            if not has_login:
                logger.error(
                    "OAuth 활성화됐지만 /oauth/login 라우트가 없습니다. "
                    "uvx satc-mcp-server(구버전) 대신 ./scripts/start-http.sh 로 실행하세요."
                )
                raise SystemExit(1)
            logger.info(
                "CMP OAuth 로그인: http://127.0.0.1:%s/oauth/login "
                "(Cursor satc → Connect 클릭 시 브라우저로 열림)",
                port,
            )

        mcp.run(
            transport="streamable-http",
            host=MCP_SERVER_CONFIG["host"],
            port=port,
            middleware=[
                Middleware(UserPathASGIMiddleware),
                Middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]),
            ],
        )


if __name__ == "__main__":
    main()

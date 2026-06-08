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
from config import ADMIN_CONFIG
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

# MCP 서버 인스턴스 생성
mcp = FastMCP(
    name=MCP_SERVER_CONFIG["name"],
    instructions=MCP_INSTRUCTIONS,
)

# 인증 DB 초기화 및 미들웨어 추가
from tools.auth_db import init_auth_db
from tools.auth_middleware import AuthAndAuditMiddleware

init_auth_db()
mcp.add_middleware(AuthAndAuditMiddleware())

# 관리자 웹 대시보드 HTTP 라우트 (HTTP transport 사용 시)
if ADMIN_CONFIG["dashboard_enabled"]:
    from admin.routes import register_admin_routes
    register_admin_routes(mcp)
    logger.info("관리자 대시보드 라우트 등록 완료 (/admin/dashboard)")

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
        # HTTP 모드 (개발/테스트용)
        mcp.run(
            transport="streamable-http",
            host=MCP_SERVER_CONFIG["host"],
            port=MCP_SERVER_CONFIG["port"],
        )


if __name__ == "__main__":
    main()

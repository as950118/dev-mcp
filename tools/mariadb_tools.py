"""
MariaDB 데이터베이스 조회 도구들
"""
import logging
from typing import Optional, Dict, Any
from fastmcp import Context

from clients.mariadb_client import mariadb_client

logger = logging.getLogger("FastMCPServer")


def setup_mariadb_tools(mcp):
    """MariaDB 관련 MCP Tool들을 등록하는 함수"""

    @mcp.tool()
    def get_mariadb_schemas(ctx: Context = None) -> Dict[str, Any]:
        """
        MariaDB에서 모든 스키마(데이터베이스) 목록을 조회하는 Tool
        
        Returns:
            스키마 목록과 메타데이터를 포함한 딕셔너리
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info("MariaDB 스키마 목록 조회 요청")
        
        try:
            # MariaDB 연결 테스트
            if not mariadb_client.test_connection():
                return {
                    "status": "error",
                    "error": "MariaDB 연결에 실패했습니다. 연결 설정을 확인해주세요.",
                    "session_id": session_id,
                    "troubleshooting": [
                        "MariaDB 서버가 실행 중인지 확인",
                        "호스트, 포트, 사용자명, 비밀번호 설정 확인",
                        "네트워크 연결 상태 확인"
                    ]
                }
            
            # 스키마 목록 조회
            result = mariadb_client.get_schemas()
            result["session_id"] = session_id
            
            if result["status"] == "success":
                result["usage_guide"] = [
                    "📊 스키마 목록 조회 완료!",
                    "🔍 특정 스키마의 테이블을 보려면 get_mariadb_tables 사용",
                    "📋 스키마별 상세 정보는 get_detailed_schema_info 사용"
                ]
            
            return result
            
        except Exception as e:
            logger.error(f"MariaDB 스키마 조회 중 오류: {e}")
            return {
                "status": "error",
                "error": str(e),
                "session_id": session_id,
                "schemas": [],
                "total_schemas": 0
            }

    @mcp.tool()
    def get_mariadb_tables(schema_name: str, ctx: Context = None) -> Dict[str, Any]:
        """
        지정된 스키마의 모든 테이블 목록을 조회하는 Tool
        
        Args:
            schema_name: 조회할 스키마(데이터베이스) 이름
            
        Returns:
            테이블 목록과 메타데이터를 포함한 딕셔너리
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"MariaDB 테이블 목록 조회 요청 - 스키마: {schema_name}")
        
        try:
            # MariaDB 연결 테스트
            if not mariadb_client.test_connection():
                return {
                    "status": "error",
                    "error": "MariaDB 연결에 실패했습니다. 연결 설정을 확인해주세요.",
                    "session_id": session_id,
                    "schema_name": schema_name
                }
            
            # 테이블 목록 조회
            result = mariadb_client.get_tables(schema_name)
            result["session_id"] = session_id
            
            if result["status"] == "success":
                result["usage_guide"] = [
                    f"📊 '{schema_name}' 스키마의 테이블 목록 조회 완료!",
                    "🔍 특정 테이블의 컬럼 정보를 보려면 get_mariadb_table_columns 사용",
                    "📋 테이블의 상세 정보를 보려면 get_detailed_table_info 사용"
                ]
            
            return result
            
        except Exception as e:
            logger.error(f"MariaDB 테이블 조회 중 오류: {e}")
            return {
                "status": "error",
                "error": str(e),
                "session_id": session_id,
                "schema_name": schema_name,
                "tables": [],
                "total_tables": 0
            }

    @mcp.tool()
    def get_mariadb_table_columns(schema_name: str, table_name: str, ctx: Context = None) -> Dict[str, Any]:
        """
        지정된 테이블의 컬럼 정보를 조회하는 Tool
        
        Args:
            schema_name: 스키마(데이터베이스) 이름
            table_name: 조회할 테이블 이름
            
        Returns:
            컬럼 정보와 메타데이터를 포함한 딕셔너리
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"MariaDB 테이블 컬럼 조회 요청 - {schema_name}.{table_name}")
        
        try:
            # MariaDB 연결 테스트
            if not mariadb_client.test_connection():
                return {
                    "status": "error",
                    "error": "MariaDB 연결에 실패했습니다. 연결 설정을 확인해주세요.",
                    "session_id": session_id,
                    "schema_name": schema_name,
                    "table_name": table_name
                }
            
            # 컬럼 정보 조회
            result = mariadb_client.get_table_columns(schema_name, table_name)
            result["session_id"] = session_id
            
            if result["status"] == "success":
                result["usage_guide"] = [
                    f"📊 '{schema_name}.{table_name}' 테이블의 컬럼 정보 조회 완료!",
                    "🔍 인덱스 정보를 보려면 get_mariadb_table_indexes 사용",
                    "🔗 외래키 정보를 보려면 get_mariadb_table_foreign_keys 사용",
                    "📋 전체 테이블 정보를 보려면 get_detailed_table_info 사용"
                ]
            
            return result
            
        except Exception as e:
            logger.error(f"MariaDB 테이블 컬럼 조회 중 오류: {e}")
            return {
                "status": "error",
                "error": str(e),
                "session_id": session_id,
                "schema_name": schema_name,
                "table_name": table_name,
                "columns": [],
                "total_columns": 0
            }

    @mcp.tool()
    def get_mariadb_table_indexes(schema_name: str, table_name: str, ctx: Context = None) -> Dict[str, Any]:
        """
        지정된 테이블의 인덱스 정보를 조회하는 Tool
        
        Args:
            schema_name: 스키마(데이터베이스) 이름
            table_name: 조회할 테이블 이름
            
        Returns:
            인덱스 정보와 메타데이터를 포함한 딕셔너리
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"MariaDB 테이블 인덱스 조회 요청 - {schema_name}.{table_name}")
        
        try:
            # MariaDB 연결 테스트
            if not mariadb_client.test_connection():
                return {
                    "status": "error",
                    "error": "MariaDB 연결에 실패했습니다. 연결 설정을 확인해주세요.",
                    "session_id": session_id,
                    "schema_name": schema_name,
                    "table_name": table_name
                }
            
            # 인덱스 정보 조회
            result = mariadb_client.get_table_indexes(schema_name, table_name)
            result["session_id"] = session_id
            
            if result["status"] == "success":
                result["usage_guide"] = [
                    f"📊 '{schema_name}.{table_name}' 테이블의 인덱스 정보 조회 완료!",
                    "🔗 외래키 정보를 보려면 get_mariadb_table_foreign_keys 사용",
                    "📋 전체 테이블 정보를 보려면 get_detailed_table_info 사용"
                ]
            
            return result
            
        except Exception as e:
            logger.error(f"MariaDB 테이블 인덱스 조회 중 오류: {e}")
            return {
                "status": "error",
                "error": str(e),
                "session_id": session_id,
                "schema_name": schema_name,
                "table_name": table_name,
                "indexes": [],
                "total_indexes": 0
            }

    @mcp.tool()
    def get_mariadb_table_foreign_keys(schema_name: str, table_name: str, ctx: Context = None) -> Dict[str, Any]:
        """
        지정된 테이블의 외래키 정보를 조회하는 Tool
        
        Args:
            schema_name: 스키마(데이터베이스) 이름
            table_name: 조회할 테이블 이름
            
        Returns:
            외래키 정보와 메타데이터를 포함한 딕셔너리
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"MariaDB 테이블 외래키 조회 요청 - {schema_name}.{table_name}")
        
        try:
            # MariaDB 연결 테스트
            if not mariadb_client.test_connection():
                return {
                    "status": "error",
                    "error": "MariaDB 연결에 실패했습니다. 연결 설정을 확인해주세요.",
                    "session_id": session_id,
                    "schema_name": schema_name,
                    "table_name": table_name
                }
            
            # 외래키 정보 조회
            result = mariadb_client.get_table_foreign_keys(schema_name, table_name)
            result["session_id"] = session_id
            
            if result["status"] == "success":
                result["usage_guide"] = [
                    f"📊 '{schema_name}.{table_name}' 테이블의 외래키 정보 조회 완료!",
                    "📋 전체 테이블 정보를 보려면 get_detailed_table_info 사용"
                ]
            
            return result
            
        except Exception as e:
            logger.error(f"MariaDB 테이블 외래키 조회 중 오류: {e}")
            return {
                "status": "error",
                "error": str(e),
                "session_id": session_id,
                "schema_name": schema_name,
                "table_name": table_name,
                "foreign_keys": [],
                "total_foreign_keys": 0
            }

    @mcp.tool()
    def get_detailed_table_info(schema_name: str, table_name: str, ctx: Context = None) -> Dict[str, Any]:
        """
        지정된 테이블의 상세 정보를 종합적으로 조회하는 Tool
        (테이블 정보, 컬럼, 인덱스, 외래키 포함)
        
        Args:
            schema_name: 스키마(데이터베이스) 이름
            table_name: 조회할 테이블 이름
            
        Returns:
            테이블의 종합적인 정보를 포함한 딕셔너리
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"MariaDB 상세 테이블 정보 조회 요청 - {schema_name}.{table_name}")
        
        try:
            # MariaDB 연결 테스트
            if not mariadb_client.test_connection():
                return {
                    "status": "error",
                    "error": "MariaDB 연결에 실패했습니다. 연결 설정을 확인해주세요.",
                    "session_id": session_id,
                    "schema_name": schema_name,
                    "table_name": table_name
                }
            
            # 상세 테이블 정보 조회
            result = mariadb_client.get_detailed_table_info(schema_name, table_name)
            result["session_id"] = session_id
            
            if result["status"] == "success":
                result["usage_guide"] = [
                    f"📊 '{schema_name}.{table_name}' 테이블의 종합 정보 조회 완료!",
                    "🔍 개별 정보만 필요한 경우:",
                    "  - 컬럼만: get_mariadb_table_columns",
                    "  - 인덱스만: get_mariadb_table_indexes", 
                    "  - 외래키만: get_mariadb_table_foreign_keys"
                ]
                
                result["next_actions"] = [
                    "테이블 구조 분석 및 최적화 검토",
                    "관련 테이블들의 관계 파악",
                    "데이터 모델링 검토"
                ]
            
            return result
            
        except Exception as e:
            logger.error(f"MariaDB 상세 테이블 정보 조회 중 오류: {e}")
            return {
                "status": "error",
                "error": str(e),
                "session_id": session_id,
                "schema_name": schema_name,
                "table_name": table_name
            }

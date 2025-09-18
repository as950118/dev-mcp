"""
OpenSearch tools for MCP server
"""
import logging
from typing import Dict, Any, List, Optional
from fastmcp import Context
from clients.opensearch_client import opensearch_client

logger = logging.getLogger(__name__)


def setup_opensearch_tools(mcp):
    """OpenSearch MCP Tool들을 등록하는 함수"""
    
    @mcp.tool()
    def get_opensearch_indices(ctx: Context = None) -> Dict[str, Any]:
        """
        OpenSearch에서 모든 인덱스 목록을 조회하는 도구
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info("OpenSearch 인덱스 목록 조회 요청")
        
        try:
            result = opensearch_client.get_all_indices()
            
            if result.get('error'):
                return {
                    "status": "error",
                    "message": f"인덱스 조회 실패: {result['error']}",
                    "session_id": session_id
                }
            
            indices_list = "\n".join([
                f"- {idx['name']} (상태: {idx['status']}, 문서수: {idx['docs_count']}, 크기: {idx['store_size']})"
                for idx in result.get('indices', [])
            ])
            
            return {
                "status": "success",
                "message": f"OpenSearch 인덱스 목록:\n\n총 {result.get('total_indices', 0)}개의 인덱스가 있습니다.\n\n{indices_list}",
                "data": result,
                "session_id": session_id
            }
            
        except Exception as e:
            logger.error(f"OpenSearch 인덱스 조회 중 오류: {e}")
            return {
                "status": "error",
                "message": f"인덱스 조회 중 오류 발생: {str(e)}",
                "session_id": session_id
            }

    @mcp.tool()
    def get_opensearch_index_info(index_name: str, ctx: Context = None) -> Dict[str, Any]:
        """
        특정 인덱스의 상세 정보를 조회하는 도구
        Args:
            index_name: 조회할 인덱스 이름
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"OpenSearch 인덱스 정보 조회 요청: {index_name}")
        
        try:
            result = opensearch_client.get_index_info(index_name)
            
            if result.get('error'):
                return {
                    "status": "error",
                    "message": f"인덱스 정보 조회 실패: {result['error']}",
                    "session_id": session_id
                }
            
            fields_info = "\n".join([
                f"- {field['name']} ({field['type']})" + 
                (f" - 분석기: {field['analyzer']}" if field.get('analyzer') else "") +
                (f" - 인덱싱: {field['index']}" if field.get('index') is not None else "")
                for field in result.get('fields', [])
            ])
            
            return {
                "status": "success",
                "message": f"인덱스 '{index_name}' 정보:\n\n총 필드 수: {result.get('total_fields', 0)}\n\n필드 목록:\n{fields_info}",
                "data": result,
                "session_id": session_id
            }
            
        except Exception as e:
            logger.error(f"OpenSearch 인덱스 정보 조회 중 오류: {e}")
            return {
                "status": "error",
                "message": f"인덱스 정보 조회 중 오류 발생: {str(e)}",
                "session_id": session_id
            }

    @mcp.tool()
    def get_opensearch_columns(index_name: str, ctx: Context = None) -> Dict[str, Any]:
        """
        특정 인덱스의 컬럼(필드) 정보를 조회하는 도구
        Args:
            index_name: 조회할 인덱스 이름
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"OpenSearch 컬럼 정보 조회 요청: {index_name}")
        
        try:
            result = opensearch_client.get_index_columns(index_name)
            
            if result.get('error'):
                return {
                    "status": "error",
                    "message": f"컬럼 정보 조회 실패: {result['error']}",
                    "session_id": session_id
                }
            
            columns_info = "\n".join([
                f"- {col['name']} ({col['type']})" + 
                (f" - 분석기: {col['analyzer']}" if col.get('analyzer') else "") +
                (f" - 인덱싱: {col['index']}" if col.get('index') is not None else "") +
                (f" - 포맷: {col['format']}" if col.get('format') else "")
                for col in result.get('columns', [])
            ])
            
            return {
                "status": "success",
                "message": f"인덱스 '{index_name}' 컬럼 정보:\n\n총 컬럼 수: {result.get('total_columns', 0)}\n\n컬럼 목록:\n{columns_info}",
                "data": result,
                "session_id": session_id
            }
            
        except Exception as e:
            logger.error(f"OpenSearch 컬럼 정보 조회 중 오류: {e}")
            return {
                "status": "error",
                "message": f"컬럼 정보 조회 중 오류 발생: {str(e)}",
                "session_id": session_id
            }

    @mcp.tool()
    def generate_opensearch_query(
            index_name: str,
            query_type: str,
            query_params: Optional[Dict[str, Any]] = None,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        OpenSearch 쿼리를 생성하는 도구
        Args:
            index_name: 쿼리를 실행할 인덱스 이름
            query_type: 쿼리 타입 (match_all, match, term, range, bool, multi_match, wildcard, regexp)
            query_params: 쿼리 파라미터 (쿼리 타입에 따라 다름)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info(f"OpenSearch 쿼리 생성 요청: {index_name}, {query_type}")
        
        try:
            result = opensearch_client.generate_query(index_name, query_type, query_params or {})
            
            if result.get('error'):
                return {
                    "status": "error",
                    "message": f"쿼리 생성 실패: {result['error']}",
                    "session_id": session_id
                }
            
            import json
            query_json = json.dumps(result.get('generated_query', {}), indent=2, ensure_ascii=False)
            
            return {
                "status": "success",
                "message": f"생성된 쿼리:\n\n쿼리 타입: {result.get('query_type')}\n인덱스: {result.get('index_name')}\n설명: {result.get('description')}\n\n쿼리 JSON:\n```json\n{query_json}\n```",
                "data": result,
                "session_id": session_id
            }
            
        except Exception as e:
            logger.error(f"OpenSearch 쿼리 생성 중 오류: {e}")
            return {
                "status": "error",
                "message": f"쿼리 생성 중 오류 발생: {str(e)}",
                "session_id": session_id
            }

    @mcp.tool()
    def execute_opensearch_query(query: Dict[str, Any], ctx: Context = None) -> Dict[str, Any]:
        """
        생성된 OpenSearch 쿼리를 실행하는 도구
        Args:
            query: 실행할 쿼리 객체 (index와 body 포함)
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        logger.info("OpenSearch 쿼리 실행 요청")
        
        try:
            result = opensearch_client.execute_query(query)
            
            if result.get('error'):
                return {
                    "status": "error",
                    "message": f"쿼리 실행 실패: {result['error']}",
                    "session_id": session_id
                }
            
            results_summary = f"총 결과: {result.get('total_results', 0)}개\n" + \
                             f"반환된 결과: {result.get('returned_results', 0)}개\n" + \
                             f"최고 점수: {result.get('max_score', 0)}\n" + \
                             f"실행 시간: {result.get('took', 0)}ms\n" + \
                             f"타임아웃: {'예' if result.get('timed_out') else '아니오'}\n\n"
            
            if result.get('results'):
                results_detail = "결과 목록:\n" + "\n".join([
                    f"- ID: {r.get('id')}, 점수: {r.get('score', 0):.2f}"
                    for r in result.get('results', [])[:10]  # 처음 10개만 표시
                ])
                if len(result.get('results', [])) > 10:
                    results_detail += f"\n... 및 {len(result.get('results', [])) - 10}개 더"
            else:
                results_detail = "결과가 없습니다."
            
            return {
                "status": "success",
                "message": results_summary + results_detail,
                "data": result,
                "session_id": session_id
            }
            
        except Exception as e:
            logger.error(f"OpenSearch 쿼리 실행 중 오류: {e}")
            return {
                "status": "error",
                "message": f"쿼리 실행 중 오류 발생: {str(e)}",
                "session_id": session_id
            }


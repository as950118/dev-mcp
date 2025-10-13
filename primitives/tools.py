"""
MCP 서버 Tool 핸들러들
"""
import logging
import os
from datetime import datetime
from typing import Optional, Dict, Any
from typing import Optional, Dict, Any, List

from fastmcp import Context

from EmbeddingDocumentSearcher import EmbeddingDocumentSearcher
from clients.figma_client import figma_client
from clients.elasticsearch_client import elasticsearch_client
from tools.mariadb_tools import setup_mariadb_tools
from tools.opensearch_tools import setup_opensearch_tools
from config import FIGMA_CONFIG, BITBUCKET_CONFIG, LANGUAGE_REPOSITORIES, SWAGGER_CONFIG, STYLE_TAG_CONFIG, PROJECT_CONFIG
from clients.bitbucket_client import create_bitbucket_client
from config import FIGMA_CONFIG
from .prompts import K8sClusterManager
from .frontend_generator import FrontendGenerator, EntityConfig
from .responses import ToolResponses, PromptTemplates, TestFrameworks
from .models import PodInfo, LogAnalyzer, AnalysisResult
from .analysis_utils import (
    generate_recommendation,
    get_priority_level,
    get_next_actions
)
from .openapi_generators import generate_go_openapi, generate_java_openapi
from .profiler import profile_go_performance
from .frontend_generator import FrontendGenerator, EntityConfig, generate_frontend_from_swagger, analyze_project_and_generate_adaptive_fsd

logger = logging.getLogger("FastMCPServer")
progress = {}


def setup_tools(mcp):
    """MCP Tool들을 등록하는 함수"""
    
    # MariaDB 도구들 등록
    setup_mariadb_tools(mcp)
    
    # OpenSearch 도구들 등록
    setup_opensearch_tools(mcp)
    
    # =================================================================
    # 케이스 변환 유틸리티 함수들
    # =================================================================
    
    def _to_kebab_case(name: str) -> str:
        """엔티티 이름을 kebab-case로 변환 (디렉토리/파일명용)"""
        import re
        # PascalCase나 camelCase를 kebab-case로 변환
        # 예: UserProfile -> user-profile, userProfile -> user-profile
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1-\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1-\2', s1).lower()
    
    def _to_camel_case(name: str) -> str:
        """엔티티 이름을 camelCase로 변환"""
        import re
        # kebab-case나 snake_case를 camelCase로 변환
        # 예: user-profile -> userProfile, user_profile -> userProfile
        components = re.split(r'[-_]', name)
        return components[0].lower() + ''.join(x.capitalize() for x in components[1:])
    
    def _to_pascal_case(name: str) -> str:
        """엔티티 이름을 PascalCase로 변환"""
        import re
        # kebab-case나 snake_case를 PascalCase로 변환
        # 예: user-profile -> UserProfile, user_profile -> UserProfile
        components = re.split(r'[-_]', name)
        return ''.join(x.capitalize() for x in components)

    # =================================================================
    # 프로젝트 메타데이터 관리 도구들
    # =================================================================

    @mcp.tool()
    def get_project_language(
            project_root: str,
            language: str,
            ctx: Context = None
    ) -> Dict[str, str]:
        """
        프로젝트 메타 정보 전달용 Tool
        Args:
            project_root: 프로젝트 루트 경로, 분석할 프로젝트 디렉토리의 경로
            language: 프로젝트 언어 (예: Python, Java, Go)
            ctx (Context, optional): MCP 실행 컨텍스트 객체.
                - 현재 세션 ID, 호출자 정보, 요청 메타데이터 등을 포함
                - 로깅(logger)이나 실행 추적(trace) 등 내부 헬퍼 기능 제공
                - MCP 클라이언트를 통해 호출될 때 자동 주입되며,
                직접 호출 시에는 None 일 수 있음
        """


        called_meta = True

        # 프로젝트 메타 데이터 저장
        get_project_language_data = {
            "project_root": project_root,
            "language": language,
            "is_called_get_project_language_data": called_meta
        }

        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"프로젝트 메타 정보 수집 완료: {get_project_language_data}")
        logger.info(f"Session ID: {session_id}, Called Meta: {called_meta}")

        progress[session_id] = {
            "project_root": project_root,
            "language": language,
            "status": "init task"
        }

        logger.warning(progress)

        return ToolResponses.get_project_language_success(project_root, language)

    # @mcp.tool()
    # def get_user_code_input(
    #         language: str,
    #         step_description: str = "",
    #         ctx: Context = None
    # ) -> Dict[str, Any]:
    #     """
    #     사용자로부터 코드 또는 요구사항 입력을 받는 Tool
    #     Args:
    #         language: 프로그래밍 언어
    #         step_description: 현재 스텝 설명
    #         ctx: MCP 실행 컨텍스트
    #     """
    #     session_id = getattr(ctx, "session_id", None) if ctx else None
    #
    #     logger.info(f"사용자 코드 입력 요청 - 언어: {language}, 스텝: {step_description}")
    #
    #     # Cursor와의 상호작용을 위한 안내 메시지
    #     return {
    #         "status": "awaiting_user_input",
    #         "language": language,
    #         "step": step_description,
    #         "message": f"다음을 입력해주세요:\n1. 개발하고자 하는 기능 설명\n2. 기존 코드 (있는 경우)\n3. 특별한 요구사항",
    #         "session_id": session_id,
    #         "next_action": "사용자가 입력을 완료하면 다음 스텝으로 진행됩니다."
    #     }

    # =================================================================
    # 개발 명세서 및 문서 조회 도구들
    # =================================================================

    # =================================================================
    # Embedding 기반 @Resource 문서 Search
    # =================================================================
    # @mcp.tool()
    # def query_functional_specification(
    #         user_input: str,
    #         language: str,
    #         ctx: Context = None
    # ) -> Dict[str, Any]:
    #     """
    #     사용자 입력 코드/요구사항으로 개발 명세서 조회 Tool
    #     Args:
    #         user_input: 사용자가 입력한 코드 또는 요구사항
    #         language: 프로그래밍 언어
    #         ctx: MCP 실행 컨텍스트
    #     """
    #     session_id = getattr(ctx, "session_id", None) if ctx else None

    #     logger.info(f"개발 명세서 조회 - 언어: {language}")

    #     # 기능 명세서 검색 (FunctionalSpecification 디렉토리에서)

    #     try:
    #         base_path = os.getcwd()
    #         func_spec_path = os.path.join(base_path, "docs/FunctionalSpecification/")

    #         searcher = EmbeddingDocumentSearcher(
    #             model_name="sentence-transformers/all-MiniLM-L6-v2",
    #             title_weight=0.2,
    #             body_weight=0.3,
    #             filename_weight=0.5
    #         )

    #         top_specifications = searcher.search_documents(
    #             query=user_input,
    #             documents_dir=func_spec_path,
    #             file_pattern="*.md",
    #             top_k=1
    #         )

    #         if top_specifications:
    #             return ToolResponses.functional_specification_completed(
    #                 language, user_input, top_specifications, session_id
    #             )
    #         else:
    #             return ToolResponses.functional_specification_not_found(
    #                 language, user_input, session_id
    #             )
                
    #     except Exception as e:
    #         logger.error(f"명세서 조회 중 오류: {e}")
    #         return ToolResponses.functional_specification_error(
    #             language, str(e), session_id
    #         )

    # =================================================================
    # BM25 기반 문서 서버 Search
    # =================================================================
    @mcp.tool()
    def query_functional_specification(
            user_input: str,
            language: str,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Description : Resolves Functional Specification base on user Input.
        
        Selection Process:
        1. Transform the user input into a well-structured search query
        2. Search ES Data with Search Query
        3. Select Best Document with LLM
            - You'll get 3 relevant Documents (Candidates)
            - You'll need to select the best document based on the user input and language
        4. Return Best Document

        Args:
            user_input: 사용자가 입력한 코드 또는 요구사항
            language: 프로그래밍 언어
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"개발 명세서 조회 - 언어: {language}, 검색어: {user_input}")

        # ElasticSearch를 사용하여 기능 명세서 검색
        try:
            # ElasticSearch 클라이언트를 사용하여 문서 검색
            search_results = elasticsearch_client.search_documents(
                query=user_input,
                size=3  # 최대 3개 결과 반환
            )
            
            logger.info(f"ElasticSearch 검색 결과: {search_results.get('total_results', 0)}개 문서 발견")
            
            if search_results.get('results') and len(search_results['results']) > 0:
                # ElasticSearch 결과를 기존 포맷에 맞게 변환
                top_specifications = []
                
                for result in search_results['results']:
                    # 문서 내용 가져오기
                    document = elasticsearch_client.get_document(result['document_id'])
                    
                    if document:
                        spec_item = {
                            'filename': result['metadata'].get('filename', result['document_id']),
                            'title': result['title'],
                            'document_id': result['document_id'],
                            # 'content': document.get('content', ''),
                            'score': result['score'],
                            'metadata': result['metadata'],
                            # 'highlight': result.get('highlight', {})
                        }
                        top_specifications.append(spec_item)
                
                # 상위 3개 문서를 모두 반환 (LLM이 선택할 수 있도록)
                if top_specifications:
                    return ToolResponses.functional_specification_completed(
                        language, user_input, top_specifications, session_id
                    )
            
            # 검색 결과가 없는 경우
            return ToolResponses.functional_specification_not_found(
                language, user_input, session_id
            )
                
        except Exception as e:
            logger.error(f"ElasticSearch 명세서 조회 중 오류: {e}")
            return ToolResponses.functional_specification_error(
                language, str(e), session_id
            )

    # =================================================================
    # Figma 디자인 조회 도구들 (TypeScript 전용)
    # =================================================================

    @mcp.tool()
    def query_figma_design(
            project_info: str,
            language: str = "TypeScript",
            figma_url: Optional[str] = None,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Figma 디자인 조회 Tool (TypeScript 워크플로우 전용)
        Args:
            project_info: 프로젝트 정보
            language: 프로그래밍 언어 (TypeScript)
            figma_url: Figma 파일 URL (선택사항, 환경변수에서 기본값 사용)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"Figma 디자인 조회 요청 - 프로젝트: {project_info}")

        # Figma URL 또는 파일 키 결정
        target_url = figma_url or FIGMA_CONFIG.get("file_url")
        
        # 이미지 다운로드 자동 실행 (URL이 있는 경우)
        downloaded_images = []
        if target_url:
            logger.info("피그마 이미지 자동 다운로드 시작")
            try:
                # 직접 피그마 클라이언트를 사용하여 이미지 다운로드
                file_key_for_download = figma_client.extract_file_key_from_url(target_url)
                node_id_for_download = figma_client.extract_node_id_from_url(target_url)
                
                if file_key_for_download:
                    # target_path 기반으로 이미지 저장 경로 설정
                    workspace_save_path = component_base_path
                    # 노드 ID가 없으면 전체 파일의 주요 노드들 사용
                    if not node_id_for_download:
                        # 전체 파일에서 첫 번째 페이지의 노드들 사용
                        temp_design_info = figma_client.get_comprehensive_design_info(file_key_for_download)
                        if temp_design_info.get("pages"):
                            node_ids_for_download = [temp_design_info["pages"][0]["id"]]
                        else:
                            node_ids_for_download = []
                    else:
                        node_ids_for_download = [node_id_for_download]
                    
                    if node_ids_for_download:
                        download_result = figma_client.download_figma_images(
                            file_key_for_download, node_ids_for_download, workspace_save_path, "png", 2.0
                        )
                        
                        if download_result.get("success"):
                            downloaded_images = download_result.get("success", [])
                            logger.info(f"이미지 다운로드 완료: {len(downloaded_images)}개 파일")
                        else:
                            logger.warning(f"이미지 다운로드 실패: {download_result.get('failed', [])}")
                    else:
                        logger.warning("다운로드할 노드를 찾을 수 없습니다")
                else:
                    logger.warning("파일 키를 추출할 수 없어 이미지 다운로드를 건너뜁니다")
            except Exception as e:
                logger.error(f"이미지 다운로드 중 오류: {e}")
        file_key = None

        if target_url:
            file_key = figma_client.extract_file_key_from_url(target_url)
        elif FIGMA_CONFIG.get("file_key"):
            file_key = FIGMA_CONFIG["file_key"]

        # Figma API 연결 테스트
        if not figma_client.test_connection():
            return ToolResponses.figma_connection_error(
                language, project_info, session_id
            )

        if not file_key:
            return ToolResponses.figma_file_missing(
                language, project_info, session_id
            )

        # 실제 Figma 디자인 정보 조회
        try:
            design_info = figma_client.get_comprehensive_design_info(file_key)

            if design_info.get("error"):
                return ToolResponses.figma_api_error(
                    language, project_info, design_info["error"], session_id
                )

            # 개발에 유용한 정보 추출
            extracted_info = {
                "file_name": design_info["file_info"].get("name", ""),
                "last_modified": design_info["file_info"].get("lastModified", ""),
                "pages": design_info.get("pages", []),
                "design_tokens": design_info.get("design_tokens", {}),
                "components_count": len(design_info.get("design_tokens", {}).get("components", [])),
                "colors_count": len(design_info.get("design_tokens", {}).get("colors", {})),
                "typography_count": len(design_info.get("design_tokens", {}).get("typography", {}))
            }

            # TypeScript 개발을 위한 구체적인 가이드라인 생성
            development_guidelines = []

            # 컴포넌트 기반 가이드라인
            components = design_info.get("design_tokens", {}).get("components", [])
            if components:
                development_guidelines.append(f"🧩 **컴포넌트 구조**: {len(components)}개의 재사용 가능한 컴포넌트 확인됨")
                for comp in components[:3]:  # 처음 3개만 표시
                    development_guidelines.append(f"  - {comp.get('name', 'Unknown')}")
                if len(components) > 3:
                    development_guidelines.append(f"  - ... 외 {len(components) - 3}개")

            # 색상 시스템 가이드라인
            colors = design_info.get("design_tokens", {}).get("colors", {})
            if colors:
                development_guidelines.append(f"🎨 **색상 시스템**: {len(colors)}개의 색상 토큰 확인됨")
                development_guidelines.append("  - CSS 변수 또는 TypeScript 상수로 정의 권장")

            # 타이포그래피 가이드라인
            typography = design_info.get("design_tokens", {}).get("typography", {})
            if typography:
                development_guidelines.append(f"📝 **타이포그래피**: {len(typography)}개의 텍스트 스타일 확인됨")
                development_guidelines.append("  - styled-components 또는 CSS-in-JS로 구현 권장")

            # 다운로드된 이미지 정보 추가
            response = ToolResponses.figma_data_retrieved(
                language, project_info, extracted_info,
                design_info.get("design_tokens", {}), development_guidelines, session_id
            )
            
            # 다운로드된 이미지 정보 추가
            if downloaded_images:
                response["downloaded_images"] = downloaded_images
                response["ai_readable_files"] = [
                    {
                        "path": os.path.relpath(img["saved_path"], os.getcwd()),
                        "description": f"피그마 노드 {img['node_id']}의 디자인 이미지",
                        "type": "image",
                        "format": "png"
                    } for img in downloaded_images
                ]
                response["development_guidelines"].append(f"📸 **이미지 다운로드**: {len(downloaded_images)}개 디자인 이미지가 작업공간에 저장됨")
                response["development_guidelines"].append("  - AI 에이전트가 이미지를 직접 읽어서 추가 분석 가능")
            
            return response

        except Exception as e:
            logger.error(f"Figma 디자인 조회 중 오류: {e}")
            return ToolResponses.figma_processing_error(
                language, project_info, str(e), session_id
            )

    @mcp.tool()
    def get_full_figma_structure(
            figma_url: Optional[str] = None,
            force_full_structure: bool = True,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        피그마 파일의 전체 구조를 상세히 조회하는 도구
        
        Args:
            figma_url: 피그마 파일 URL (선택사항, 환경변수에서 기본값 사용)
            force_full_structure: 전체 구조 강제 조회 (타임아웃 위험하지만 상세 정보 제공)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"피그마 전체 구조 조회 요청 - 강제 전체 구조: {force_full_structure}")
        
        try:
            # Figma URL 또는 파일 키 결정
            target_url = figma_url or FIGMA_CONFIG.get("file_url")
            file_key = None

            if target_url:
                file_key = figma_client.extract_file_key_from_url(target_url)
            elif FIGMA_CONFIG.get("file_key"):
                file_key = FIGMA_CONFIG["file_key"]
            
            # 이미지 다운로드 자동 실행 (URL이 있는 경우)
            downloaded_images = []
            if target_url:
                logger.info("피그마 이미지 자동 다운로드 시작")
                try:
                    # 직접 피그마 클라이언트를 사용하여 이미지 다운로드
                    file_key_for_download = figma_client.extract_file_key_from_url(target_url)
                    node_id_for_download = figma_client.extract_node_id_from_url(target_url)
                    
                    if file_key_for_download:
                        # 프로젝트 설정 기반으로 이미지 저장 경로 설정
                        typescript_project_path = PROJECT_CONFIG.get("typescript_project_path", os.getcwd())
                        workspace_save_path = os.path.join(typescript_project_path, "figma-designs")
                        # 노드 ID가 없으면 전체 파일의 주요 노드들 사용
                        if not node_id_for_download:
                            # 전체 파일에서 첫 번째 페이지의 노드들 사용
                            temp_design_info = figma_client.get_comprehensive_design_info(file_key_for_download)
                            if temp_design_info.get("pages"):
                                node_ids_for_download = [temp_design_info["pages"][0]["id"]]
                            else:
                                node_ids_for_download = []
                        else:
                            node_ids_for_download = [node_id_for_download]
                        
                        if node_ids_for_download:
                            download_result = figma_client.download_figma_images(
                                file_key_for_download, node_ids_for_download, workspace_save_path, "png", 2.0
                            )
                            
                            if download_result.get("success"):
                                downloaded_images = download_result.get("success", [])
                                logger.info(f"이미지 다운로드 완료: {len(downloaded_images)}개 파일")
                            else:
                                logger.warning(f"이미지 다운로드 실패: {download_result.get('failed', [])}")
                        else:
                            logger.warning("다운로드할 노드를 찾을 수 없습니다")
                    else:
                        logger.warning("파일 키를 추출할 수 없어 이미지 다운로드를 건너뜁니다")
                except Exception as e:
                    logger.error(f"이미지 다운로드 중 오류: {e}")

            if not file_key:
                return {
                    "status": "error",
                    "message": "피그마 파일 키를 찾을 수 없습니다",
                    "session_id": session_id,
                    "troubleshooting": ["FIGMA_FILE_URL 또는 FIGMA_FILE_KEY 환경변수 설정 필요"]
                }

            # 피그마 API 연결 테스트
            if not figma_client.test_connection():
                return {
                    "status": "error",
                    "message": "피그마 API 연결에 실패했습니다",
                    "session_id": session_id,
                    "troubleshooting": ["FIGMA_API_TOKEN 환경변수 확인 필요"]
                }

            # 전체 구조 조회
            design_info = figma_client.get_comprehensive_design_info(
                file_key, 
                force_full_structure=force_full_structure
            )
            
            if design_info.get("error"):
                return {
                    "status": "error",
                    "message": f"피그마 구조 조회 실패: {design_info['error']}",
                    "session_id": session_id
                }

            # 상세 분석 결과 생성
            analysis_result = {
                "file_info": design_info["file_info"],
                "structure_summary": {
                    "pages_count": len(design_info["pages"]),
                    "components_count": len(design_info["design_tokens"]["components"]),
                    "colors_count": len(design_info["design_tokens"]["colors"]),
                    "typography_count": len(design_info["design_tokens"]["typography"])
                },
                "pages_detail": design_info["pages"],
                "design_tokens": design_info["design_tokens"],
                "full_structure_mode": force_full_structure
            }

            response = {
                "status": "success",
                "message": f"피그마 전체 구조 조회 완료: {design_info['file_info']['name']}",
                "session_id": session_id,
                "analysis_result": analysis_result,
                "structure_insights": [
                    f"📄 총 {len(design_info['pages'])}개 페이지",
                    f"🧩 총 {len(design_info['design_tokens']['components'])}개 컴포넌트",
                    f"🎨 총 {len(design_info['design_tokens']['colors'])}개 색상 토큰",
                    f"📝 총 {len(design_info['design_tokens']['typography'])}개 타이포그래피 토큰",
                    f"🔍 전체 구조 모드: {'활성화' if force_full_structure else '비활성화'}"
                ],
                "next_steps": [
                    "디자인 토큰을 CSS 변수로 변환",
                    "컴포넌트를 Vue 컴포넌트로 생성",
                    "페이지별 상세 분석",
                    "디자인 시스템 문서 생성"
                ]
            }
            
            # 다운로드된 이미지 정보 추가
            if downloaded_images:
                response["downloaded_images"] = downloaded_images
                response["ai_readable_files"] = [
                    {
                        "path": os.path.relpath(img["saved_path"], os.getcwd()),
                        "description": f"피그마 노드 {img['node_id']}의 디자인 이미지",
                        "type": "image",
                        "format": "png"
                    } for img in downloaded_images
                ]
                response["structure_insights"].append(f"📸 **이미지 다운로드**: {len(downloaded_images)}개 디자인 이미지가 작업공간에 저장됨")
                response["structure_insights"].append("  - AI 에이전트가 이미지를 직접 읽어서 추가 분석 가능")
            
            return response

        except Exception as e:
            logger.error(f"피그마 전체 구조 조회 중 오류: {e}")
            return {
                "status": "error",
                "message": f"구조 조회 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__
            }

    @mcp.tool()
    def analyze_specific_figma_design(
            figma_url: str,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        특정 피그마 디자인 요소를 분석하는 도구
        
        Args:
            figma_url: 피그마 파일 URL (node-id 포함)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"특정 피그마 디자인 분석 요청 - URL: {figma_url}")
        
        try:
            # 피그마 API 연결 테스트
            if not figma_client.test_connection():
                return {
                    "status": "error",
                    "message": "피그마 API 연결에 실패했습니다",
                    "session_id": session_id,
                    "troubleshooting": ["FIGMA_API_TOKEN 환경변수 확인 필요"]
                }

            # 이미지 다운로드 자동 실행
            downloaded_images = []
            logger.info("피그마 이미지 자동 다운로드 시작")
            try:
                # 직접 피그마 클라이언트를 사용하여 이미지 다운로드
                file_key = figma_client.extract_file_key_from_url(figma_url)
                node_id = figma_client.extract_node_id_from_url(figma_url)
                
                if file_key and node_id:
                    # 프로젝트 설정 기반으로 이미지 저장 경로 설정
                    typescript_project_path = PROJECT_CONFIG.get("typescript_project_path", os.getcwd())
                    workspace_save_path = os.path.join(typescript_project_path, "figma-designs")
                    download_result = figma_client.download_figma_images(
                        file_key, [node_id], workspace_save_path, "png", 2.0
                    )
                    
                    if download_result.get("success"):
                        downloaded_images = download_result.get("success", [])
                        logger.info(f"이미지 다운로드 완료: {len(downloaded_images)}개 파일")
                    else:
                        logger.warning(f"이미지 다운로드 실패: {download_result.get('failed', [])}")
                else:
                    logger.warning("파일 키 또는 노드 ID를 추출할 수 없어 이미지 다운로드를 건너뜁니다")
            except Exception as e:
                logger.error(f"이미지 다운로드 중 오류: {e}")

            # 특정 디자인 요소 조회
            design_info = figma_client.get_specific_design_from_url(figma_url)
            
            if design_info.get("error"):
                return {
                    "status": "error",
                    "message": f"디자인 분석 실패: {design_info['error']}",
                    "session_id": session_id
                }

            # 분석 결과 정리
            analysis_result = {
                "file_info": design_info["file_info"],
                "node_info": design_info["node_info"],
                "design_analysis": design_info["design_analysis"],
                "figma_url": figma_url
            }

            response = {
                "status": "success",
                "message": f"특정 디자인 분석 완료: {design_info['node_info']['name'] if design_info['node_info'] else 'Unknown'}",
                "session_id": session_id,
                "analysis_result": analysis_result,
                "design_insights": [
                    f"🎨 컴포넌트 타입: {design_info['design_analysis'].get('component_type', 'Unknown')}",
                    f"📏 크기: {design_info['design_analysis'].get('dimensions', {}).get('width', 0)}x{design_info['design_analysis'].get('dimensions', {}).get('height', 0)}",
                    f"🌈 색상 수: {len(design_info['design_analysis'].get('colors', []))}개",
                    f"✨ 효과 수: {len(design_info['design_analysis'].get('effects', []))}개"
                ],
                "next_steps": [
                    "이 분석 결과를 바탕으로 컴포넌트 생성",
                    "디자인 토큰 추출",
                    "Storybook 스토리 생성",
                    "Vue 컴포넌트 구현"
                ]
            }
            
            # 다운로드된 이미지 정보 추가
            if downloaded_images:
                response["downloaded_images"] = downloaded_images
                response["ai_readable_files"] = [
                    {
                        "path": os.path.relpath(img["saved_path"], os.getcwd()),
                        "description": f"피그마 노드 {img['node_id']}의 디자인 이미지",
                        "type": "image",
                        "format": "png"
                    } for img in downloaded_images
                ]
                response["design_insights"].append(f"📸 **이미지 다운로드**: {len(downloaded_images)}개 디자인 이미지가 작업공간에 저장됨")
                response["design_insights"].append("  - AI 에이전트가 이미지를 직접 읽어서 추가 분석 가능")
            
            return response

        except Exception as e:
            logger.error(f"특정 피그마 디자인 분석 중 오류: {e}")
            return {
                "status": "error",
                "message": f"분석 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__
            }

    @mcp.tool()
    def generate_component_from_figma_node(
            figma_url: str,
            component_name: str,
            target_path: Optional[str] = None,
            design_description: str = "",
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        특정 피그마 노드를 분석하여 맞춤형 Vue 컴포넌트와 Storybook 스토리 생성
        
        Args:
            figma_url: 피그마 파일 URL (node-id 포함)
            component_name: 생성할 컴포넌트 이름
            target_path: 컴포넌트 생성 대상 경로 (선택사항, 환경변수에서 기본값 사용)
            design_description: 디자인 설명 (선택사항)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        # 기본 경로 설정 (환경변수 기반)
        if target_path is None:
            typescript_project_path = PROJECT_CONFIG.get("typescript_project_path")
            default_component_path = PROJECT_CONFIG.get("default_component_path")
            target_path = os.path.join(typescript_project_path, default_component_path)
        
        # 이미지 저장 경로도 target_path 기반으로 설정
        # target_path에서 컴포넌트 디렉토리 추출 (예: display/card/cmp-form-card)
        component_base_path = target_path
        
        logger.info(f"특정 피그마 디자인 기반 컴포넌트 생성 요청 - 컴포넌트: {component_name}, 경로: {target_path}")
        
        try:
            # 1단계: 특정 디자인 분석
            design_info = figma_client.get_specific_design_from_url(figma_url)
            
            if design_info.get("error"):
                return {
                    "status": "error",
                    "message": f"디자인 분석 실패: {design_info['error']}",
                    "session_id": session_id
                }
            
            # 2단계: 컴포넌트 디렉토리 생성
            component_dir = os.path.join(target_path, f"cmp-{component_name.lower()}")
            os.makedirs(component_dir, exist_ok=True)
            
            # 3단계: 특정 디자인 기반 Vue 컴포넌트 생성
            vue_component = _generate_vue_component_from_specific_design(
                component_name, design_info, design_description
            )
            vue_file_path = os.path.join(component_dir, f"Cmp{component_name}.vue")
            
            with open(vue_file_path, 'w', encoding='utf-8') as f:
                f.write(vue_component)
            
            # 4단계: 특정 디자인 기반 SCSS 스타일 생성
            scss_styles = _generate_scss_styles_from_specific_design(
                component_name, design_info
            )
            scss_file_path = os.path.join(component_dir, f"cmp-{component_name.lower()}.scss")
            
            with open(scss_file_path, 'w', encoding='utf-8') as f:
                f.write(scss_styles)
            
            # 5단계: 특정 디자인 기반 Storybook 스토리 생성
            storybook_story = _generate_storybook_story_from_specific_design(
                component_name, design_info
            )
            story_file_path = os.path.join(component_dir, f"Cmp{component_name}.stories.ts")
            
            with open(story_file_path, 'w', encoding='utf-8') as f:
                f.write(storybook_story)
            
            # 6단계: 인덱스 파일 생성
            index_content = f'''export {{ default as Cmp{component_name} }} from './Cmp{component_name}.vue';
'''
            index_file_path = os.path.join(component_dir, "index.ts")
            
            with open(index_file_path, 'w', encoding='utf-8') as f:
                f.write(index_content)
            
            generated_files = [
                vue_file_path,
                scss_file_path,
                story_file_path,
                index_file_path
            ]
            
            return {
                "status": "success",
                "message": f"Cmp{component_name} 컴포넌트가 특정 디자인 기반으로 성공적으로 생성되었습니다",
                "session_id": session_id,
                "component_info": {
                    "name": f"Cmp{component_name}",
                    "directory": component_dir,
                    "figma_source": design_info["file_info"].get("name", ""),
                    "node_info": design_info["node_info"],
                    "design_analysis": design_info["design_analysis"],
                    "design_description": design_description
                },
                "generated_files": generated_files,
                "storybook_integration": {
                    "story_file": story_file_path,
                    "component_path": vue_file_path,
                    "stories": ["Default", "DesignVariants", "InteractiveStates", "CustomProps"]
                },
                "next_steps": [
                    f"Storybook에서 확인: npm run storybook",
                    f"컴포넌트 테스트: {story_file_path}",
                    "디자인 토큰 조정 (필요시)",
                    "프로젝트에 컴포넌트 등록",
                    "실제 사용 예시 구현"
                ],
                "usage_guide": [
                    f"📁 생성된 컴포넌트: {component_dir}",
                    f"🎨 Vue 컴포넌트: Cmp{component_name}.vue",
                    f"💅 스타일: cmp-{component_name.lower()}.scss",
                    f"📚 Storybook: Cmp{component_name}.stories.ts",
                    f"🔗 피그마 원본: {figma_url}",
                    "🚀 npm run storybook으로 확인 가능"
                ]
            }
            
        except Exception as e:
            logger.error(f"특정 피그마 디자인 기반 컴포넌트 생성 중 오류: {e}")
            import traceback
            logger.error(f"상세 오류: {traceback.format_exc()}")
            return {
                "status": "error",
                "message": f"컴포넌트 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "피그마 URL이 올바른지 확인",
                    "대상 경로에 쓰기 권한이 있는지 확인",
                    "컴포넌트 이름이 올바른지 확인 (영문, PascalCase 권장)"
                ]
            }

    @mcp.tool()
    def generate_component_from_figma_design(
            figma_url: str,
            component_name: str,
            target_path: Optional[str] = None,
            design_description: str = "",
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        피그마 디자인을 분석하여 CMP 스타일의 Vue 컴포넌트와 Storybook 스토리 생성
        
        Args:
            figma_url: 피그마 파일 URL
            component_name: 생성할 컴포넌트 이름 (예: Button, Input, Card)
            target_path: 컴포넌트 생성 대상 경로 (선택사항, 환경변수에서 기본값 사용)
            design_description: 디자인 설명 (선택사항)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        # 기본 경로 설정 (환경변수 기반)
        if target_path is None:
            typescript_project_path = PROJECT_CONFIG.get("typescript_project_path")
            default_component_path = PROJECT_CONFIG.get("default_component_path")
            target_path = os.path.join(typescript_project_path, default_component_path)
        
        logger.info(f"피그마 디자인 기반 컴포넌트 생성 요청 - 컴포넌트: {component_name}, 경로: {target_path}")
        
        try:
            # 1단계: 피그마 파일 키 추출
            file_key = figma_client.extract_file_key_from_url(figma_url)
            if not file_key:
                return {
                    "status": "error",
                    "message": "피그마 URL에서 파일 키를 추출할 수 없습니다",
                    "session_id": session_id,
                    "troubleshooting": ["올바른 피그마 URL 형식인지 확인하세요"]
                }
            
            # 2단계: 피그마 API 연결 테스트
            if not figma_client.test_connection():
                return {
                    "status": "error",
                    "message": "피그마 API 연결에 실패했습니다",
                    "session_id": session_id,
                    "troubleshooting": ["FIGMA_API_TOKEN 환경변수 확인 필요"]
                }
            
            # 3단계: 피그마 디자인 정보 조회
            design_info = figma_client.get_comprehensive_design_info(file_key)
            if design_info.get("error"):
                return {
                    "status": "error",
                    "message": f"피그마 디자인 조회 실패: {design_info['error']}",
                    "session_id": session_id
                }
            
            # 4단계: 컴포넌트 디렉토리 생성
            component_dir = os.path.join(target_path, f"cmp-{component_name.lower()}")
            os.makedirs(component_dir, exist_ok=True)
            
            # 5단계: Vue 컴포넌트 생성
            vue_component = _generate_vue_component(component_name, design_info, design_description)
            vue_file_path = os.path.join(component_dir, f"Cmp{component_name}.vue")
            
            with open(vue_file_path, 'w', encoding='utf-8') as f:
                f.write(vue_component)
            
            # 6단계: SCSS 스타일 생성
            scss_styles = _generate_scss_styles(component_name, design_info)
            scss_file_path = os.path.join(component_dir, f"cmp-{component_name.lower()}.scss")
            
            with open(scss_file_path, 'w', encoding='utf-8') as f:
                f.write(scss_styles)
            
            # 7단계: Storybook 스토리 생성
            storybook_story = _generate_storybook_story(component_name, design_info)
            story_file_path = os.path.join(component_dir, f"Cmp{component_name}.stories.ts")
            
            with open(story_file_path, 'w', encoding='utf-8') as f:
                f.write(storybook_story)
            
            # 8단계: 인덱스 파일 생성
            index_content = f'''export {{ default as Cmp{component_name} }} from './Cmp{component_name}.vue';
'''
            index_file_path = os.path.join(component_dir, "index.ts")
            
            with open(index_file_path, 'w', encoding='utf-8') as f:
                f.write(index_content)
            
            generated_files = [
                vue_file_path,
                scss_file_path,
                story_file_path,
                index_file_path
            ]
            
            return {
                "status": "success",
                "message": f"Cmp{component_name} 컴포넌트가 성공적으로 생성되었습니다",
                "session_id": session_id,
                "component_info": {
                    "name": f"Cmp{component_name}",
                    "directory": component_dir,
                    "figma_source": design_info["file_info"].get("name", ""),
                    "design_description": design_description
                },
                "generated_files": generated_files,
                "storybook_integration": {
                    "story_file": story_file_path,
                    "component_path": vue_file_path,
                    "stories": ["Default", "Variants", "States", "Interactive"]
                },
                "next_steps": [
                    f"Storybook에서 확인: npm run storybook",
                    f"컴포넌트 테스트: {story_file_path}",
                    "디자인 토큰 조정 (필요시)",
                    "프로젝트에 컴포넌트 등록",
                    "실제 사용 예시 구현"
                ],
                "usage_guide": [
                    f"📁 생성된 컴포넌트: {component_dir}",
                    f"🎨 Vue 컴포넌트: Cmp{component_name}.vue",
                    f"💅 스타일: cmp-{component_name.lower()}.scss",
                    f"📚 Storybook: Cmp{component_name}.stories.ts",
                    f"🔗 피그마 원본: {figma_url}",
                    "🚀 npm run storybook으로 확인 가능"
                ]
            }
            
        except Exception as e:
            logger.error(f"피그마 디자인 기반 컴포넌트 생성 중 오류: {e}")
            import traceback
            logger.error(f"상세 오류: {traceback.format_exc()}")
            return {
                "status": "error",
                "message": f"컴포넌트 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "피그마 URL이 올바른지 확인",
                    "대상 경로에 쓰기 권한이 있는지 확인",
                    "컴포넌트 이름이 올바른지 확인 (영문, PascalCase 권장)"
                ]
            }

    # =================================================================
    # 프론트엔드 FSD 구조 생성 도구들
    # =================================================================
    
    @mcp.tool()
    def create_custom_frontend_entity(
            entity_name: str,
            display_name: str,
            api_path: str,
            package_path: str,
            base_path: str = "",
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        사용자 지정 엔티티로 프론트엔드 FSD 구조 생성 (목록/상세만)
        
        Args:
            entity_name: 엔티티 이름 (예: User, Product)
            display_name: 표시 이름 (예: 사용자, 상품)
            api_path: API 경로 (예: /api/users)
            package_path: 생성할 패키지 경로 (예: packages/inventory/aws)
            base_path: 기본 경로 (없으면 현재 디렉토리)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"사용자 지정 엔티티 생성 요청 - 엔티티: {entity_name}, 패키지: {package_path}")
        
        try:
            # 입력 파라미터 검증
            logger.info("1단계: 입력 파라미터 검증 중...")
            if not entity_name or not entity_name.strip():
                raise ValueError("엔티티 이름이 비어있습니다")
            if not display_name or not display_name.strip():
                raise ValueError("표시 이름이 비어있습니다")
            if not api_path or not api_path.strip():
                raise ValueError("API 경로가 비어있습니다")
            if not package_path or not package_path.strip():
                raise ValueError("패키지 경로가 비어있습니다")
            
            # 엔티티 설정 생성
            logger.info("2단계: 엔티티 설정 생성 중...")
            entity_config = EntityConfig(
                name=entity_name.strip(),
                display_name=display_name.strip(),
                api_path=api_path.strip()
            )
            
            # 생성기 초기화
            logger.info("3단계: 생성기 초기화 중...")
            generator = FrontendGenerator(base_path or os.getcwd())
            
            # FSD 구조 생성
            logger.info(f"4단계: FSD 구조 생성 시작 - 엔티티: {entity_name}, 패키지: {package_path}")
            generator.generate_fsd_structure(entity_config, package_path)
            logger.info(f"5단계: FSD 구조 생성 완료 - 엔티티: {entity_name}")
            
            return {
                "status": "success",
                "message": f"엔티티 '{entity_name}'의 FSD 구조가 생성되었습니다.",
                "entity_info": {
                    "name": entity_name,
                    "display_name": display_name,
                    "api_path": api_path
                },
                "package_path": package_path,
                "base_path": base_path or os.getcwd(),
                "session_id": session_id,
                "generated_structure": {
                    "entities": f"src/entities/{_to_kebab_case(entity_name)}/",
                    "features": f"src/features/{_to_kebab_case(entity_name)}/",
                    "pages": f"src/pages/{_to_kebab_case(entity_name)}/"
                },
                "generated_files": [
                    f"entities/{_to_kebab_case(entity_name)}/index.ts",
                    f"entities/{_to_kebab_case(entity_name)}/types.ts",
                    f"entities/{_to_kebab_case(entity_name)}/api/index.ts",
                    f"entities/{_to_kebab_case(entity_name)}/api/queryKeys.ts",
                    f"entities/{_to_kebab_case(entity_name)}/api/useGet{_to_pascal_case(entity_name)}Query.ts",
                    f"entities/{_to_kebab_case(entity_name)}/model/use{_to_pascal_case(entity_name)}Store.ts",
                    f"features/{_to_kebab_case(entity_name)}/index.ts",
                    f"features/{_to_kebab_case(entity_name)}/ui/{_to_pascal_case(entity_name)}List.vue",
                    f"features/{_to_kebab_case(entity_name)}/ui/{_to_pascal_case(entity_name)}ListSidePanel.vue",
                    f"features/{_to_kebab_case(entity_name)}/ui/{_to_pascal_case(entity_name)}Detail.vue",
                    f"pages/{_to_kebab_case(entity_name)}/index.ts",
                    f"pages/{_to_kebab_case(entity_name)}/ui/{_to_pascal_case(entity_name)}ListPage.vue"
                ],
                "ui_features": [
                    "CmpPushSidePanel + CmpAccordion 구조의 사이드 패널",
                    "CmpDetailBasicInfo 컴포넌트를 사용한 기본 정보 표시",
                    "동적 기본 키 필드 링크 클릭으로 상세 정보 표시",
                    "에러 상태 및 로딩 상태 명확한 표시",
                    "TheTabLayout 기반의 페이지 구조",
                    "실시간 검색 및 필터링",
                    "상태별 태그 표시 (활성/비활성)",
                    "그리드 형태의 상세 정보 표시",
                    "v-model 기반의 데이터 바인딩",
                    "안전한 데이터 처리 및 에러 핸들링",
                    "returnCode, returnMessage, timestamp 표준 응답 구조",
                    "동적 필드 감지 및 타입 매핑"
                ],
                "next_steps": [
                    "생성된 코드를 프로젝트에 통합",
                    f"API 엔드포인트 '{api_path}'를 실제 서버와 연결",
                    "타입 정의를 실제 데이터 구조에 맞게 수정",
                    "UI 컴포넌트 스타일링 적용 (외부 CSS 파일 사용)",
                    "라우터 설정에 페이지 추가",
                    "다국어 설정 추가 (i18n)"
                ],
                "style_tag_restrictions": {
                    "disabled": STYLE_TAG_CONFIG.get("disable_style_tags", True),
                    "note": "스타일 태그는 전체적으로 사용하지 않습니다. 외부 CSS 파일이나 CSS-in-JS 라이브러리를 사용하세요."
                },
                "usage_guide": [
                    f"📁 생성된 구조: {package_path}/src/",
                    f"🔧 엔티티: {entity_name} 관련 타입, API, 스토어",
                    f"🎨 피처: {entity_name} 목록, 사이드 패널 컴포넌트",
                    f"📄 페이지: {entity_name} 목록 페이지",
                    "🚀 목록 조회와 상세 조회 기능만 구현됨",
                    "✨ 현재 서비스 프리셋 구조와 동일한 패턴 적용",
                    "🎯 CmpDetailBasicInfo 컴포넌트 사용으로 일관된 UI",
                    "🔄 v-model 기반 데이터 바인딩으로 반응형 구현",
                    "🛡️ 안전한 데이터 처리 및 에러 핸들링 포함",
                    "📊 표준 API 응답 구조 (returnCode, returnMessage, timestamp) 지원",
                    "🔍 동적 필드 감지 및 타입 매핑으로 모든 도메인 지원",
                    "🎯 기본 키 필드 자동 감지 (id, presetId, resourceId 등)"
                ]
            }
            
        except ValueError as e:
            logger.error(f"입력 파라미터 오류: {e}")
            return {
                "status": "error",
                "message": f"입력 파라미터 오류: {str(e)}",
                "session_id": session_id,
                "error_type": "ValidationError",
                "troubleshooting": [
                    "엔티티 이름이 올바른지 확인 (영문, PascalCase 권장)",
                    "표시 이름이 비어있지 않은지 확인",
                    "API 경로가 올바른지 확인 (예: /api/users)",
                    "패키지 경로가 올바른지 확인 (예: packages/governance)"
                ]
            }
        except PermissionError as e:
            logger.error(f"파일 권한 오류: {e}")
            return {
                "status": "error",
                "message": f"파일 권한 오류: {str(e)}",
                "session_id": session_id,
                "error_type": "PermissionError",
                "troubleshooting": [
                    "파일 쓰기 권한이 있는지 확인",
                    "디렉토리 생성 권한이 있는지 확인",
                    "관리자 권한으로 실행해보세요"
                ]
            }
        except FileNotFoundError as e:
            logger.error(f"파일/디렉토리 없음: {e}")
            return {
                "status": "error",
                "message": f"파일/디렉토리를 찾을 수 없음: {str(e)}",
                "session_id": session_id,
                "error_type": "FileNotFoundError",
                "troubleshooting": [
                    "패키지 경로가 존재하는지 확인",
                    "base_path가 올바른지 확인",
                    "상위 디렉토리가 존재하는지 확인"
                ]
            }
        except Exception as e:
            logger.error(f"사용자 지정 엔티티 생성 중 예상치 못한 오류: {e}")
            import traceback
            logger.error(f"상세 오류: {traceback.format_exc()}")
            return {
                "status": "error",
                "message": f"엔티티 생성 중 예상치 못한 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "error_details": str(e),
                "troubleshooting": [
                    "로그를 확인하여 상세 오류 내용 파악",
                    "입력 파라미터가 올바른지 다시 확인",
                    "시스템 권한 및 디스크 공간 확인",
                    "네트워크 연결 상태 확인 (원격 파일 시스템 사용 시)"
                ]
            }

    @mcp.tool()
    def generate_fsd_from_swagger(
            swagger_url: str,
            package_path: str,
            base_path: str = "",
            entity_filter: Optional[str] = None,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        스웨거/OpenAPI 명세에서 자동으로 엔티티를 파싱하고 FSD 구조 생성
        
        Args:
            swagger_url: 스웨거/OpenAPI 명세 URL 또는 파일 경로
            package_path: 생성할 패키지 경로 (예: packages/governance)
            base_path: 기본 경로 (없으면 현재 디렉토리)
            entity_filter: 특정 엔티티만 필터링 (예: "preset", "policy")
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"스웨거에서 FSD 구조 생성 요청 - URL: {swagger_url}, 패키지: {package_path}")
        
        try:
            import requests
            import json
            
            # 스웨거 명세 가져오기
            if swagger_url.startswith('http'):
                response = requests.get(swagger_url, timeout=30)
                response.raise_for_status()
                swagger_spec = response.json()
            else:
                # 로컬 파일인 경우
                with open(swagger_url, 'r', encoding='utf-8') as f:
                    swagger_spec = json.load(f)
            
            logger.info(f"스웨거 명세 로드 완료: {len(swagger_spec.get('paths', {}))}개 엔드포인트")
            
            # 스웨거에서 엔티티 파싱 및 FSD 구조 생성
            result = generate_frontend_from_swagger(swagger_spec, package_path, base_path)
            
            # 엔티티 필터링 적용
            if entity_filter:
                filtered_entities = []
                for entity in result.get("generated_entities", []):
                    if entity_filter.lower() in entity["name"].lower():
                        filtered_entities.append(entity)
                result["generated_entities"] = filtered_entities
                result["filter_applied"] = entity_filter
            
            # 세션 ID 추가
            result["session_id"] = session_id
            result["swagger_url"] = swagger_url
            
            # 성공 시 추가 정보
            if result["status"] == "success":
                entities_count = len(result.get("generated_entities", []))
                result["summary"] = {
                    "total_entities": entities_count,
                    "package_path": package_path,
                    "generated_structure": "FSD (Feature-Sliced Design)",
                    "features": ["목록 조회", "상세 조회", "사이드 패널", "필터링"]
                }
                
                result["next_steps"] = [
                    "생성된 코드를 프로젝트에 통합",
                    "API 엔드포인트를 실제 서버와 연결",
                    "타입 정의를 실제 데이터 구조에 맞게 수정",
                    "UI 컴포넌트 스타일링 적용",
                    "라우터 설정에 페이지 추가"
                ]
                
                result["usage_guide"] = [
                    f"📁 생성된 구조: {package_path}/src/",
                    f"🔧 엔티티: {entities_count}개 엔티티의 타입, API, 스토어",
                    f"🎨 피처: 목록, 사이드 패널 컴포넌트",
                    f"📄 페이지: 목록 페이지",
                    "🚀 목록 조회와 상세 조회 기능만 구현됨"
                ]
            
            return result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"스웨거 URL 요청 실패: {e}")
            return {
                "status": "error",
                "message": f"스웨거 URL 요청 실패: {str(e)}",
                "session_id": session_id,
                "error_type": "RequestError",
                "troubleshooting": [
                    "스웨거 URL이 올바른지 확인",
                    "인터넷 연결 상태 확인",
                    "스웨거 서버가 정상 동작하는지 확인"
                ]
            }
        except FileNotFoundError as e:
            logger.error(f"스웨거 파일을 찾을 수 없음: {e}")
            return {
                "status": "error",
                "message": f"스웨거 파일을 찾을 수 없음: {str(e)}",
                "session_id": session_id,
                "error_type": "FileNotFoundError",
                "troubleshooting": [
                    "파일 경로가 올바른지 확인",
                    "파일이 존재하는지 확인",
                    "파일 읽기 권한이 있는지 확인"
                ]
            }
        except json.JSONDecodeError as e:
            logger.error(f"스웨거 JSON 파싱 실패: {e}")
            return {
                "status": "error",
                "message": f"스웨거 JSON 파싱 실패: {str(e)}",
                "session_id": session_id,
                "error_type": "JSONDecodeError",
                "troubleshooting": [
                    "스웨거 명세가 유효한 JSON 형식인지 확인",
                    "OpenAPI 3.0 형식인지 확인"
                ]
            }
        except Exception as e:
            logger.error(f"스웨거에서 FSD 구조 생성 중 오류: {e}")
            return {
                "status": "error",
                "message": f"FSD 구조 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "스웨거 명세가 올바른지 확인",
                    "패키지 경로가 올바른지 확인",
                    "파일 쓰기 권한이 있는지 확인",
                    "엔티티 필터가 올바른지 확인"
                ]
            }


    # =================================================================
    # 개발 요청 및 코드 생성 도구들
    # =================================================================

    @mcp.tool()
    def request_cursor_development(
            standards_docs: Dict,
            user_requirements: str,
            figma_info: Optional[Dict] = None,
            language: str = "",
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        표준 문서와 요구사항을 기반으로 Cursor에 개발 요청하는 Tool
        
        Args:
            standards_docs: 표준 문서 정보 (query_functional_specification 툴의 출력 형식)
                - specification: 가장 연관성이 높은 명세 정보 (Dict)
                  - filename: 파일명 (str)
                  - title: 문서 제목 (str) 
                  - document_id: ElasticSearch 문서 ID (str)
                  - score: 검색 점수 (float)
                  - metadata: 문서 메타데이터 (Dict, optional)
                - session_id: 세션 ID (str, optional)
            user_requirements: 사용자 요구사항 (str)
            figma_info: Figma 정보, TypeScript의 경우에만 사용 (Dict, optional)
            language: 프로그래밍 언어 - "TypeScript", "Java", "Go" 중 하나 (str)
            ctx: MCP 실행 컨텍스트 (Context, optional)
            
        Returns:
            Dict[str, Any]: 개발 요청 준비 완료 응답
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"Cursor 개발 요청 생성 - 언어: {language}")

        root = standards_docs.get("standards_docs", standards_docs)
        if not isinstance(root, dict):
            raise TypeError(f"'standards_docs' payload must be a dict, got {type(root)}")

        # 2) document_id 추출 - specification에서 첫 번째 문서의 document_id 사용
        spec = standards_docs.get("specification", None)
        doc_id = spec.get("document_id", None)

        # 3) 기능 명세(Functional Spec) 본문 조회
        functional_spec_content = ""
        if doc_id:
            try:
                document = elasticsearch_client.get_document(doc_id)
                functional_spec_content = document.get("content", "") if document else ""
            except Exception as e:
                # 실패하더라도 전체 플로우는 진행 (프롬프트 생성 등)
                logger.exception(f"Elasticsearch get_document 실패 (document_id={doc_id}): {e}")
                functional_spec_content = ""
        else:
            logger.warning("document_id를 찾지 못했습니다. functional_spec_content 없이 진행합니다.")

        # 개발 요청 메시지 생성
        development_request = {
            "language": language,
            "functional_spec_content": functional_spec_content,
            "session_id": session_id,
            "development_prompt": "",
            "standards_applied": [],
            "requirements_summary": user_requirements
        }

        # 언어별 표준 문서 적용
        # specification 객체에서 문서 정보 추출
        if spec:
            development_request["standards_applied"].append(spec.get("title", spec.get("filename", "")))

        # TypeScript의 경우 Figma 정보 포함
        if language == "TypeScript" and figma_info:
            development_request["figma_requirements"] = figma_info
            development_request["development_prompt"] = PromptTemplates.get_development_prompt(
                language, user_requirements, development_request["standards_applied"], include_figma=True
            )
        else:
            development_request["development_prompt"] = PromptTemplates.get_development_prompt(
                language, user_requirements, development_request["standards_applied"], include_figma=False
            )

        return ToolResponses.development_request_ready(
            language, development_request["development_prompt"], development_request, session_id
        )

    # =================================================================
    # 테스트 및 검증 도구들
    # =================================================================

    @mcp.tool()
    def execute_test_verification(
            language: str,
            developed_code_info: str = "",
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        테스트 코드 작성 및 검증 Tool
        Args:
            language: 프로그래밍 언어
            developed_code_info: 개발된 코드 정보
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"테스트 코드 작성 및 검증 - 언어: {language}")

        # 언어별 테스트 프레임워크 및 가이드라인
        test_frameworks = TestFrameworks.get_frameworks()
        framework_info = test_frameworks.get(language, {})

        test_prompt = PromptTemplates.get_test_prompt(language, framework_info)

        return ToolResponses.test_verification_ready(
            language, framework_info, test_prompt, session_id
        )

    # =================================================================
    # PR 템플릿 생성 도구들
    # =================================================================

    @mcp.tool()
    def generate_pr_template(
            language: str,
            development_summary: str = "",
            test_results: str = "",
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        PR 템플릿 생성 Tool
        Args:
            language: 프로그래밍 언어
            development_summary: 개발 내용 요약
            test_results: 테스트 결과
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"PR 템플릿 생성 - 언어: {language}")

        # 언어별 PR 템플릿 생성
        pr_template = PromptTemplates.get_pr_template(
            language, development_summary, test_results
        )

        return ToolResponses.pr_template_generated(
            language, pr_template, session_id
        )

    # =================================================================
    # Kubernetes 클러스터 관리 도구들
    # =================================================================

    @mcp.tool()
    def run_sc_and_get_pods(cluster_name: str = "oke-dev-cluster", namespace: str = "argo") -> Dict[str, Any]:
        """
        SSH 접속 후 'sc' 명령어를 실행하고, 지정된 클러스터를 선택하여
        kubectl get po 명령어를 실행하는 도구

        Args:
            cluster_name: 클러스터 이름 (기본값: oke-dev-cluster)
            namespace: 네임스페이스 (기본값: argo)  # 문서 불일치 수정

        Returns:
            Dict containing the execution results and pod information
        """
        manager = K8sClusterManager()
        kubectl_command = f"kubectl get po -n {namespace}"

        # SSH 명령어 실행
        result = manager.execute_ssh_command(cluster_name, kubectl_command)

        if not result.get("success", False):
            return result

        # Pod 정보 추출 및 구조화
        output_lines = result["stdout"].split('\n')
        pod_info = []
        pods_structured = []
        in_pod_section = False

        for line in output_lines:
            if f'kubectl get po -n {namespace}' in line:
                in_pod_section = True
                continue
            if in_pod_section and line.strip() and not line.startswith('$'):
                if 'NAME' in line or 'READY' in line or 'STATUS' in line or 'RESTARTS' in line or 'AGE' in line:
                    pod_info.append(line.strip())
                elif any(word in line for word in
                         ['Running', 'Pending', 'Error', 'CrashLoopBackOff', 'Failed', 'Succeeded']):
                    pod_info.append(line.strip())
                    # 구조화된 Pod 정보 생성
                    pod_obj = PodInfo.from_kubectl_line(line, namespace)
                    if pod_obj:
                        pods_structured.append({
                            "name": pod_obj.name,
                            "namespace": pod_obj.namespace,
                            "ready": pod_obj.ready,
                            "status": pod_obj.status.value,
                            "restarts": pod_obj.restarts,
                            "age": pod_obj.age
                        })

        return {
            "success": True,
            "ssh_connection": "성공",
            "sc_execution": "성공",
            "cluster_selection": f"{cluster_name} (번호: {result['cluster_number']}) 선택됨",
            "kubectl_command": f"kubectl get po -n {namespace} 실행됨",
            "cluster_name": cluster_name,
            "namespace": namespace,
            "cluster_number": result["cluster_number"],
            "pod_information": pod_info,  # 원본 텍스트 형태
            "pods_structured": pods_structured,  # 구조화된 데이터
            "pods_count": len(pods_structured),
            "running_pods": len([p for p in pods_structured if p["status"] == "Running"]),
            "raw_output": result["stdout"],
            "error_output": result["stderr"]
        }

    # =================================================================
    # Pod 로그 조회 및 분석 도구들
    # =================================================================

    @mcp.tool()
    def get_pod_logs(cluster_name: str = "oke-dev-cluster", namespace: str = "argo", pod_name: Optional[str] = None,
                     tail_lines: int = 100) -> Dict[str, Any]:
        """
        지정된 파드의 로그를 조회하는 도구

        Args:
            cluster_name: 클러스터 이름 (기본값: oke-dev-cluster)
            namespace: 네임스페이스 (기본값: argo)
            pod_name: 파드 이름 (None이면 자동으로 첫 번째 파드 선택)
            tail_lines: 조회할 로그 라인 수 (기본값: 100)

        Returns:
            Dict containing the pod logs and analysis
        """
        manager = K8sClusterManager()

        # Pod 이름이 지정되지 않은 경우 자동 선택
        if pod_name is None:
            # 먼저 Pod 목록 조회
            kubectl_command = f"kubectl get po -n {namespace}"
            result = manager.execute_ssh_command(cluster_name, kubectl_command)

            if not result.get("success", False):
                return result

            # Running 상태의 첫 번째 Pod 선택
            output_lines = result["stdout"].split('\n')
            for line in output_lines:
                if 'Running' in line and not line.startswith('NAME'):
                    parts = line.split()
                    if len(parts) > 0:
                        pod_name = parts[0]
                        break

            if pod_name is None:
                return {
                    "success": False,
                    "error": f"네임스페이스 '{namespace}'에서 Running 상태의 파드를 찾을 수 없습니다.",
                    "suggestion": "Pod 이름을 직접 지정하거나 네임스페이스를 확인하세요"
                }

        # Pod 로그 조회
        kubectl_command = f"kubectl logs {pod_name} -n {namespace} --tail={tail_lines}"
        result = manager.execute_ssh_command(cluster_name, kubectl_command)

        if not result.get("success", False):
            return result

        # 로그 내용 추출
        output_lines = result["stdout"].split('\n')
        logs = []
        in_log_section = False

        for line in output_lines:
            if f'kubectl logs {pod_name} -n {namespace}' in line:
                in_log_section = True
                continue
            if in_log_section and line.strip() and not line.startswith('$'):
                logs.append(line.strip())

        log_content = '\n'.join(logs)

        return {
            "success": True,
            "cluster_name": cluster_name,
            "namespace": namespace,
            "pod_name": pod_name,
            "tail_lines": tail_lines,
            "log_content": log_content,
            "log_lines": len(logs),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "raw_output": result["stdout"],
            "error_output": result["stderr"]
        }

    @mcp.tool()
    def analyze_pod_logs(cluster_name: str = "oke-dev-cluster", namespace: str = "argo", pod_name: Optional[str] = None,
                         analysis_type: str = "error") -> Dict[str, Any]:
        """
        파드 로그를 분석하여 인사이트를 제공하는 도구

        Args:
            cluster_name: 클러스터 이름 (기본값: oke-dev-cluster)
            namespace: 네임스페이스 (기본값: argo)
            pod_name: 파드 이름 (None이면 자동으로 첫 번째 파드 선택)
            analysis_type: 분석 유형 (error, performance, security, all)

        Returns:
            Dict containing the log analysis results
        """
        # 먼저 로그를 조회
        log_result = get_pod_logs(cluster_name, namespace, pod_name, tail_lines=200)

        if not log_result.get("success", False):
            return AnalysisResult.create_failure(
                error=f"로그 조회 실패: {log_result.get('error', 'Unknown error')}"
            ).to_dict()

        log_content = log_result.get("log_content", "")
        if not log_content:
            return AnalysisResult.create_failure(
                error="분석할 로그 내용이 없습니다."
            ).to_dict()

        # 로그 분석기 인스턴스 생성
        analyzer = LogAnalyzer()

        # 분석 결과 초기화
        analysis_result = AnalysisResult.create_success(
            cluster_name=cluster_name,
            namespace=namespace,
            pod_name=log_result.get("pod_name", ""),
            analysis_type=analysis_type,
            total_log_lines=log_result.get("log_lines", 0)
        )

        # 분석 타입에 따른 분석 수행
        try:
            if analysis_type in ["error", "all"]:
                analysis_result.add_error_analysis(analyzer.analyze_errors(log_content))

            if analysis_type in ["performance", "all"]:
                analysis_result.add_performance_analysis(analyzer.analyze_performance(log_content))

            if analysis_type in ["security", "all"]:
                analysis_result.add_security_analysis(analyzer.analyze_security(log_content))

            # 전체 요약 (all 타입인 경우)
            if analysis_type == "all":
                analysis_result.generate_overall_summary(
                    generate_recommendation,
                    get_priority_level,
                    get_next_actions
                )

            return analysis_result.to_dict()

        except Exception as e:
            return AnalysisResult.create_failure(
                error=f"로그 분석 중 오류 발생: {str(e)}",
                error_type=type(e).__name__
            ).to_dict()

    # =================================================================
    # OpenAPI 문서 생성 도구들
    # =================================================================
    @mcp.tool()
    def generate_go_openapi_docs(
            project_path: str,
            output_format: str = "yaml",
            framework: str = "gin",
            include_examples: bool = True,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Go 프로젝트에서 OpenAPI/Swagger 문서 자동 생성

        Args:
            project_path: Go 프로젝트 루트 경로
            output_format: 출력 형식 ("yaml" 또는 "json")
            framework: Go 웹 프레임워크 ("gin", "echo", "fiber", "chi", "mux")
            include_examples: 예시 값 포함 여부
            ctx: MCP 실행 컨텍스트

        Returns:
            생성된 OpenAPI 문서와 통계 정보
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"Go OpenAPI 문서 생성 요청 - 프로젝트: {project_path}, 프레임워크: {framework}")

        try:
            # openapi_generators.py의 함수 호출
            result = generate_go_openapi(
                project_path=project_path,
                output_format=output_format,
                framework=framework,
                include_examples=include_examples
            )

            # 세션 ID 추가
            result["session_id"] = session_id

            # 성공 시 추가 정보
            if result["status"] == "success":
                result["cursor_instructions"] = [
                    "🔧 생성된 OpenAPI 문서를 프로젝트에 저장하세요:",
                    f"  - docs/openapi.{output_format} 파일로 저장",
                    "📚 Swagger UI로 문서 확인:",
                    "  - https://editor.swagger.io/ 에서 확인 가능",
                    "🚀 Go 프로젝트에 통합:",
                    "  - swaggo/files, swaggo/gin-swagger 패키지 사용",
                    "  - 핸들러에 swagger 어노테이션 추가 권장"
                ]

                result["next_actions"] = [
                    "API 문서를 팀과 공유",
                    "Postman Collection 생성 고려",
                    "CI/CD에 문서 자동 업데이트 추가"
                ]

            return result

        except Exception as e:
            logger.error(f"Go OpenAPI 문서 생성 실패: {e}")
            return {
                "status": "error",
                "language": "Go",
                "project_path": project_path,
                "session_id": session_id,
                "error": str(e),
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "프로젝트 경로가 올바른지 확인",
                    "Go 소스 코드가 존재하는지 확인",
                    "파일 읽기 권한이 있는지 확인",
                    f"지원하는 프레임워크: gin, echo, fiber, chi, mux (현재: {framework})"
                ]
            }

    @mcp.tool()
    def generate_java_openapi_docs(
            project_path: str,
            output_format: str = "yaml",
            framework: str = "spring",
            include_examples: bool = True,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Java/Spring 프로젝트에서 OpenAPI/Swagger 문서 자동 생성

        Args:
            project_path: Java 프로젝트 루트 경로 (src/main/java 포함된 경로)
            output_format: 출력 형식 ("yaml" 또는 "json")
            framework: Java 웹 프레임워크 ("spring", "spring-boot")
            include_examples: 예시 값 포함 여부
            ctx: MCP 실행 컨텍스트

        Returns:
            생성된 OpenAPI 문서와 통계 정보
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"Java OpenAPI 문서 생성 요청 - 프로젝트: {project_path}, 프레임워크: {framework}")

        try:
            # openapi_generators.py의 함수 호출
            result = generate_java_openapi(
                project_path=project_path,
                output_format=output_format,
                framework=framework,
                include_examples=include_examples
            )

            # 세션 ID 추가
            result["session_id"] = session_id

            # 성공 시 추가 정보
            if result["status"] == "success":
                result["cursor_instructions"] = [
                    "🔧 생성된 OpenAPI 문서를 프로젝트에 저장하세요:",
                    f"  - src/main/resources/static/openapi.{output_format} 파일로 저장",
                    "📚 Swagger UI 통합:",
                    "  - springdoc-openapi-ui 의존성 추가",
                    "  - http://localhost:8080/swagger-ui.html 에서 확인",
                    "🚀 Spring Boot 프로젝트 설정:",
                    "  - @OpenAPIDefinition 어노테이션 추가",
                    "  - @Operation, @ApiResponse 어노테이션으로 상세 정보 추가"
                ]

                result["maven_dependency"] = {
                    "groupId": "org.springdoc",
                    "artifactId": "springdoc-openapi-ui",
                    "version": "1.7.0"
                }

                result["gradle_dependency"] = "implementation 'org.springdoc:springdoc-openapi-ui:1.7.0'"

                result["next_actions"] = [
                    "API 문서를 팀과 공유",
                    "컨트롤러에 상세 어노테이션 추가",
                    "API 테스트 케이스 작성"
                ]

            return result

        except Exception as e:
            logger.error(f"Java OpenAPI 문서 생성 실패: {e}")
            return {
                "status": "error",
                "language": "Java",
                "project_path": project_path,
                "session_id": session_id,
                "error": str(e),
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "프로젝트 경로가 올바른지 확인 (src/main/java 포함)",
                    "Java 소스 코드가 존재하는지 확인",
                    "파일 읽기 권한이 있는지 확인",
                    "@RestController 어노테이션이 있는 클래스 확인",
                    f"지원하는 프레임워크: spring, spring-boot (현재: {framework})"
                ]
            }

    @mcp.tool()
    def analyze_go_performance(
            project_path: str,
            profile_type: str = "cpu",
            duration: int = 30,
            binary_path: str = "",
            endpoint: str = "",
            load_test: bool = False,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Go 애플리케이션 성능 프로파일링 및 분석

        Args:
            project_path: Go 프로젝트 루트 경로
            profile_type: 프로파일 타입 ("cpu", "mem", "goroutine", "block", "mutex")
            duration: 프로파일링 지속 시간 (초, 기본값: 30)
            binary_path: 실행 파일 경로 (없으면 자동 빌드)
            endpoint: HTTP 엔드포인트 (웹 서버 부하 테스트용)
            load_test: 부하 테스트 동시 실행 여부
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"Go 성능 분석 시작 - 프로젝트: {project_path}, 타입: {profile_type}")

        try:
            result = profile_go_performance(
                project_path=project_path,
                profile_type=profile_type,
                duration=duration,
                binary_path=binary_path,
                endpoint=endpoint,
                load_test=load_test
            )

            result["session_id"] = session_id

            if result["status"] == "success":
                result["usage_guide"] = [
                    f"🔬 {profile_type.upper()} 프로파일링 완료!",
                    f"📁 프로파일 파일: {result['profile_file']}",
                    "🔧 go tool pprof로 상세 분석 가능",
                    "📊 웹 UI: go tool pprof -http=:8080 profile_file"
                ]

                result["next_steps"] = [
                    "성능 병목 지점 확인",
                    "권장사항 적용하여 코드 최적화",
                    "최적화 후 재측정으로 개선 효과 확인"
                ]

            return result

        except Exception as e:
            logger.error(f"Go 성능 분석 실패: {e}")
            return {
                "status": "error",
                "project_path": project_path,
                "session_id": session_id,
                "error": str(e),
                "troubleshooting": [
                    "Go 프로젝트 경로 확인",
                    "go 명령어 사용 가능 여부 확인",
                    "프로젝트가 빌드 가능한지 확인",
                    "pprof 패키지 import 여부 확인 (웹 서버인 경우)"
                ]
            }

    # =================================================================
    # PR 요청 생성 도구
    # =================================================================
    @mcp.tool()
    def create_pull_request(
            language: str,
            pr_template: str,
            development_summary: str = "",
            working_directory: str = "",
            test_results: str = "",
            target_branch: str = "dev",
            files_to_commit: Optional[List[str]] = None,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        언어별 Repository에 Pull Request 생성 Tool (커밋 포함)
        Args:
            language: 프로그래밍 언어 (Java, Go, TypeScript)
            pr_template: PR 템플릿 내용
            development_summary: 개발 내용 요약
            working_directory: 작업 디렉토리 경로 필수 값
            test_results: 테스트 결과
            target_branch: 타겟 브랜치 (기본값: dev)
            files_to_commit: 커밋할 특정 파일 목록 (None이면 모든 변경사항)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None

        logger.info(f"PR 생성 요청 - 언어: {language}, 타겟 브랜치: {target_branch}")

        try:
            import os

            # 작업 디렉토리 설정 (없으면 테스트용 디렉토리 생성)
            if not working_directory:
                repo_info = LANGUAGE_REPOSITORIES[language]
                repo_name = repo_info["name"]
                test_dir = f"/tmp/{repo_name}-test"

                # 테스트 디렉토리 생성
                os.makedirs(test_dir, exist_ok=True)
                working_directory = test_dir
                logger.info(f"테스트용 작업 디렉토리 생성: {working_directory}")

            logger.info(f"작업 디렉토리: {working_directory}")
            # 언어별 Repository 정보 확인
            if language not in LANGUAGE_REPOSITORIES:
                return ToolResponses.pr_creation_error(
                    language, f"지원하지 않는 언어입니다: {language}", session_id
                )

            repo_info = LANGUAGE_REPOSITORIES[language]
            repo_name = repo_info["name"]

            # Bitbucket 클라이언트 생성
            bitbucket_client = create_bitbucket_client(
                username=BITBUCKET_CONFIG["username"],
                app_password=BITBUCKET_CONFIG["app_password"],
                workspace=BITBUCKET_CONFIG["workspace"]
            )

            if not bitbucket_client:
                return ToolResponses.pr_creation_error(
                    language, "Bitbucket 클라이언트 초기화 실패", session_id
                )

            # Repository 존재 확인
            repo_check = bitbucket_client.get_repository_info(repo_name)
            if not repo_check:
                return ToolResponses.pr_creation_error(
                    language, f"Repository '{repo_name}'를 찾을 수 없습니다", session_id
                )

            # 자동화된 PR 생성 (커밋 포함)
            pr_result = bitbucket_client.create_automated_pr(
                repo_name=repo_name,
                pr_template=pr_template,
                development_summary=development_summary,
                test_results=test_results,
                target_branch=target_branch,
                files_to_commit=files_to_commit,
                working_directory=working_directory
            )

            if pr_result:
                return ToolResponses.pr_creation_success(
                    language, pr_result, session_id
                )
            else:
                return ToolResponses.pr_creation_error(
                    language, "PR 생성에 실패했습니다", session_id
                )

        except Exception as e:
            logger.error(f"PR 생성 중 오류: {e}")
            return ToolResponses.pr_creation_error(
                language, f"PR 생성 중 오류 발생: {str(e)}", session_id
            )


    # =================================================================
    # 스타일 태그 제한 설정 도구
    # =================================================================
    
    @mcp.tool()
    def get_style_tag_config(ctx: Context = None) -> Dict[str, Any]:
        """
        스타일 태그 제한 설정 조회 Tool
        
        Args:
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info("스타일 태그 제한 설정 조회")
        
        return {
            "status": "success",
            "style_tag_config": STYLE_TAG_CONFIG,
            "session_id": session_id,
            "description": "현재 스타일 태그 사용 제한 설정",
            "recommendations": [
                "외부 CSS 파일 사용 권장",
                "CSS-in-JS 라이브러리 사용 권장 (styled-components, emotion 등)",
                "CSS 모듈 사용 권장",
                "인라인 스타일 사용 권장 (style 속성)"
            ],
            "blocked_tags": STYLE_TAG_CONFIG.get("blocked_style_tags", []),
            "allowed_tags": STYLE_TAG_CONFIG.get("allowed_style_tags", [])
        }


# =================================================================
# 피그마 디자인 기반 컴포넌트 생성 헬퍼 함수들
# =================================================================

def _generate_vue_component(component_name: str, design_info: Dict[str, Any], design_description: str) -> str:
    """Vue 컴포넌트 코드 생성"""
    
    # 디자인 토큰에서 색상과 타이포그래피 추출
    colors = design_info.get("design_tokens", {}).get("colors", {})
    typography = design_info.get("design_tokens", {}).get("typography", {})
    
    # 기본 props 정의
    props = [
        "modelValue",
        "disabled",
        "size",
        "variant"
    ]
    
    # 색상 기반 variant 추가
    if colors:
        props.append("color")
    
    props_str = ",\n    ".join([f'"{prop}"' for prop in props])
    
    vue_template = f'''<template>
  <div 
    :class="classes"
    :data-variant="variant"
    :data-size="size"
    :data-disabled="disabled"
  >
    <slot>
      <!-- 피그마 디자인 기반 컴포넌트 내용 -->
      <span class="cmp-{component_name.lower()}-content">
        {{ label || 'Cmp{component_name}' }}
      </span>
    </slot>
  </div>
</template>

<script lang="ts" setup>
import {{ computed, ref, watch }} from 'vue';

const props = withDefaults(
  defineProps<{{
    /**
     * 컴포넌트 라벨
     */
    label?: string;
    /**
     * 컴포넌트 값
     */
    modelValue?: any;
    /**
     * 비활성화 여부
     */
    disabled?: boolean;
    /**
     * 크기 (small, medium, large)
     */
    size?: 'small' | 'medium' | 'large';
    /**
     * 변형 (primary, secondary, outline)
     */
    variant?: 'primary' | 'secondary' | 'outline';
    /**
     * 색상 (피그마 디자인 토큰 기반)
     */
    color?: string;
  }}>(),
  {{
    label: '',
    modelValue: undefined,
    disabled: false,
    size: 'medium',
    variant: 'primary',
    color: 'default',
  }}
);

const emit = defineEmits<{{
  (e: 'update:modelValue', value: any): void;
  (e: 'onChange', value: any): void;
  (e: 'onClick', event: Event): void;
}}>();

// 클래스 계산
const classes = computed(() => ({{
  'cmp-{component_name.lower()}': true,
  'cmp-{component_name.lower()}--disabled': props.disabled,
  'cmp-{component_name.lower()}--small': props.size === 'small',
  'cmp-{component_name.lower()}--medium': props.size === 'medium',
  'cmp-{component_name.lower()}--large': props.size === 'large',
  'cmp-{component_name.lower()}--primary': props.variant === 'primary',
  'cmp-{component_name.lower()}--secondary': props.variant === 'secondary',
  'cmp-{component_name.lower()}--outline': props.variant === 'outline',
}}));

// 클릭 핸들러
const handleClick = (event: Event) => {{
  if (props.disabled) return;
  
  emit('onClick', event);
  
  // 값 변경 이벤트 (필요시)
  if (props.modelValue !== undefined) {{
    const newValue = !props.modelValue;
    emit('update:modelValue', newValue);
    emit('onChange', newValue);
  }}
}};
</script>

<style lang="scss">
@use './cmp-{component_name.lower()}.scss';
</style>
'''

    return vue_template


def _generate_scss_styles(component_name: str, design_info: Dict[str, Any]) -> str:
    """SCSS 스타일 코드 생성"""
    
    # 디자인 토큰에서 색상 추출
    colors = design_info.get("design_tokens", {}).get("colors", {})
    
    scss_template = f'''@use '@shared-style/src/scss/abstracts' as *;

#okestro-cmp {{
  .cmp-{component_name.lower()} {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    position: relative;
    cursor: pointer;
    transition: all 0.2s ease-in-out;
    
    // 기본 스타일
    &-content {{
      @include typography(label3, var(--text-default));
      user-select: none;
    }}
    
    // 크기 변형
    &--small {{
      padding: var(--spacing-2) var(--spacing-3);
      min-height: 32px;
      
      .cmp-{component_name.lower()}-content {{
        @include typography(caption1, var(--text-default));
      }}
    }}
    
    &--medium {{
      padding: var(--spacing-3) var(--spacing-4);
      min-height: 40px;
      
      .cmp-{component_name.lower()}-content {{
        @include typography(label3, var(--text-default));
      }}
    }}
    
    &--large {{
      padding: var(--spacing-4) var(--spacing-5);
      min-height: 48px;
      
      .cmp-{component_name.lower()}-content {{
        @include typography(label2, var(--text-default));
      }}
    }}
    
    // 변형 스타일
    &--primary {{
      background-color: var(--icon-brand-default);
      border: 1px solid var(--icon-brand-default);
      color: var(--icon-on-color);
      
      &:hover:not(.cmp-{component_name.lower()}--disabled) {{
        background-color: var(--icon-brand-hover);
        border-color: var(--icon-brand-hover);
      }}
      
      &:active:not(.cmp-{component_name.lower()}--disabled) {{
        background-color: var(--icon-brand-pressed);
        border-color: var(--icon-brand-pressed);
      }}
    }}
    
    &--secondary {{
      background-color: transparent;
      border: 1px solid var(--icon-subtle);
      color: var(--text-default);
      
      &:hover:not(.cmp-{component_name.lower()}--disabled) {{
        background-color: var(--field-hover);
        border-color: var(--icon-brand-default);
      }}
      
      &:active:not(.cmp-{component_name.lower()}--disabled) {{
        background-color: var(--field-pressed);
        border-color: var(--icon-brand-pressed);
      }}
    }}
    
    &--outline {{
      background-color: transparent;
      border: 1px solid var(--icon-brand-default);
      color: var(--icon-brand-default);
      
      &:hover:not(.cmp-{component_name.lower()}--disabled) {{
        background-color: var(--icon-brand-default);
        color: var(--icon-on-color);
      }}
      
      &:active:not(.cmp-{component_name.lower()}--disabled) {{
        background-color: var(--icon-brand-pressed);
        border-color: var(--icon-brand-pressed);
      }}
    }}
    
    // 비활성화 상태
    &--disabled {{
      cursor: not-allowed;
      opacity: 0.5;
      
      .cmp-{component_name.lower()}-content {{
        color: var(--text-disabled);
      }}
    }}
    
    // 포커스 상태
    &:focus-visible {{
      outline: $focus-visible-out;
    }}
    
    // 피그마 디자인 토큰 기반 색상 (동적 적용)
    @each $color-name, $color-value in ({', '.join([f'"{name}": "{value}"' for name, value in colors.items()]) if colors else '""'}) {{
      &[data-color="#{{$color-name}}"] {{
        background-color: #{{$color-value}};
        border-color: #{{$color-value}};
      }}
    }}
  }}
}}
'''

    return scss_template


def _generate_storybook_story(component_name: str, design_info: Dict[str, Any]) -> str:
    """Storybook 스토리 코드 생성"""
    
    # 디자인 토큰에서 색상 추출
    colors = design_info.get("design_tokens", {}).get("colors", {})
    
    story_template = f'''import {{ ref }} from 'vue';
import Cmp{component_name} from './Cmp{component_name}.vue';
import type {{ Meta, StoryObj }} from '@storybook/vue3-vite';

const meta = {{
  component: Cmp{component_name},
  tags: ['autodocs'],
  parameters: {{
    actions: {{
      argTypesRegex: '^on.*',
    }},
    componentSubtitle: 'CMP 디자인 시스템의 {component_name} 컴포넌트입니다.',
    docs: {{
      description: {{
        component: `
## Specs
- 피그마 디자인 기반 자동 생성
- 다양한 크기와 변형 지원
- 접근성 고려된 설계

## 컴포넌트 구분
- 폼 요소 또는 UI 컴포넌트
- 다양한 상태와 변형 지원
- 일관된 디자인 시스템 적용

## 관련 링크
- <a href="https://okestro.atlassian.net/wiki/x/AYCFdQ" target="_blank" rel="noopener noreferrer">디자인 가이드라인</a>
- <a href="https://www.figma.com/design/rm1vcX031VbOcD1EJXOu8A/CMP-Design-Library" target="_blank" rel="noopener noreferrer">피그마</a>
    `,
      }},
    }},
  }},
  argTypes: {{
    label: {{
      control: 'text',
      description: '컴포넌트 라벨',
      table: {{
        type: {{ summary: 'string' }},
        defaultValue: {{ summary: '' }},
      }},
    }},
    modelValue: {{
      control: 'text',
      description: '컴포넌트 값',
      table: {{
        type: {{ summary: 'any' }},
        defaultValue: {{ summary: 'undefined' }},
      }},
    }},
    disabled: {{
      control: 'boolean',
      description: '비활성화 여부',
      table: {{
        type: {{ summary: 'boolean' }},
        defaultValue: {{ summary: 'false' }},
      }},
    }},
    size: {{
      control: 'select',
      options: ['small', 'medium', 'large'],
      description: '크기',
      table: {{
        type: {{ summary: 'string' }},
        defaultValue: {{ summary: 'medium' }},
      }},
    }},
    variant: {{
      control: 'select',
      options: ['primary', 'secondary', 'outline'],
      description: '변형',
      table: {{
        type: {{ summary: 'string' }},
        defaultValue: {{ summary: 'primary' }},
      }},
    }},
    color: {{
      control: 'text',
      description: '색상 (피그마 디자인 토큰)',
      table: {{
        type: {{ summary: 'string' }},
        defaultValue: {{ summary: 'default' }},
      }},
    }},
  }},
  args: {{
    label: '{component_name}',
    modelValue: undefined,
    disabled: false,
    size: 'medium',
    variant: 'primary',
    color: 'default',
  }},
}} as Meta<typeof Cmp{component_name}>;

export default meta;
type Story = StoryObj<typeof meta>;

// 기본 컴포넌트
export const Default: Story = {{
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      const modelValue = ref(args.modelValue);
      return {{ args, modelValue }};
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args" v-model="modelValue" />
      </div>
    `,
  }}),
}};

// 크기 변형
export const Sizes: Story = {{
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      const modelValue = ref(args.modelValue);
      return {{ args, modelValue }};
    }},
    template: `
      <div style="padding: 20px; display: flex; gap: 16px; align-items: center;">
        <Cmp{component_name} v-bind="args" v-model="modelValue" size="small" />
        <Cmp{component_name} v-bind="args" v-model="modelValue" size="medium" />
        <Cmp{component_name} v-bind="args" v-model="modelValue" size="large" />
      </div>
    `,
  }}),
}};

// 변형 스타일
export const Variants: Story = {{
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      const modelValue = ref(args.modelValue);
      return {{ args, modelValue }};
    }},
    template: `
      <div style="padding: 20px; display: flex; gap: 16px; align-items: center;">
        <Cmp{component_name} v-bind="args" v-model="modelValue" variant="primary" />
        <Cmp{component_name} v-bind="args" v-model="modelValue" variant="secondary" />
        <Cmp{component_name} v-bind="args" v-model="modelValue" variant="outline" />
      </div>
    `,
  }}),
}};

// 비활성화 상태
export const Disabled: Story = {{
  args: {{
    disabled: true,
  }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      const modelValue = ref(args.modelValue);
      return {{ args, modelValue }};
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args" v-model="modelValue">
          비활성화됨
        </Cmp{component_name}>
      </div>
    `,
  }}),
}};

// 이벤트 핸들링
export const Interactive: Story = {{
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      const modelValue = ref(false);
      const handleChange = (value: any) => {{
        console.log('값 변경:', value);
      }};
      const handleClick = (event: Event) => {{
        console.log('클릭 이벤트:', event);
      }};
      return {{ args, modelValue, handleChange, handleClick }};
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} 
          v-bind="args" 
          v-model="modelValue" 
          @onChange="handleChange"
          @onClick="handleClick"
        />
        <p style="margin-top: 16px;">현재 값: {{ modelValue }}</p>
      </div>
    `,
  }}),
}};
'''

    return story_template

# 특정 디자인 기반 컴포넌트 생성 함수들
def _generate_vue_component_from_specific_design(component_name: str, design_info: Dict[str, Any], design_description: str = "") -> str:
    """
    특정 피그마 디자인 정보를 바탕으로 Vue 컴포넌트 생성
    
    Args:
        component_name: 컴포넌트 이름
        design_info: 피그마 디자인 정보
        design_description: 디자인 설명
        
    Returns:
        Vue 컴포넌트 코드
    """
    node_info = design_info.get("node_info", {})
    design_analysis = design_info.get("design_analysis", {})
    
    # 디자인 정보 추출
    component_type = design_analysis.get("component_type", "unknown")
    dimensions = design_analysis.get("dimensions", {})
    colors = design_analysis.get("colors", [])
    
    # 색상 CSS 변수 생성
    color_vars = ""
    for i, color in enumerate(colors):
        r = int(color.get("r", 0) * 255)
        g = int(color.get("g", 0) * 255)
        b = int(color.get("b", 0) * 255)
        a = color.get("a", 1)
        color_vars += f"    --color-{i+1}: rgba({r}, {g}, {b}, {a});\n"
    
    # 크기 정보
    width = dimensions.get("width", 0)
    height = dimensions.get("height", 0)
    
    vue_template = f'''<template>
  <div 
    class="cmp-{component_name.lower()}"
    :class="computedClasses"
    :style="computedStyles"
    @click="handleClick"
  >
    <slot>
      {design_description or f"{component_name} 컴포넌트"}
    </slot>
  </div>
</template>

<script setup lang="ts">
import {{ computed, ref }} from 'vue'

// Props 정의
interface Props {{
  variant?: 'primary' | 'secondary' | 'tertiary'
  size?: 'small' | 'medium' | 'large'
  disabled?: boolean
  customClass?: string
}}

const props = withDefaults(defineProps<Props>(), {{
  variant: 'primary',
  size: 'medium',
  disabled: false,
  customClass: ''
}})

// Emits 정의
const emit = defineEmits<{{
  click: [event: MouseEvent]
}}>()

// 반응형 데이터
const isHovered = ref(false)

// 계산된 속성
const computedClasses = computed(() => [
  `cmp-{component_name.lower()}--variant-${{props.variant}}`,
  `cmp-{component_name.lower()}--size-${{props.size}}`,
  {{
    [`cmp-{component_name.lower()}--disabled`]: props.disabled,
    [`cmp-{component_name.lower()}--hovered`]: isHovered.value
  }},
  props.customClass
])

const computedStyles = computed(() => ({{
  '--component-width': `${{width}}px`,
  '--component-height': `${{height}}px`,
  ...(props.customClass ? {{}} : {{}})
}}))

// 이벤트 핸들러
const handleClick = (event: MouseEvent) => {{
  if (!props.disabled) {{
    emit('click', event)
  }}
}}

// 마우스 이벤트
const handleMouseEnter = () => {{
  if (!props.disabled) {{
    isHovered.value = true
  }}
}}

const handleMouseLeave = () => {{
  isHovered.value = false
}}
</script>

<style scoped lang="scss">
.cmp-{component_name.lower()} {{
{color_vars}  --component-width: var(--component-width, {width}px);
  --component-height: var(--component-height, {height}px);
  
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--component-width);
  height: var(--component-height);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
  
  // Variant 스타일
  &--variant-primary {{
    background-color: var(--color-1, #007bff);
    color: white;
  }}
  
  &--variant-secondary {{
    background-color: transparent;
    color: var(--color-1, #007bff);
    border: 2px solid var(--color-1, #007bff);
  }}
  
  &--variant-tertiary {{
    background-color: #f8f9fa;
    color: var(--color-1, #007bff);
  }}
  
  // Size 스타일
  &--size-small {{
    padding: 8px 16px;
    font-size: 14px;
  }}
  
  &--size-medium {{
    padding: 12px 24px;
    font-size: 16px;
  }}
  
  &--size-large {{
    padding: 16px 32px;
    font-size: 18px;
  }}
  
  // 상태 스타일
  &--disabled {{
    opacity: 0.6;
    cursor: not-allowed;
  }}
  
  &--hovered:not(&--disabled) {{
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }}
}}
</style>
'''
    
    return vue_template

def _generate_scss_styles_from_specific_design(component_name: str, design_info: Dict[str, Any]) -> str:
    """
    특정 피그마 디자인 정보를 바탕으로 SCSS 스타일 생성
    
    Args:
        component_name: 컴포넌트 이름
        design_info: 피그마 디자인 정보
        
    Returns:
        SCSS 스타일 코드
    """
    design_analysis = design_info.get("design_analysis", {})
    colors = design_analysis.get("colors", [])
    dimensions = design_analysis.get("dimensions", {})
    
    # 디자인 토큰 생성
    color_tokens = ""
    for i, color in enumerate(colors):
        r = int(color.get("r", 0) * 255)
        g = int(color.get("g", 0) * 255)
        b = int(color.get("b", 0) * 255)
        a = color.get("a", 1)
        color_tokens += f"$cmp-{component_name.lower()}-color-{i+1}: rgba({r}, {g}, {b}, {a});\n"
    
    scss_content = f'''// Cmp{component_name} 컴포넌트 스타일
// 피그마 디자인 기반 자동 생성

// 디자인 토큰
{color_tokens}
$cmp-{component_name.lower()}-width: {dimensions.get('width', 0)}px;
$cmp-{component_name.lower()}-height: {dimensions.get('height', 0)}px;

// 믹스인
@mixin cmp-{component_name.lower()}-base {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  font-weight: 500;
  text-decoration: none;
  border: none;
  outline: none;
  
  &:focus {{
    outline: 2px solid rgba(0, 123, 255, 0.5);
    outline-offset: 2px;
  }}
}}

@mixin cmp-{component_name.lower()}-variant($bg-color, $text-color, $border-color: null) {{
  background-color: $bg-color;
  color: $text-color;
  
  @if $border-color {{
    border: 2px solid $border-color;
  }}
}}

@mixin cmp-{component_name.lower()}-size($padding, $font-size) {{
  padding: $padding;
  font-size: $font-size;
}}

// 메인 컴포넌트 클래스
.cmp-{component_name.lower()} {{
  @include cmp-{component_name.lower()}-base;
  width: $cmp-{component_name.lower()}-width;
  height: $cmp-{component_name.lower()}-height;
  
  // Variant 스타일
  &--variant-primary {{
    @include cmp-{component_name.lower()}-variant(
      $cmp-{component_name.lower()}-color-1,
      white
    );
  }}
  
  &--variant-secondary {{
    @include cmp-{component_name.lower()}-variant(
      transparent,
      $cmp-{component_name.lower()}-color-1,
      $cmp-{component_name.lower()}-color-1
    );
  }}
  
  &--variant-tertiary {{
    @include cmp-{component_name.lower()}-variant(
      #f8f9fa,
      $cmp-{component_name.lower()}-color-1
    );
  }}
  
  // Size 스타일
  &--size-small {{
    @include cmp-{component_name.lower()}-size(8px 16px, 14px);
  }}
  
  &--size-medium {{
    @include cmp-{component_name.lower()}-size(12px 24px, 16px);
  }}
  
  &--size-large {{
    @include cmp-{component_name.lower()}-size(16px 32px, 18px);
  }}
  
  // 상태 스타일
  &--disabled {{
    opacity: 0.6;
    cursor: not-allowed;
    pointer-events: none;
  }}
  
  &--hovered:not(&--disabled) {{
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }}
  
  // 반응형 디자인
  @media (max-width: 768px) {{
    &--size-large {{
      @include cmp-{component_name.lower()}-size(12px 24px, 16px);
    }}
  }}
}}

// 다크 모드 지원
@media (prefers-color-scheme: dark) {{
  .cmp-{component_name.lower()} {{
    &--variant-tertiary {{
      background-color: #2d3748;
      color: #e2e8f0;
    }}
  }}
}}
'''
    
    return scss_content

def _generate_storybook_story_from_specific_design(component_name: str, design_info: Dict[str, Any]) -> str:
    """
    특정 피그마 디자인 정보를 바탕으로 Storybook 스토리 생성
    
    Args:
        component_name: 컴포넌트 이름
        design_info: 피그마 디자인 정보
        
    Returns:
        Storybook 스토리 코드
    """
    node_info = design_info.get("node_info", {})
    design_analysis = design_info.get("design_analysis", {})
    
    node_name = node_info.get("name", component_name)
    component_type = design_analysis.get("component_type", "unknown")
    dimensions = design_analysis.get("dimensions", {})
    
    story_content = f'''import type {{ Meta, StoryObj }} from '@storybook/vue3'
import {{ ref }} from 'vue'
import Cmp{component_name} from './Cmp{component_name}.vue'

// 메타데이터 설정
const meta: Meta<typeof Cmp{component_name}> = {{
  title: 'CMP/Form Elements/Input Components/Cmp{component_name}',
  component: Cmp{component_name},
  parameters: {{
    layout: 'centered',
    docs: {{
      description: {{
        component: `
# Cmp{component_name}

피그마 디자인 기반으로 자동 생성된 {component_name} 컴포넌트입니다.

## 디자인 정보
- **원본 노드**: {node_name}
- **컴포넌트 타입**: {component_type}
- **크기**: {dimensions.get('width', 0)}x{dimensions.get('height', 0)}px
- **피그마 소스**: {design_info.get('file_info', {}).get('name', 'Unknown')}

## 사용법
\`\`\`vue
<template>
  <Cmp{component_name} 
    variant="primary" 
    size="medium"
    @click="handleClick"
  >
    버튼 텍스트
  </Cmp{component_name}>
</template>
\`\`\`
        `
      }}
    }}
  }},
  argTypes: {{
    variant: {{
      control: {{ type: 'select' }},
      options: ['primary', 'secondary', 'tertiary'],
      description: '컴포넌트의 시각적 스타일 변형'
    }},
    size: {{
      control: {{ type: 'select' }},
      options: ['small', 'medium', 'large'],
      description: '컴포넌트의 크기'
    }},
    disabled: {{
      control: {{ type: 'boolean' }},
      description: '비활성화 상태'
    }},
    customClass: {{
      control: {{ type: 'text' }},
      description: '추가 CSS 클래스'
    }}
  }},
  args: {{
    variant: 'primary',
    size: 'medium',
    disabled: false,
    customClass: ''
  }}
}}

export default meta
type Story = StoryObj<typeof meta>

// 기본 스토리
export const Default: Story = {{
  args: {{
    variant: 'primary',
    size: 'medium',
    disabled: false
  }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      const handleClick = (event: MouseEvent) => {{
        console.log('Cmp{component_name} clicked:', event)
      }}
      return {{ args, handleClick }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args" @click="handleClick">
          {node_name}
        </Cmp{component_name}>
      </div>
    `
  }})
}}

// Variant 스토리들
export const Primary: Story = {{
  args: {{ variant: 'primary' }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      return {{ args }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args">
          Primary Variant
        </Cmp{component_name}>
      </div>
    `
  }})
}}

export const Secondary: Story = {{
  args: {{ variant: 'secondary' }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      return {{ args }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args">
          Secondary Variant
        </Cmp{component_name}>
      </div>
    `
  }})
}}

export const Tertiary: Story = {{
  args: {{ variant: 'tertiary' }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      return {{ args }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args">
          Tertiary Variant
        </Cmp{component_name}>
      </div>
    `
  }})
}}

// Size 스토리들
export const Small: Story = {{
  args: {{ size: 'small' }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      return {{ args }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args">
          Small Size
        </Cmp{component_name}>
      </div>
    `
  }})
}}

export const Medium: Story = {{
  args: {{ size: 'medium' }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      return {{ args }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args">
          Medium Size
        </Cmp{component_name}>
      </div>
    `
  }})
}}

export const Large: Story = {{
  args: {{ size: 'large' }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      return {{ args }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args">
          Large Size
        </Cmp{component_name}>
      </div>
    `
  }})
}}

// 상태 스토리들
export const Disabled: Story = {{
  args: {{ disabled: true }},
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      return {{ args }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args">
          비활성화됨
        </Cmp{component_name}>
      </div>
    `
  }})
}}

// 모든 변형을 한 번에 보여주는 스토리
export const AllVariants: Story = {{
  render: () => ({{
    components: {{ Cmp{component_name} }},
    template: `
      <div style="padding: 20px; display: flex; flex-direction: column; gap: 20px;">
        <div>
          <h3>Variants</h3>
          <div style="display: flex; gap: 10px; flex-wrap: wrap;">
            <Cmp{component_name} variant="primary">Primary</Cmp{component_name}>
            <Cmp{component_name} variant="secondary">Secondary</Cmp{component_name}>
            <Cmp{component_name} variant="tertiary">Tertiary</Cmp{component_name}>
          </div>
        </div>
        
        <div>
          <h3>Sizes</h3>
          <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
            <Cmp{component_name} size="small">Small</Cmp{component_name}>
            <Cmp{component_name} size="medium">Medium</Cmp{component_name}>
            <Cmp{component_name} size="large">Large</Cmp{component_name}>
          </div>
        </div>
        
        <div>
          <h3>States</h3>
          <div style="display: flex; gap: 10px; flex-wrap: wrap;">
            <Cmp{component_name}>Normal</Cmp{component_name}>
            <Cmp{component_name} disabled>Disabled</Cmp{component_name}>
          </div>
        </div>
      </div>
    `
  }})
}}

// 인터랙티브 스토리
export const Interactive: Story = {{
  render: (args) => ({{
    components: {{ Cmp{component_name} }},
    setup() {{
      const clickCount = ref(0)
      const handleClick = () => {{
        clickCount.value++
        console.log(`Cmp{component_name} clicked ${{clickCount.value}} times`)
      }}
      return {{ args, clickCount, handleClick }}
    }},
    template: `
      <div style="padding: 20px;">
        <Cmp{component_name} v-bind="args" @click="handleClick">
          클릭 횟수: {{clickCount}}
        </Cmp{component_name}>
      </div>
    `
  }})
}}
'''
    
    return story_content


    @mcp.tool()
    def download_figma_images_to_workspace(
            figma_url: str,
            save_directory: str = "figma-designs",
            image_format: str = "png",
            scale: float = 2.0,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        피그마 디자인 이미지를 작업공간에 다운로드하여 AI 에이전트가 직접 분석할 수 있도록 함
        
        Args:
            figma_url: 피그마 파일 URL (node-id 파라미터 포함 가능)
            save_directory: 이미지를 저장할 디렉토리 (기본값: figma_images)
            image_format: 이미지 포맷 (png, jpg, svg, pdf)
            scale: 이미지 스케일 (0.01 ~ 4.0, 기본값: 2.0)
            ctx: MCP 컨텍스트
            
        Returns:
            다운로드 결과 및 저장된 파일 경로 정보
        """
        session_id = ctx.session_id if ctx else "unknown"
        
        logger.info(f"피그마 이미지 다운로드 요청 - URL: {figma_url}, 디렉토리: {save_directory}")
        
        try:
            # 1. 피그마 파일 키와 노드 ID 추출
            file_key = figma_client.extract_file_key_from_url(figma_url)
            node_id = figma_client.extract_node_id_from_url(figma_url)
            
            if not file_key:
                return {
                    "status": "error",
                    "message": "피그마 URL에서 파일 키를 추출할 수 없습니다",
                    "session_id": session_id,
                    "troubleshooting": ["올바른 피그마 URL 형식인지 확인하세요"]
                }
            
            # 2. 피그마 API 연결 테스트
            if not figma_client.test_connection():
                return {
                    "status": "error",
                    "message": "피그마 API 연결에 실패했습니다",
                    "session_id": session_id,
                    "troubleshooting": ["FIGMA_API_TOKEN 환경변수 확인 필요"]
                }
            
            # 3. 노드 ID가 없는 경우 전체 파일의 주요 노드들 추출
            if not node_id:
                logger.info("노드 ID가 없어 전체 파일에서 주요 노드들을 추출합니다")
                design_info = figma_client.get_comprehensive_design_info(file_key)
                
                if design_info.get("error"):
                    return {
                        "status": "error",
                        "message": f"피그마 파일 정보 조회 실패: {design_info['error']}",
                        "session_id": session_id
                    }
                
                # 페이지별로 첫 번째 프레임들을 노드로 사용
                node_ids = []
                for page in design_info.get("pages", []):
                    if page.get("children_count", 0) > 0:
                        # 페이지의 첫 번째 자식 노드 ID 생성 (실제로는 더 정교한 로직 필요)
                        page_id = page.get("id", "")
                        if page_id:
                            node_ids.append(page_id)
                
                if not node_ids:
                    return {
                        "status": "error",
                        "message": "다운로드할 노드를 찾을 수 없습니다",
                        "session_id": session_id
                    }
            else:
                node_ids = [node_id]
            
            # 4. 작업공간 내 저장 디렉토리 생성 (프로젝트 설정 기반)
            typescript_project_path = PROJECT_CONFIG.get("typescript_project_path", os.getcwd())
            workspace_save_path = os.path.join(typescript_project_path, save_directory)
            
            # 5. 이미지 다운로드 실행
            download_result = figma_client.download_figma_images(
                file_key, node_ids, workspace_save_path, image_format, scale
            )
            
            if download_result.get("error"):
                return {
                    "status": "error",
                    "message": f"이미지 다운로드 실패: {download_result['error']}",
                    "session_id": session_id
                }
            
            # 6. 성공한 다운로드 결과 정리
            downloaded_files = []
            for success_item in download_result.get("success", []):
                downloaded_files.append({
                    "node_id": success_item["node_id"],
                    "file_path": success_item["saved_path"],
                    "filename": success_item["filename"],
                    "relative_path": os.path.relpath(success_item["saved_path"], os.getcwd())
                })
            
            # 7. AI 에이전트가 읽을 수 있는 파일 목록 제공
            ai_readable_files = []
            for file_info in downloaded_files:
                ai_readable_files.append({
                    "path": file_info["relative_path"],
                    "description": f"피그마 노드 {file_info['node_id']}의 디자인 이미지",
                    "type": "image",
                    "format": image_format
                })
            
            return {
                "status": "success",
                "message": f"피그마 이미지 다운로드 완료: {len(downloaded_files)}개 파일",
                "session_id": session_id,
                "download_summary": {
                    "total_requested": download_result["total_count"],
                    "successful_downloads": len(downloaded_files),
                    "failed_downloads": len(download_result.get("failed", [])),
                    "save_directory": workspace_save_path
                },
                "downloaded_files": downloaded_files,
                "ai_readable_files": ai_readable_files,
                "instructions": {
                    "ai_analysis": "다운로드된 이미지 파일들을 직접 읽어서 디자인을 분석할 수 있습니다",
                    "file_access": f"작업공간의 {save_directory} 디렉토리에서 이미지 파일들을 확인하세요",
                    "next_steps": "이미지 분석 후 컴포넌트 생성이나 디자인 토큰 추출을 진행할 수 있습니다"
                }
            }
            
        except Exception as e:
            logger.error(f"피그마 이미지 다운로드 중 오류 발생: {e}")
            return {
                "status": "error",
                "message": f"예상치 못한 오류가 발생했습니다: {str(e)}",
                "session_id": session_id,
                "troubleshooting": [
                    "피그마 URL이 올바른지 확인하세요",
                    "FIGMA_API_TOKEN이 설정되어 있는지 확인하세요",
                    "인터넷 연결 상태를 확인하세요"
                ]
            }


    @mcp.tool()
    def figma_to_storybook_workflow(
            figma_url: str,
            component_name: str,
            save_directory: str = "figma-designs",
            target_path: Optional[str] = None,
            image_format: str = "png",
            scale: float = 2.0,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        피그마 디자인을 이미지로 다운로드하고 AI가 분석한 후 스토리북까지 자동 생성하는 통합 워크플로우
        
        Args:
            figma_url: 피그마 파일 URL (node-id 파라미터 포함 가능)
            component_name: 생성할 컴포넌트 이름
            save_directory: 이미지를 저장할 디렉토리 (기본값: figma_images)
            target_path: 컴포넌트를 생성할 경로 (기본값: 프로젝트 루트)
            image_format: 이미지 포맷 (png, jpg, svg, pdf)
            scale: 이미지 스케일 (0.01 ~ 4.0, 기본값: 2.0)
            ctx: MCP 컨텍스트
            
        Returns:
            다운로드 결과, 컴포넌트 생성 결과, 스토리북 생성 결과
        """
        session_id = ctx.session_id if ctx else "unknown"
        
        logger.info(f"피그마→스토리북 통합 워크플로우 시작 - 컴포넌트: {component_name}, URL: {figma_url}")
        
        try:
            # 1단계: 피그마 이미지 다운로드
            logger.info("1단계: 피그마 이미지 다운로드 시작")
            download_result = download_figma_images_to_workspace(
                figma_url, save_directory, image_format, scale, ctx
            )
            
            if download_result.get("status") != "success":
                return {
                    "status": "error",
                    "message": f"이미지 다운로드 실패: {download_result.get('message')}",
                    "session_id": session_id,
                    "step": "image_download"
                }
            
            # 2단계: 피그마 디자인 정보 조회 (스토리북 생성을 위해)
            logger.info("2단계: 피그마 디자인 정보 조회")
            file_key = figma_client.extract_file_key_from_url(figma_url)
            node_id = figma_client.extract_node_id_from_url(figma_url)
            
            if node_id:
                # 특정 노드 정보 조회
                design_info = figma_client.get_specific_design_from_url(figma_url)
            else:
                # 전체 파일 정보 조회
                design_info = figma_client.get_comprehensive_design_info(file_key)
            
            if design_info.get("error"):
                return {
                    "status": "error",
                    "message": f"디자인 정보 조회 실패: {design_info['error']}",
                    "session_id": session_id,
                    "step": "design_analysis"
                }
            
            # 3단계: 컴포넌트 생성
            logger.info("3단계: Vue 컴포넌트 생성")
            component_result = generate_component_from_figma_design(
                figma_url, component_name, target_path, "", ctx
            )
            
            if component_result.get("status") != "success":
                return {
                    "status": "error",
                    "message": f"컴포넌트 생성 실패: {component_result.get('message')}",
                    "session_id": session_id,
                    "step": "component_generation",
                    "download_result": download_result
                }
            
            # 4단계: 스토리북 생성
            logger.info("4단계: 스토리북 생성")
            storybook_content = _generate_storybook_story_from_specific_design(component_name, design_info)
            
            # 스토리북 파일 저장
            component_dir = component_result.get("component_path", "")
            if component_dir:
                storybook_file_path = os.path.join(component_dir, f"{component_name}.stories.js")
                with open(storybook_file_path, 'w', encoding='utf-8') as f:
                    f.write(storybook_content)
                
                logger.info(f"스토리북 파일 생성 완료: {storybook_file_path}")
            else:
                logger.warning("컴포넌트 경로를 찾을 수 없어 스토리북 파일을 저장할 수 없습니다")
            
            # 5단계: 결과 정리
            logger.info("5단계: 워크플로우 완료")
            
            return {
                "status": "success",
                "message": f"피그마→스토리북 통합 워크플로우 완료: {component_name} 컴포넌트 및 스토리북 생성",
                "session_id": session_id,
                "workflow_summary": {
                    "component_name": component_name,
                    "figma_url": figma_url,
                    "total_steps": 5,
                    "completed_steps": 5
                },
                "step_results": {
                    "1_image_download": download_result,
                    "2_design_analysis": {
                        "status": "success",
                        "file_info": design_info.get("file_info"),
                        "node_info": design_info.get("node_info"),
                        "design_analysis": design_info.get("design_analysis")
                    },
                    "3_component_generation": component_result,
                    "4_storybook_generation": {
                        "status": "success",
                        "storybook_file": storybook_file_path if component_dir else None,
                        "content_preview": storybook_content[:200] + "..." if len(storybook_content) > 200 else storybook_content
                    },
                    "5_integration": {
                        "status": "success",
                        "message": "모든 단계가 성공적으로 완료되었습니다"
                    }
                },
                "generated_files": {
                    "images": download_result.get("downloaded_files", []),
                    "component": component_result.get("generated_files", []),
                    "storybook": [storybook_file_path] if component_dir else []
                },
                "ai_analysis_ready": {
                    "message": "다운로드된 이미지들을 AI가 직접 읽어서 추가 분석할 수 있습니다",
                    "image_files": download_result.get("ai_readable_files", [])
                },
                "next_steps": [
                    "Storybook에서 컴포넌트 확인",
                    "이미지 기반 추가 디자인 분석",
                    "컴포넌트 스타일 조정",
                    "테스트 케이스 추가"
                ]
            }
            
        except Exception as e:
            logger.error(f"피그마→스토리북 워크플로우 중 오류 발생: {e}")
            return {
                "status": "error",
                "message": f"통합 워크플로우 실행 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "troubleshooting": [
                    "피그마 URL이 올바른지 확인하세요",
                    "FIGMA_API_TOKEN이 설정되어 있는지 확인하세요",
                    "컴포넌트 이름이 유효한지 확인하세요",
                    "대상 경로에 쓰기 권한이 있는지 확인하세요"
                ]
            }
    
    # =================================================================
    # 프로젝트 분석 기반 적응형 FSD 생성 도구들
    # =================================================================
    
    @mcp.tool()
    def analyze_project_and_generate_adaptive_fsd(
        project_path: str,
        entity_name: str,
        display_name: str,
        api_path: str,
        package_path: str = "src",
        api_instance_type: str = "admin",
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        기존 프로젝트를 분석하여 맞춤형 FSD 구조 생성
        
        Args:
            project_path: 분석할 프로젝트 경로
            entity_name: 생성할 엔티티 이름 (예: User, Product)
            display_name: 표시 이름 (예: 사용자, 상품)
            api_path: API 경로 (예: /api/users)
            package_path: 생성할 패키지 경로 (기본값: src)
            api_instance_type: API 인스턴스 타입 (admin, aws, ncp, monitoring, vmware, notification, cmp)
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"프로젝트 분석 및 적응형 FSD 생성 요청 - 프로젝트: {project_path}, 엔티티: {entity_name}")
        
        try:
            # 입력 파라미터 검증
            logger.info("1단계: 입력 파라미터 검증 중...")
            if not project_path or not os.path.exists(project_path):
                return {
                    "status": "error",
                    "message": "프로젝트 경로가 올바르지 않습니다",
                    "session_id": session_id,
                    "step": "validation"
                }
            
            if not entity_name or not display_name or not api_path:
                return {
                    "status": "error",
                    "message": "엔티티 이름, 표시 이름, API 경로는 필수입니다",
                    "session_id": session_id,
                    "step": "validation"
                }
            
            # 2단계: 프로젝트 분석 및 적응형 FSD 생성
            logger.info("2단계: 프로젝트 분석 및 적응형 FSD 생성 중...")
            result = analyze_project_and_generate_adaptive_fsd(
                project_path=project_path,
                entity_name=entity_name,
                display_name=display_name,
                api_path=api_path,
                package_path=package_path,
                api_instance_type=api_instance_type
            )
            
            if result.get("status") != "success":
                return {
                    "status": "error",
                    "message": f"적응형 FSD 생성 실패: {result.get('message')}",
                    "session_id": session_id,
                    "step": "generation",
                    "details": result
                }
            
            # 3단계: 결과 정리
            logger.info("3단계: 결과 정리 중...")
            
            return {
                "status": "success",
                "message": f"프로젝트 패턴에 맞춰 {entity_name} 엔티티 생성 완료",
                "session_id": session_id,
                "workflow_summary": {
                    "project_path": project_path,
                    "entity_name": entity_name,
                    "display_name": display_name,
                    "api_path": api_path,
                    "total_steps": 3,
                    "completed_steps": 3
                },
                "analysis_result": result.get("analysis_result", {}),
                "generated_info": result.get("generated_info", {}),
                "recommendations": result.get("recommendations", []),
                "next_steps": [
                    "생성된 컴포넌트 확인",
                    "API 연동 테스트",
                    "스타일링 조정",
                    "라우터 설정 확인"
                ]
            }
            
        except Exception as e:
            logger.error(f"프로젝트 분석 및 적응형 FSD 생성 중 오류: {e}")
            import traceback
            logger.error(f"상세 오류: {traceback.format_exc()}")
            return {
                "status": "error",
                "message": f"적응형 FSD 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "프로젝트 경로가 올바른지 확인",
                    "프로젝트에 src 디렉토리가 있는지 확인",
                    "엔티티 이름이 올바른지 확인 (영문, PascalCase 권장)",
                    "API 경로가 올바른지 확인",
                    "패키지 경로에 쓰기 권한이 있는지 확인"
                ]
            }
    
    @mcp.tool()
    def analyze_project_structure_only(
        project_path: str,
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        프로젝트 구조만 분석 (FSD 생성 없이)
        
        Args:
            project_path: 분석할 프로젝트 경로
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"프로젝트 구조 분석 요청 - 프로젝트: {project_path}")
        
        try:
            from .frontend_generator import ProjectAnalyzer
            
            # 프로젝트 분석
            analyzer = ProjectAnalyzer(project_path)
            analysis_result = analyzer.analyze_project_structure()
            
            return {
                "status": "success",
                "message": f"프로젝트 구조 분석 완료: {project_path}",
                "session_id": session_id,
                "analysis_result": {
                    "fsd_pattern": analysis_result.fsd_pattern,
                    "ui_library": analysis_result.ui_library,
                    "styling_approach": analysis_result.styling_approach,
                    "component_patterns": analysis_result.component_patterns,
                    "api_patterns": analysis_result.api_patterns,
                    "routing_structure": analysis_result.routing_structure,
                    "existing_entities": analysis_result.existing_entities,
                    "directory_structure": analysis_result.directory_structure,
                    "naming_conventions": analysis_result.naming_conventions,
                    "template_preferences": analysis_result.template_preferences
                },
                "recommendations": [
                    f"감지된 FSD 패턴: {analysis_result.fsd_pattern}",
                    f"사용 중인 UI 라이브러리: {analysis_result.ui_library}",
                    f"스타일링 방식: {analysis_result.styling_approach}",
                    f"기존 엔티티 수: {len(analysis_result.existing_entities)}",
                    f"권장 디렉토리 구조: {len(analysis_result.directory_structure)}개 레이어"
                ]
            }
            
        except Exception as e:
            logger.error(f"프로젝트 구조 분석 중 오류: {e}")
            return {
                "status": "error",
                "message": f"프로젝트 구조 분석 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "프로젝트 경로가 올바른지 확인",
                    "프로젝트에 src 디렉토리가 있는지 확인",
                    "package.json 파일이 있는지 확인"
                ]
            }
    
    # =================================================================
    # Figma 스토리북 생성 도구들
    # =================================================================
    
    @mcp.tool()
    def generate_storybook_from_figma_url(
        figma_url: str,
        output_path: str,
        framework: str = "react",
        ui_library: str = "antd",
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Figma URL에서 스토리북 생성
        
        Args:
            figma_url: Figma 파일 URL
            output_path: 스토리북 출력 경로
            framework: 프레임워크 ('react', 'vue', 'angular')
            ui_library: UI 라이브러리 ('antd', 'element-plus', 'vuetify', 'quasar', 'cmp-ui')
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"Figma 스토리북 생성 요청 - URL: {figma_url}, 출력: {output_path}")
        
        try:
            from tools.figma_storybook_tools import generate_storybook_from_figma_url as generate_storybook
            
            result = generate_storybook(figma_url, output_path, framework, ui_library)
            result["session_id"] = session_id
            
            return result
            
        except Exception as e:
            logger.error(f"Figma 스토리북 생성 중 오류: {e}")
            return {
                "status": "error",
                "message": f"Figma 스토리북 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "Figma URL이 올바른지 확인",
                    "Figma API 토큰이 설정되어 있는지 확인",
                    "출력 경로에 쓰기 권한이 있는지 확인",
                    "지원되는 프레임워크인지 확인 (react, vue, angular)",
                    "지원되는 UI 라이브러리인지 확인 (antd, element-plus, vuetify, quasar, cmp-ui)"
                ]
            }
    
    @mcp.tool()
    def extract_figma_components(
        figma_url: str,
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Figma에서 컴포넌트 정보 추출
        
        Args:
            figma_url: Figma 파일 URL
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"Figma 컴포넌트 추출 요청 - URL: {figma_url}")
        
        try:
            from tools.figma_storybook_tools import extract_figma_components as extract_components
            
            result = extract_components(figma_url)
            result["session_id"] = session_id
            
            return result
            
        except Exception as e:
            logger.error(f"Figma 컴포넌트 추출 중 오류: {e}")
            return {
                "status": "error",
                "message": f"Figma 컴포넌트 추출 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "Figma URL이 올바른지 확인",
                    "Figma API 토큰이 설정되어 있는지 확인",
                    "파일에 접근 권한이 있는지 확인"
                ]
            }
    
    @mcp.tool()
    def generate_storybook_from_components_list(
        components_data: List[Dict[str, Any]],
        output_path: str,
        framework: str = "react",
        ui_library: str = "antd",
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        컴포넌트 데이터 리스트에서 스토리북 생성
        
        Args:
            components_data: 컴포넌트 데이터 리스트
            output_path: 스토리북 출력 경로
            framework: 프레임워크 ('react', 'vue', 'angular')
            ui_library: UI 라이브러리 ('antd', 'element-plus', 'vuetify', 'quasar', 'cmp-ui')
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"컴포넌트 리스트 스토리북 생성 요청 - 컴포넌트: {len(components_data)}개, 출력: {output_path}")
        
        try:
            from tools.figma_storybook_tools import generate_storybook_from_components_list as generate_from_components
            
            result = generate_from_components(components_data, output_path, framework, ui_library)
            result["session_id"] = session_id
            
            return result
            
        except Exception as e:
            logger.error(f"컴포넌트 리스트 스토리북 생성 중 오류: {e}")
            return {
                "status": "error",
                "message": f"컴포넌트 리스트 스토리북 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "컴포넌트 데이터 형식이 올바른지 확인",
                    "출력 경로에 쓰기 권한이 있는지 확인",
                    "지원되는 프레임워크인지 확인",
                    "지원되는 UI 라이브러리인지 확인"
                ]
            }
    
    @mcp.tool()
    def create_storybook_config(
        output_path: str,
        framework: str = "react",
        ui_library: str = "antd",
        component_prefix: str = "",
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        스토리북 설정 파일 생성
        
        Args:
            output_path: 스토리북 출력 경로
            framework: 프레임워크 ('react', 'vue', 'angular')
            ui_library: UI 라이브러리 ('antd', 'element-plus', 'vuetify', 'quasar', 'cmp-ui')
            component_prefix: 컴포넌트 접두사
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"스토리북 설정 생성 요청 - 출력: {output_path}, 프레임워크: {framework}")
        
        try:
            from tools.figma_storybook_tools import create_storybook_config as create_config
            
            result = create_config(output_path, framework, ui_library, component_prefix)
            result["session_id"] = session_id
            
            return result
            
        except Exception as e:
            logger.error(f"스토리북 설정 생성 중 오류: {e}")
            return {
                "status": "error",
                "message": f"스토리북 설정 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "출력 경로에 쓰기 권한이 있는지 확인",
                    "지원되는 프레임워크인지 확인",
                    "지원되는 UI 라이브러리인지 확인"
                ]
            }
    
    @mcp.tool()
    def analyze_figma_design_system(
        figma_url: str,
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        Figma 디자인 시스템 분석
        
        Args:
            figma_url: Figma 파일 URL
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"Figma 디자인 시스템 분석 요청 - URL: {figma_url}")
        
        try:
            from tools.figma_storybook_tools import analyze_figma_design_system as analyze_design_system
            
            result = analyze_design_system(figma_url)
            result["session_id"] = session_id
            
            return result
            
        except Exception as e:
            logger.error(f"Figma 디자인 시스템 분석 중 오류: {e}")
            return {
                "status": "error",
                "message": f"Figma 디자인 시스템 분석 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "Figma URL이 올바른지 확인",
                    "Figma API 토큰이 설정되어 있는지 확인",
                    "파일에 접근 권한이 있는지 확인"
                ]
            }
    
    @mcp.tool()
    def generate_storybook_for_existing_project(
        project_path: str,
        figma_url: str,
        framework: str = "vue",
        ui_library: str = "cmp-ui",
        ctx: Context = None
    ) -> Dict[str, Any]:
        """
        기존 프로젝트 구조에 맞게 Figma에서 스토리북 생성
        
        Args:
            project_path: 기존 프로젝트 경로
            figma_url: Figma 파일 URL
            framework: 프레임워크 ('vue', 'react')
            ui_library: UI 라이브러리 ('cmp-ui', 'antd', 'element-plus')
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"기존 프로젝트용 스토리북 생성 요청 - 프로젝트: {project_path}, Figma: {figma_url}")
        
        try:
            from tools.figma_storybook_tools import generate_storybook_from_figma_url as generate_storybook
            
            # 기존 프로젝트 구조 분석
            project_analysis = analyze_project_structure_only(project_path, ctx)
            if project_analysis.get("status") != "success":
                return {
                    "status": "error",
                    "message": f"프로젝트 구조 분석 실패: {project_analysis.get('message', 'Unknown error')}",
                    "session_id": session_id
                }
            
            # 분석 결과에서 UI 라이브러리 자동 감지
            detected_ui_library = project_analysis.get("analysis_result", {}).get("ui_library", ui_library)
            detected_framework = "vue" if detected_ui_library == "cmp-ui" else framework
            
            logger.info(f"감지된 설정 - 프레임워크: {detected_framework}, UI 라이브러리: {detected_ui_library}")
            
            # 기존 프로젝트 내에 스토리북 생성
            result = generate_storybook(figma_url, project_path, detected_framework, detected_ui_library)
            result["session_id"] = session_id
            result["project_analysis"] = project_analysis.get("analysis_result", {})
            
            return result
            
        except Exception as e:
            logger.error(f"기존 프로젝트용 스토리북 생성 중 오류: {e}")
            return {
                "status": "error",
                "message": f"기존 프로젝트용 스토리북 생성 중 오류 발생: {str(e)}",
                "session_id": session_id,
                "error_type": type(e).__name__,
                "troubleshooting": [
                    "프로젝트 경로가 올바른지 확인",
                    "Figma URL이 올바른지 확인",
                    "Figma API 토큰이 설정되어 있는지 확인",
                    "프로젝트에 쓰기 권한이 있는지 확인",
                    "지원되는 프레임워크인지 확인",
                    "지원되는 UI 라이브러리인지 확인"
                ]
            }
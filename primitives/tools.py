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
from config import FIGMA_CONFIG, BITBUCKET_CONFIG, LANGUAGE_REPOSITORIES
from clients.bitbucket_client import create_bitbucket_client
from config import FIGMA_CONFIG
from .prompts import K8sClusterManager
from .responses import ToolResponses, PromptTemplates, TestFrameworks
from .models import PodInfo, LogAnalyzer, AnalysisResult
from .analysis_utils import (
    generate_recommendation,
    get_priority_level,
    get_next_actions
)
from .openapi_generators import generate_go_openapi, generate_java_openapi
from .profiler import profile_go_performance

logger = logging.getLogger("FastMCPServer")
progress = {}


def setup_tools(mcp):
    """MCP Tool들을 등록하는 함수"""
    
    # MariaDB 도구들 등록
    setup_mariadb_tools(mcp)
    
    # OpenSearch 도구들 등록
    setup_opensearch_tools(mcp)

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

    # @mcp.tool()
    # def query_figma_design(
    #         project_info: str,
    #         language: str = "TypeScript",
    #         figma_url: Optional[str] = None,
    #         ctx: Context = None
    # ) -> Dict[str, Any]:
    #     """
    #     Figma 디자인 조회 Tool (TypeScript 워크플로우 전용)
    #     Args:
    #         project_info: 프로젝트 정보
    #         language: 프로그래밍 언어 (TypeScript)
    #         figma_url: Figma 파일 URL (선택사항, 환경변수에서 기본값 사용)
    #         ctx: MCP 실행 컨텍스트
    #     """
    #     session_id = getattr(ctx, "session_id", None) if ctx else None
    #
    #     logger.info(f"Figma 디자인 조회 요청 - 프로젝트: {project_info}")
    #
    #     # Figma URL 또는 파일 키 결정
    #     target_url = figma_url or FIGMA_CONFIG.get("file_url")
    #     file_key = None
    #
    #     if target_url:
    #         file_key = figma_client.extract_file_key_from_url(target_url)
    #     elif FIGMA_CONFIG.get("file_key"):
    #         file_key = FIGMA_CONFIG["file_key"]
    #
    #     # Figma API 연결 테스트
    #     if not figma_client.test_connection():
    #         return ToolResponses.figma_connection_error(
    #             language, project_info, session_id
    #         )
    #
    #     if not file_key:
    #         return ToolResponses.figma_file_missing(
    #             language, project_info, session_id
    #         )
    #
    #     # 실제 Figma 디자인 정보 조회
    #     try:
    #         design_info = figma_client.get_comprehensive_design_info(file_key)
    #
    #         if design_info.get("error"):
    #             return ToolResponses.figma_api_error(
    #                 language, project_info, design_info["error"], session_id
    #             )
    #
    #         # 개발에 유용한 정보 추출
    #         extracted_info = {
    #             "file_name": design_info["file_info"].get("name", ""),
    #             "last_modified": design_info["file_info"].get("lastModified", ""),
    #             "pages": design_info.get("pages", []),
    #             "design_tokens": design_info.get("design_tokens", {}),
    #             "components_count": len(design_info.get("design_tokens", {}).get("components", [])),
    #             "colors_count": len(design_info.get("design_tokens", {}).get("colors", {})),
    #             "typography_count": len(design_info.get("design_tokens", {}).get("typography", {}))
    #         }
    #
    #         # TypeScript 개발을 위한 구체적인 가이드라인 생성
    #         development_guidelines = []
    #
    #         # 컴포넌트 기반 가이드라인
    #         components = design_info.get("design_tokens", {}).get("components", [])
    #         if components:
    #             development_guidelines.append(f"🧩 **컴포넌트 구조**: {len(components)}개의 재사용 가능한 컴포넌트 확인됨")
    #             for comp in components[:3]:  # 처음 3개만 표시
    #                 development_guidelines.append(f"  - {comp.get('name', 'Unknown')}")
    #             if len(components) > 3:
    #                 development_guidelines.append(f"  - ... 외 {len(components) - 3}개")
    #
    #         # 색상 시스템 가이드라인
    #         colors = design_info.get("design_tokens", {}).get("colors", {})
    #         if colors:
    #             development_guidelines.append(f"🎨 **색상 시스템**: {len(colors)}개의 색상 토큰 확인됨")
    #             development_guidelines.append("  - CSS 변수 또는 TypeScript 상수로 정의 권장")
    #
    #         # 타이포그래피 가이드라인
    #         typography = design_info.get("design_tokens", {}).get("typography", {})
    #         if typography:
    #             development_guidelines.append(f"📝 **타이포그래피**: {len(typography)}개의 텍스트 스타일 확인됨")
    #             development_guidelines.append("  - styled-components 또는 CSS-in-JS로 구현 권장")
    #
    #         return ToolResponses.figma_data_retrieved(
    #             language, project_info, extracted_info,
    #             design_info.get("design_tokens", {}), development_guidelines, session_id
    #         )
    #
    #     except Exception as e:
    #         logger.error(f"Figma 디자인 조회 중 오류: {e}")
    #         return ToolResponses.figma_processing_error(
    #             language, project_info, str(e), session_id
    #         )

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
            test_results: str = "",
            target_branch: str = "dev",
            files_to_commit: Optional[List[str]] = None,
            working_directory: Optional[str] = None,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        언어별 Repository에 Pull Request 생성 Tool (커밋 포함)
        Args:
            language: 프로그래밍 언어 (Java, Go, TypeScript)
            pr_template: PR 템플릿 내용
            development_summary: 개발 내용 요약
            test_results: 테스트 결과
            target_branch: 타겟 브랜치 (기본값: dev)
            files_to_commit: 커밋할 특정 파일 목록 (None이면 모든 변경사항)
            working_directory: 작업 디렉토리 경로 (None이면 자동 생성)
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



"""
MCP 서버 Tool 핸들러들
"""
import logging
import os
from datetime import datetime
from typing import Optional, Dict, Any

from fastmcp import Context

from EmbeddingDocumentSearcher import EmbeddingDocumentSearcher
from figma_client import figma_client
from config import FIGMA_CONFIG
from .prompts import K8sClusterManager
from .responses import ToolResponses, PromptTemplates, TestFrameworks
from .models import PodInfo, LogAnalyzer
from .analysis_utils import (
    generate_recommendation, 
    get_priority_level, 
    get_next_actions
)

logger = logging.getLogger("FastMCPServer")
progress = {}


def setup_tools(mcp):
    """MCP Tool들을 등록하는 함수"""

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
    
    @mcp.tool()
    def query_functional_specification(
            user_input: str,
            language: str,
            ctx: Context = None
    ) -> Dict[str, Any]:
        """
        사용자 입력 코드/요구사항으로 개발 명세서 조회 Tool
        Args:
            user_input: 사용자가 입력한 코드 또는 요구사항
            language: 프로그래밍 언어
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"개발 명세서 조회 - 언어: {language}")
        
        # 기능 명세서 검색 (FunctionalSpecification 디렉토리에서)

        try:
            base_path = os.getcwd()
            func_spec_path = os.path.join(base_path, "docs/FunctionalSpecification/")

            searcher = EmbeddingDocumentSearcher(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                title_weight=0.2,
                body_weight=0.3,
                filename_weight=0.5
            )

            top_specifications = searcher.search_documents(
                query=user_input,
                documents_dir=func_spec_path,
                file_pattern="*.md",
                top_k=1
            )

            if top_specifications:
                return ToolResponses.functional_specification_completed(
                    language, user_input, top_specifications, session_id
                )
            else:
                return ToolResponses.functional_specification_not_found(
                    language, user_input, session_id
                )
                
        except Exception as e:
            logger.error(f"명세서 조회 중 오류: {e}")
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
            
            return ToolResponses.figma_data_retrieved(
                language, project_info, extracted_info, 
                design_info.get("design_tokens", {}), development_guidelines, session_id
            )
            
        except Exception as e:
            logger.error(f"Figma 디자인 조회 중 오류: {e}")
            return ToolResponses.figma_processing_error(
                language, project_info, str(e), session_id
            )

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
            standards_docs: 표준 문서 정보
            user_requirements: 사용자 요구사항
            figma_info: Figma 정보 (TypeScript의 경우)
            language: 프로그래밍 언어
            ctx: MCP 실행 컨텍스트
        """
        session_id = getattr(ctx, "session_id", None) if ctx else None
        
        logger.info(f"Cursor 개발 요청 생성 - 언어: {language}")
        
        # 개발 요청 메시지 생성
        development_request = {
            "language": language,
            "session_id": session_id,
            "development_prompt": "",
            "standards_applied": [],
            "requirements_summary": user_requirements
        }
        
        # 언어별 표준 문서 적용
        if standards_docs and "documents" in standards_docs:
            for doc in standards_docs["documents"]:
                development_request["standards_applied"].append(doc.get("title", doc.get("filename", "")))
        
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
            return {
                "success": False,
                "error": f"로그 조회 실패: {log_result.get('error', 'Unknown error')}"
            }

        log_content = log_result.get("log_content", "")
        if not log_content:
            return {
                "success": False,
                "error": "분석할 로그 내용이 없습니다."
            }

        # 로그 분석기 인스턴스 생성
        analyzer = LogAnalyzer()

        # 분석 결과 초기화
        analysis_result = {
            "success": True,
            "cluster_name": cluster_name,
            "namespace": namespace,
            "pod_name": log_result.get("pod_name"),
            "analysis_type": analysis_type,
            "total_log_lines": log_result.get("log_lines", 0),
            "analysis_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # 분석 타입에 따른 분석 수행
        try:
            if analysis_type in ["error", "all"]:
                analysis_result["error_analysis"] = analyzer.analyze_errors(log_content)

            if analysis_type in ["performance", "all"]:
                analysis_result["performance_analysis"] = analyzer.analyze_performance(log_content)

            if analysis_type in ["security", "all"]:
                analysis_result["security_analysis"] = analyzer.analyze_security(log_content)

            # 전체 요약 (all 타입인 경우)
            if analysis_type == "all":
                total_issues = (
                        analysis_result.get("error_analysis", {}).get("total_errors", 0) +
                        analysis_result.get("performance_analysis", {}).get("total_issues", 0) +
                        analysis_result.get("security_analysis", {}).get("total_issues", 0)
                )

                analysis_result["overall_summary"] = {
                    "total_issues_found": total_issues,
                    "recommendation": generate_recommendation(analysis_result),
                    "priority": get_priority_level(total_issues),
                    "next_actions": get_next_actions(analysis_result)
                }

            return analysis_result

        except Exception as e:
            return {
                "success": False,
                "error": f"로그 분석 중 오류 발생: {str(e)}",
                "type": type(e).__name__
            }

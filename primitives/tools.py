"""
MCP 서버 Tool 핸들러들
"""
import logging
from typing import Optional, Dict, Any, List

from fastmcp import Context

from EmbeddingDocumentSearcher import EmbeddingDocumentSearcher
from clients.figma_client import figma_client
from config import FIGMA_CONFIG, BITBUCKET_CONFIG, LANGUAGE_REPOSITORIES
from clients.bitbucket_client import create_bitbucket_client
from .responses import ToolResponses, PromptTemplates, TestFrameworks

logger = logging.getLogger("FastMCPServer")
progress = {}







def setup_tools(mcp):
    """MCP Tool들을 등록하는 함수"""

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
            import os
            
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



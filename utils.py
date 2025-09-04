"""
MCP 서버 유틸리티 함수들
"""

import glob
import logging
import os
from typing import Dict, List

from config import LANGUAGE_DOC_PATHS, ADDITIONAL_DOC_PATHS

logger = logging.getLogger("FastMCPServer")
registered_resources: List[Dict] = []

def scan_and_register_document_resources():
    """개발 표준 문서들을 스캔하여 MCP 리소스로 등록"""

    global registered_resources
    registered_resources.clear()

    # ✅ 실행 디렉토리 변동에 영향 안 받도록 파일 기준
    # base_path = os.path.dirname(__file__)

    base_path = os.getcwd()  # 현재 작업 디렉토리

    # 언어별 문서 스캔
    for language, doc_path in LANGUAGE_DOC_PATHS.items():
        full_doc_path = os.path.join(base_path, doc_path)

        if os.path.exists(full_doc_path):
            doc_files = glob.glob(os.path.join(full_doc_path, "*.md"))

            for doc_file in sorted(doc_files):
                filename = os.path.basename(doc_file)
                # 파일명에서 확장자 제거하고 URI 친화적으로 변환
                clean_name = filename.replace('.md', '').replace(' ', '_').replace('(', '').replace(')', '')

                resource_uri = f"docs://{language.lower()}/{clean_name}"
                registered_resources.append({
                    "uri": resource_uri,
                    "language": language,
                    "filename": filename,
                    "file_path": doc_file,
                    "clean_name": clean_name,
                    "category": "DevelopmentStandards"
                })

                logger.info(f"리소스 등록: {resource_uri}")

    # 추가 문서들 스캔 (FunctionalSpecification 등)
    for category, doc_path in ADDITIONAL_DOC_PATHS.items():
        full_doc_path = os.path.join(base_path, doc_path)

        if os.path.exists(full_doc_path):
            doc_files = glob.glob(os.path.join(full_doc_path, "*.md"))

            for doc_file in sorted(doc_files):
                filename = os.path.basename(doc_file)
                clean_name = filename.replace('.md', '').replace(' ', '_').replace('(', '').replace(')', '')

                resource_uri = f"docs://{category.lower()}/{clean_name}"
                registered_resources.append({
                    "uri": resource_uri,
                    "language": category,
                    "filename": filename,
                    "file_path": doc_file,
                    "clean_name": clean_name,
                    "category": category
                })

                logger.info(f"리소스 등록: {resource_uri}")

    logger.info(f"총 {len(registered_resources)}개 문서 리소스 등록 완료")
    return registered_resources


# def get_development_documents(language: str, project_root: str = None) -> Dict:
#     """
#     언어별 개발 표준 문서들을 읽어서 반환
#     Args:
#         language: 프로그래밍 언어
#         project_root: 프로젝트 루트 경로 (사용하지 않음, MCP 서버의 문서 사용)
#     Returns:
#         문서 목록과 내용
#     """
#     logger.info(f"{language} 언어의 개발 표준 문서를 확인합니다.")
#
#     if language not in LANGUAGE_DOC_PATHS:
#         return {
#             "error": f"지원하지 않는 언어입니다: {language}",
#             "supported_languages": list(LANGUAGE_DOC_PATHS.keys())
#         }
#
#     # MCP 서버의 현재 작업 디렉토리를 기준으로 문서 경로 설정
#     server_root = os.getcwd()  # MCP 서버의 현재 디렉토리
#     doc_path = os.path.join(server_root, LANGUAGE_DOC_PATHS[language])
#
#     logger.info(f"문서 검색 경로: {doc_path}")
#
#     if not os.path.exists(doc_path):
#         return {
#             "error": f"문서 디렉토리를 찾을 수 없습니다: {doc_path}",
#             "searched_path": doc_path,
#             "server_root": server_root,
#             "available_paths": [p for p in os.listdir(server_root) if os.path.isdir(os.path.join(server_root, p))]
#         }
#
#     # 언어별 문서 파일들 찾기
#     doc_files = glob.glob(os.path.join(doc_path, "*.md"))
#
#     if not doc_files:
#         return {
#             "error": f"{language} 언어의 문서를 찾을 수 없습니다",
#             "searched_path": doc_path
#         }
#
#     documents = {
#         "language": language,
#         "document_count": len(doc_files),
#         "documents": []
#     }
#
#     # 각 문서의 제목과 요약 정보 수집
#     for doc_file in sorted(doc_files):
#         try:
#             with open(doc_file, 'r', encoding='utf-8') as f:
#                 content = f.read()
#                 lines = content.split('\n')
#
#                 # 제목 추출 (첫 번째 # 라인)
#                 title = ""
#                 for line in lines:
#                     if line.startswith('#'):
#                         title = line.strip('# ').strip()
#                         break
#
#                 # 파일명과 기본 정보
#                 doc_info = {
#                     "filename": os.path.basename(doc_file),
#                     "title": title or os.path.basename(doc_file),
#                     "file_path": doc_file,
#                     "preview": content[:300] + "..." if len(content) > 300 else content
#                 }
#
#                 documents["documents"].append(doc_info)
#
#         except Exception as e:
#             logger.error(f"문서 읽기 오류 ({doc_file}): {e}")
#             continue
#
#     logger.info(f"{language} 언어 문서 {len(documents['documents'])}개 로드 완료")
#     return documents


# def read_specific_document(language: str, project_root: str, filename: str) -> Dict:
#     """
#     특정 개발 표준 문서의 전체 내용을 읽어서 반환
#     Args:
#         language: 프로그래밍 언어
#         project_root: 프로젝트 루트 경로 (사용하지 않음, MCP 서버의 문서 사용)
#         filename: 읽고자 하는 문서 파일명
#     Returns:
#         문서 전체 내용
#     """
#     if language not in LANGUAGE_DOC_PATHS:
#         return {"error": f"지원하지 않는 언어입니다: {language}"}
#
#     # MCP 서버의 현재 작업 디렉토리를 기준으로 문서 경로 설정
#     server_root = os.getcwd()  # MCP 서버의 현재 디렉토리
#     doc_path = os.path.join(server_root, LANGUAGE_DOC_PATHS[language], filename)
#
#     if not os.path.exists(doc_path):
#         return {"error": f"문서를 찾을 수 없습니다: {doc_path}"}
#
#     try:
#         with open(doc_path, 'r', encoding='utf-8') as f:
#             content = f.read()
#
#         return {
#             "language": language,
#             "filename": filename,
#             "full_content": content,
#             "file_path": doc_path
#         }
#
#     except Exception as e:
#         return {"error": f"문서 읽기 오류: {e}"}


# def get_language_tasks(language: str) -> List[str]:
#     """
#     언어에 따른 작업 목록 반환
#     Args:
#         language: 프로그래밍 언어
#     Returns:
#         작업 목록 리스트
#     """
#     from config import LANGUAGE_TASKS
#     return LANGUAGE_TASKS.get(language, [])


# def execute_typescript_task_internal(task_name: str, project_root: str) -> Dict:
#     """TypeScript 관련 작업 실행 (내부 함수) - 새로운 워크플로우"""
#     logger.info(f"TypeScript 작업 실행: {task_name}")
#
#     # Step 1: 언어에 따른 표준 문서 조회
#     if task_name == "언어에 따른 표준 문서 조회":
#         documents = get_development_documents("TypeScript", project_root)
#         if "error" in documents:
#             return {
#                 "task": task_name,
#                 "language": "TypeScript",
#                 "status": "error",
#                 "error": documents["error"],
#                 "project_root": project_root
#             }
#
#         return {
#             "task": task_name,
#             "language": "TypeScript",
#             "status": "completed",
#             "result": "TypeScript 개발 표준 문서 조회 완료",
#             "documents": documents,
#             "project_root": project_root,
#             "cursor_interaction": "표준 문서를 확인했습니다. 다음 단계를 진행하세요.",
#             "next_step": "사용자가 입력한 코드로 개발 명세서 조회"
#         }
#
#     # Step 2: 사용자가 입력한 코드로 개발 명세서 조회
#     elif task_name == "사용자가 입력한 코드로 개발 명세서 조회":
#         return {
#             "task": task_name,
#             "language": "TypeScript",
#             "status": "awaiting_user_input",
#             "result": "사용자 코드 입력 대기 중",
#             "project_root": project_root,
#             "cursor_interaction": "get_user_code_input tool을 사용하여 사용자 코드를 입력받으세요.",
#             "required_tool": "get_user_code_input",
#             "next_step": "Figma 조회"
#         }
#
#     # Step 3: Figma 조회
#     elif task_name == "Figma 조회":
#         return {
#             "task": task_name,
#             "language": "TypeScript",
#             "status": "awaiting_figma_info",
#             "result": "Figma 디자인 정보 확인 필요",
#             "project_root": project_root,
#             "cursor_interaction": "query_figma_design tool을 사용하여 Figma 정보를 확인하세요.",
#             "required_tool": "query_figma_design",
#             "next_step": "Figma, 표준 문서 기반으로 cursor에 개발 요청"
#         }
#
#     # Step 4: Figma, 표준 문서 기반으로 cursor에 개발 요청
#     elif task_name == "Figma, 표준 문서 기반으로 cursor에 개발 요청":
#         return {
#             "task": task_name,
#             "language": "TypeScript",
#             "status": "development_request_ready",
#             "result": "Cursor 개발 요청 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "request_cursor_development tool을 사용하여 개발을 요청하세요.",
#             "required_tool": "request_cursor_development",
#             "next_step": "테스트 코드 작성 및 검증"
#         }
#
#     # Step 5: 테스트 코드 작성 및 검증
#     elif task_name == "테스트 코드 작성 및 검증":
#         return {
#             "task": task_name,
#             "language": "TypeScript",
#             "status": "test_verification_ready",
#             "result": "테스트 코드 작성 및 검증 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "execute_test_verification tool을 사용하여 테스트를 진행하세요.",
#             "required_tool": "execute_test_verification",
#             "next_step": "PR 템플릿에 맞춰 PR 요청"
#         }
#
#     # Step 6: PR 템플릿에 맞춰 PR 요청
#     elif task_name == "PR 템플릿에 맞춰 PR 요청":
#         return {
#             "task": task_name,
#             "language": "TypeScript",
#             "status": "pr_template_ready",
#             "result": "PR 템플릿 생성 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "generate_pr_template tool을 사용하여 PR 템플릿을 생성하세요.",
#             "required_tool": "generate_pr_template",
#             "next_step": "워크플로우 완료"
#         }
#
#     # 기타 작업들에 대한 구현 (기존 호환성)
#     else:
#         result = TYPESCRIPT_TASK_IMPLEMENTATIONS.get(task_name, f"{task_name} 작업 실행 완료")
#         return {
#             "task": task_name,
#             "language": "TypeScript",
#             "status": "completed",
#             "result": result,
#             "project_root": project_root
#         }


# def execute_java_task_internal(task_name: str, project_root: str) -> Dict:
#     """Java 관련 작업 실행 (내부 함수) - 새로운 워크플로우"""
#     logger.info(f"Java 작업 실행: {task_name}")
#
#     # Step 1: 언어에 따른 표준 문서 조회
#     if task_name == "언어에 따른 표준 문서 조회":
#         documents = get_development_documents("Java", project_root)
#         if "error" in documents:
#             return {
#                 "task": task_name,
#                 "language": "Java",
#                 "status": "error",
#                 "error": documents["error"],
#                 "project_root": project_root
#             }
#
#         return {
#             "task": task_name,
#             "language": "Java",
#             "status": "completed",
#             "result": "Java 개발 표준 문서 조회 완료",
#             "documents": documents,
#             "project_root": project_root,
#             "cursor_interaction": "Java 표준 문서를 확인했습니다. 다음 단계를 진행하세요.",
#             "next_step": "사용자가 입력한 코드로 개발 명세서 조회"
#         }
#
#     # Step 2: 사용자가 입력한 코드로 개발 명세서 조회
#     elif task_name == "사용자가 입력한 코드로 개발 명세서 조회":
#         return {
#             "task": task_name,
#             "language": "Java",
#             "status": "awaiting_user_input",
#             "result": "사용자 코드 입력 대기 중",
#             "project_root": project_root,
#             "cursor_interaction": "get_user_code_input tool을 사용하여 사용자 코드를 입력받으세요.",
#             "required_tool": "get_user_code_input",
#             "next_step": "표준 문서에 맞춰 cursor에 개발 요청"
#         }
#
#     # Step 3: 표준 문서에 맞춰 cursor에 개발 요청
#     elif task_name == "표준 문서에 맞춰 cursor에 개발 요청":
#         return {
#             "task": task_name,
#             "language": "Java",
#             "status": "development_request_ready",
#             "result": "Cursor 개발 요청 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "request_cursor_development tool을 사용하여 개발을 요청하세요.",
#             "required_tool": "request_cursor_development",
#             "next_step": "테스트 코드 작성 및 검증"
#         }
#
#     # Step 4: 테스트 코드 작성 및 검증
#     elif task_name == "테스트 코드 작성 및 검증":
#         return {
#             "task": task_name,
#             "language": "Java",
#             "status": "test_verification_ready",
#             "result": "테스트 코드 작성 및 검증 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "execute_test_verification tool을 사용하여 테스트를 진행하세요.",
#             "required_tool": "execute_test_verification",
#             "next_step": "PR 템플릿에 맞춰 PR 요청"
#         }
#
#     # Step 5: PR 템플릿에 맞춰 PR 요청
#     elif task_name == "PR 템플릿에 맞춰 PR 요청":
#         return {
#             "task": task_name,
#             "language": "Java",
#             "status": "pr_template_ready",
#             "result": "PR 템플릿 생성 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "generate_pr_template tool을 사용하여 PR 템플릿을 생성하세요.",
#             "required_tool": "generate_pr_template",
#             "next_step": "워크플로우 완료"
#         }
#
#     # 기타 작업들에 대한 구현 (기존 호환성)
#     else:
#         result = JAVA_TASK_IMPLEMENTATIONS.get(task_name, f"{task_name} 작업 실행 완료")
#         return {
#             "task": task_name,
#             "language": "Java",
#             "status": "completed",
#             "result": result,
#             "project_root": project_root
#         }


# def execute_go_task_internal(task_name: str, project_root: str) -> Dict:
#     """Go 관련 작업 실행 (내부 함수) - 새로운 워크플로우"""
#     logger.info(f"Go 작업 실행: {task_name}")
#
#     # Step 1: 언어에 따른 표준 문서 조회
#     if task_name == "언어에 따른 표준 문서 조회":
#         documents = get_development_documents("Go", project_root)
#         if "error" in documents:
#             return {
#                 "task": task_name,
#                 "language": "Go",
#                 "status": "error",
#                 "error": documents["error"],
#                 "project_root": project_root
#             }
#
#         return {
#             "task": task_name,
#             "language": "Go",
#             "status": "completed",
#             "result": "Go 개발 표준 문서 조회 완료",
#             "documents": documents,
#             "project_root": project_root,
#             "cursor_interaction": "Go 표준 문서를 확인했습니다. 다음 단계를 진행하세요.",
#             "next_step": "사용자가 입력한 코드로 개발 명세서 조회"
#         }
#
#     # Step 2: 사용자가 입력한 코드로 개발 명세서 조회
#     elif task_name == "사용자가 입력한 코드로 개발 명세서 조회":
#         return {
#             "task": task_name,
#             "language": "Go",
#             "status": "awaiting_user_input",
#             "result": "사용자 코드 입력 대기 중",
#             "project_root": project_root,
#             "cursor_interaction": "get_user_code_input tool을 사용하여 사용자 코드를 입력받으세요.",
#             "required_tool": "get_user_code_input",
#             "next_step": "표준 문서에 맞춰 cursor에 개발 요청"
#         }
#
#     # Step 3: 표준 문서에 맞춰 cursor에 개발 요청
#     elif task_name == "표준 문서에 맞춰 cursor에 개발 요청":
#         return {
#             "task": task_name,
#             "language": "Go",
#             "status": "development_request_ready",
#             "result": "Cursor 개발 요청 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "request_cursor_development tool을 사용하여 개발을 요청하세요.",
#             "required_tool": "request_cursor_development",
#             "next_step": "테스트 코드 작성 및 검증"
#         }
#
#     # Step 4: 테스트 코드 작성 및 검증
#     elif task_name == "테스트 코드 작성 및 검증":
#         return {
#             "task": task_name,
#             "language": "Go",
#             "status": "test_verification_ready",
#             "result": "테스트 코드 작성 및 검증 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "execute_test_verification tool을 사용하여 테스트를 진행하세요.",
#             "required_tool": "execute_test_verification",
#             "next_step": "PR 템플릿에 맞춰 PR 요청"
#         }
#
#     # Step 5: PR 템플릿에 맞춰 PR 요청
#     elif task_name == "PR 템플릿에 맞춰 PR 요청":
#         return {
#             "task": task_name,
#             "language": "Go",
#             "status": "pr_template_ready",
#             "result": "PR 템플릿 생성 준비 완료",
#             "project_root": project_root,
#             "cursor_interaction": "generate_pr_template tool을 사용하여 PR 템플릿을 생성하세요.",
#             "required_tool": "generate_pr_template",
#             "next_step": "워크플로우 완료"
#         }
#
#     # 기타 작업들에 대한 구현 (기존 호환성)
#     else:
#         result = GO_TASK_IMPLEMENTATIONS.get(task_name, f"{task_name} 작업 실행 완료")
#         return {
#             "task": task_name,
#             "language": "Go",
#             "status": "completed",
#             "result": result,
#             "project_root": project_root
#         }


# def execute_language_tasks(language: str, task_list: List[str], meta_data: Dict) -> Dict:
#     """
#     언어별 작업 목록 실행
#     Args:
#         language: 프로그래밍 언어
#         task_list: 실행할 작업 목록
#         meta_data: 프로젝트 메타 데이터
#     Returns:
#         실행 결과
#     """
#     logger.info(f"{language} 언어에 대한 작업 실행 시작")
#
#     results = {
#         "language": language,
#         "total_tasks": len(task_list),
#         "completed_tasks": 0,
#         "task_results": []
#     }
#
#     for i, task in enumerate(task_list, 1):
#         logger.info(f"[{i}/{len(task_list)}] 실행 중: {task}")
#
#         # 언어별 실제 작업 실행
#         task_result = None
#         try:
#             if language == "TypeScript":
#                 task_result = execute_typescript_task_internal(task, meta_data.get("project_root", ""))
#             elif language == "Java":
#                 task_result = execute_java_task_internal(task, meta_data.get("project_root", ""))
#             elif language == "Go":
#                 task_result = execute_go_task_internal(task, meta_data.get("project_root", ""))
#             else:
#                 task_result = {
#                     "task_name": task,
#                     "status": "completed",
#                     "result": f"{language} 환경에서 {task} 작업 완료"
#                 }
#         except Exception as e:
#             logger.error(f"작업 실행 중 오류 발생: {e}")
#             task_result = {
#                 "task_name": task,
#                 "status": "error",
#                 "error": str(e)
#             }
#
#         if task_result:
#             results["task_results"].append(task_result)
#             if task_result.get("status") == "completed":
#                 results["completed_tasks"] += 1
#
#         logger.info(f"[{i}/{len(task_list)}] 완료: {task}")
#
#     logger.info(f"{language} 모든 작업 완료 ({results['completed_tasks']}/{results['total_tasks']})")
#     return results


def register_individual_document_resources(mcp):
    """각 문서를 개별 리소스로 등록"""
    scan_and_register_document_resources()

    # 각 문서에 대해 개별 리소스 핸들러 생성
    for resource in registered_resources:
        uri = resource["uri"]
        file_path = resource["file_path"]

        # 클로저를 사용하여 각 문서별 핸들러 생성
        def create_doc_handler(doc_path):
            def handler() -> str:
                try:
                    with open(doc_path, 'r', encoding='utf-8') as f:
                        return f.read()
                except Exception as e:
                    logger.error(f"문서 읽기 오류 ({doc_path}): {e}")
                    return f"Error reading document: {e}"
            return handler

        # 동적으로 리소스 등록
        mcp.resource(uri)(create_doc_handler(file_path))
        logger.info(f"개별 리소스 등록: {uri}")

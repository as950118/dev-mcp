#!/usr/bin/env python3
"""
MCP 개발 워크플로우 테스트 스크립트
"""
import json
import logging
import sys

from config import FIGMA_CONFIG
# 현재 디렉토리를 Python 패스에 추가
from clients.figma_client import figma_client
from primitives.tools import setup_tools

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("WorkflowTest")


class MockMCP:
    """테스트용 Mock MCP 객체"""

    def __init__(self):
        self.tools = {}

    def tool(self):
        """Tool 데코레이터 Mock"""

        def decorator(func):
            self.tools[func.__name__] = func
            return func

        return decorator


class MockContext:
    """테스트용 Mock Context 객체"""

    def __init__(self, session_id: str = "test_session"):
        self.session_id = session_id


def test_figma_connection():
    """Figma API 연결 테스트"""
    logger.info("=== Figma 연결 테스트 ===")

    if not FIGMA_CONFIG.get("api_token"):
        logger.warning("❌ Figma API 토큰이 설정되지 않았습니다.")
        logger.info("환경변수 FIGMA_API_TOKEN을 설정해주세요.")
        return False

    connection_ok = figma_client.test_connection()
    if connection_ok:
        logger.info("✅ Figma API 연결 성공!")
        return True
    else:
        logger.error("❌ Figma API 연결 실패!")
        return False


def test_figma_file_access():
    """Figma 파일 접근 테스트"""
    logger.info("=== Figma 파일 접근 테스트 ===")

    file_url = FIGMA_CONFIG.get("file_url")
    if not file_url:
        logger.warning("❌ Figma 파일 URL이 설정되지 않았습니다.")
        logger.info("환경변수 FIGMA_FILE_URL을 설정해주세요.")
        return False

    file_key = figma_client.extract_file_key_from_url(file_url)
    if not file_key:
        logger.error("❌ Figma URL에서 파일 키 추출 실패!")
        return False

    logger.info(f"📄 파일 키: {file_key}")

    file_info = figma_client.get_file_nodes(file_key, ["271-81954"])

    if file_info:
        logger.info(f"✅ 파일 정보 조회 성공: {file_info.get('name', 'Unknown')}")
        with open("figma_nodes.json", "w", encoding="utf-8") as f:
            json.dump(file_info, f, ensure_ascii=False, indent=2)
        return True
    else:
        logger.error("❌ 파일 정보 조회 실패!")
        return False


def test_individual_tools():
    """개별 도구 기능 테스트"""
    logger.info("=== 개별 도구 테스트 ===")

    # Mock MCP 설정
    mock_mcp = MockMCP()
    setup_tools(mock_mcp)

    # Mock Context
    ctx = MockContext()

    # 테스트 데이터
    test_project = "/tmp/test_project"
    test_language = "TypeScript"
    test_requirements = "로그인 페이지 구현"

    results = {}

    try:
        # 1. 프로젝트 언어 설정 테스트
        logger.info("1️⃣ 프로젝트 언어 설정 테스트")
        if "get_project_language" in mock_mcp.tools:
            result = mock_mcp.tools["get_project_language"](test_project, test_language, ctx)
            results["project_language"] = result
            logger.info(f"   결과: {result.get('status', 'unknown')}")

        # 2. 기능 명세서 조회 테스트
        logger.info("2️⃣ 기능 명세서 조회 테스트")
        if "query_functional_specification" in mock_mcp.tools:
            result = mock_mcp.tools["query_functional_specification"](test_requirements, test_language, ctx)
            results["functional_spec"] = result
            logger.info(f"   결과: {result.get('status', 'unknown')}")

        # 3. Figma 조회 테스트 (연결이 가능한 경우만)
        if test_figma_connection():
            logger.info("3️⃣ Figma 조회 테스트")
            if "query_figma_design" in mock_mcp.tools:
                result = mock_mcp.tools["query_figma_design"](
                    f"테스트 프로젝트: {test_project}", test_language, None, ctx
                )
                results["figma_design"] = result
                logger.info(f"   결과: {result.get('status', 'unknown')}")
        else:
            logger.info("3️⃣ Figma 조회 테스트 건너뛰기 (연결 불가)")
            results["figma_design"] = {"status": "skipped", "reason": "connection_failed"}

        # 4. 개발 요청 테스트
        logger.info("4️⃣ 개발 요청 테스트")
        if "request_cursor_development" in mock_mcp.tools:
            standards_docs = {"language": test_language, "documents": []}
            figma_info = results.get("figma_design") if results.get("figma_design", {}).get(
                "status") == "figma_data_retrieved" else None

            result = mock_mcp.tools["request_cursor_development"](
                standards_docs, test_requirements, figma_info, test_language, ctx
            )
            results["development_request"] = result
            logger.info(f"   결과: {result.get('status', 'unknown')}")

        # 5. 테스트 검증 테스트
        logger.info("5️⃣ 테스트 검증 테스트")
        if "execute_test_verification" in mock_mcp.tools:
            result = mock_mcp.tools["execute_test_verification"](test_language, "테스트 코드 정보", ctx)
            results["test_verification"] = result
            logger.info(f"   결과: {result.get('status', 'unknown')}")

        # 6. PR 템플릿 테스트
        logger.info("6️⃣ PR 템플릿 테스트")
        if "generate_pr_template" in mock_mcp.tools:
            result = mock_mcp.tools["generate_pr_template"](test_language, "개발 완료", "테스트 통과", ctx)
            results["pr_template"] = result
            logger.info(f"   결과: {result.get('status', 'unknown')}")

        logger.info("✅ 모든 개별 도구 테스트 완료!")
        return results

    except Exception as e:
        logger.error(f"❌ 개별 도구 테스트 중 오류: {e}")
        return results


def test_integrated_workflow():
    """통합 워크플로우 테스트"""
    logger.info("=== 통합 워크플로우 테스트 ===")

    # Mock MCP 설정
    mock_mcp = MockMCP()
    setup_tools(mock_mcp)

    # Mock Context
    ctx = MockContext()

    # 테스트 데이터
    test_project = "/tmp/test_project"
    test_language = "TypeScript"
    test_requirements = "사용자 대시보드 페이지 구현"
    test_figma_url = FIGMA_CONFIG.get("file_url")

    try:
        if "execute_development_workflow" in mock_mcp.tools:
            logger.info("🚀 통합 워크플로우 실행 중...")
            result = mock_mcp.tools["execute_development_workflow"](
                test_project, test_language, test_requirements, test_figma_url, ctx
            )

            status = result.get("status", "unknown")
            logger.info(f"📊 워크플로우 상태: {status}")

            if status == "workflow_completed":
                logger.info("✅ 통합 워크플로우 테스트 성공!")

                # 결과 요약 출력
                summary = result.get("workflow_summary", {})
                logger.info(f"   📁 프로젝트: {summary.get('project_root')}")
                logger.info(f"   🔤 언어: {summary.get('language')}")
                logger.info(f"   🎨 Figma 포함: {summary.get('figma_included')}")
                logger.info(f"   ✔️ 완료 단계: {summary.get('steps_completed')}")

                return True
            else:
                logger.error(f"❌ 통합 워크플로우 실패: {result.get('message', 'Unknown error')}")
                if "error" in result:
                    logger.error(f"   오류 세부사항: {result['error']}")
                return False
        else:
            logger.error("❌ execute_development_workflow 도구를 찾을 수 없습니다!")
            return False

    except Exception as e:
        logger.error(f"❌ 통합 워크플로우 테스트 중 오류: {e}")
        return False


def test_workflow_status():
    """워크플로우 상태 조회 테스트"""
    logger.info("=== 워크플로우 상태 조회 테스트 ===")

    # Mock MCP 설정
    mock_mcp = MockMCP()
    setup_tools(mock_mcp)

    # Mock Context
    ctx = MockContext()

    try:
        if "get_workflow_status" in mock_mcp.tools:
            result = mock_mcp.tools["get_workflow_status"](None, ctx)

            status = result.get("status", "unknown")
            logger.info(f"📊 상태 조회 결과: {status}")

            if "available_workflows" in result:
                workflows = result["available_workflows"]
                logger.info(f"🔧 사용 가능한 워크플로우: {', '.join(workflows)}")

            logger.info("✅ 워크플로우 상태 조회 테스트 성공!")
            return True
        else:
            logger.error("❌ get_workflow_status 도구를 찾을 수 없습니다!")
            return False

    except Exception as e:
        logger.error(f"❌ 워크플로우 상태 조회 테스트 중 오류: {e}")
        return False


def main():
    """메인 테스트 실행 함수"""
    logger.info("🧪 MCP 개발 워크플로우 테스트 시작")
    logger.info("=" * 50)

    test_results = {
        "figma_connection": False,
        "figma_file_access": False,
        "individual_tools": False,
        "integrated_workflow": False,
        "workflow_status": False
    }

    # 1. Figma 연결 테스트
    test_results["figma_connection"] = test_figma_connection()
    print()

    # 2. Figma 파일 접근 테스트 (연결이 성공한 경우만)
    if test_results["figma_connection"]:
        test_results["figma_file_access"] = test_figma_file_access()
    else:
        logger.info("=== Figma 파일 접근 테스트 건너뛰기 ===")
    print()

    # # 3. 개별 도구 테스트
    # individual_results = test_individual_tools()
    # test_results["individual_tools"] = len(individual_results) > 0
    # print()
    #
    # # 4. 통합 워크플로우 테스트
    # test_results["integrated_workflow"] = test_integrated_workflow()
    # print()
    #
    # # 5. 워크플로우 상태 조회 테스트
    # test_results["workflow_status"] = test_workflow_status()
    # print()

    # # 결과 요약
    # logger.info("📋 테스트 결과 요약")
    # logger.info("=" * 50)
    # for test_name, result in test_results.items():
    #     status = "✅ 성공" if result else "❌ 실패"
    #     logger.info(f"{test_name}: {status}")
    #
    # success_count = sum(test_results.values())
    # total_count = len(test_results)
    #
    # logger.info(f"\n🎯 전체 결과: {success_count}/{total_count} 테스트 성공")
    #
    # if success_count == total_count:
    #     logger.info("🎉 모든 테스트가 성공했습니다!")
    #     return 0
    # else:
    #     logger.warning("⚠️  일부 테스트가 실패했습니다. 설정을 확인해주세요.")
    #     return 1


if __name__ == "__main__":
    sys.exit(main())

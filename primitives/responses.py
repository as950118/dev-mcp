"""
MCP 서버 Tool 응답 템플릿 관리
모든 tool 함수의 return 값들을 중앙에서 관리하여 수정 용이성을 높임
"""

from typing import Dict, Any, List, Optional


class ToolResponses:
    """Tool 함수들의 응답 템플릿을 관리하는 클래스"""

    @staticmethod
    def get_project_language_success(
        project_root: str,
        language: str
    ) -> Dict[str, str]:
        """프로젝트 언어 설정 성공 응답"""
        return {
            "project_root": project_root,
            "language": language,
            "status": "init"
        }

    @staticmethod
    def functional_specification_completed(
        language: str,
        user_input: str,
        specifications: List[Dict],
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """기능 명세서 조회 완료 응답"""
        return {
            "status": "completed",
            "language": language,
            "user_input": user_input,
            "specifications_found": len(specifications),
            "specifications": specifications,
            "session_id": session_id,
            "message": f"사용자 입력을 기반으로 {len(specifications)}개의 기능 명세서를 찾았습니다."
        }

    @staticmethod
    def functional_specification_not_found(
        language: str,
        user_input: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """기능 명세서를 찾을 수 없을 때 응답"""
        return {
            "status": "no_specifications",
            "language": language,
            "user_input": user_input,
            "message": "기능 명세서 디렉토리를 찾을 수 없습니다.",
            "session_id": session_id
        }

    @staticmethod
    def functional_specification_error(
        language: str,
        error: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """기능 명세서 조회 오류 응답"""
        return {
            "status": "error",
            "language": language,
            "error": error,
            "session_id": session_id
        }

    @staticmethod
    def figma_connection_error(
        language: str,
        project_info: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Figma API 연결 오류 응답"""
        return {
            "status": "figma_connection_error",
            "language": language,
            "project_info": project_info,
            "session_id": session_id,
            "error": "Figma API 연결에 실패했습니다. FIGMA_API_TOKEN을 확인해주세요.",
            "setup_instructions": [
                "1. Figma에서 Personal Access Token 생성",
                "2. 환경변수 FIGMA_API_TOKEN에 토큰 설정",
                "3. FIGMA_FILE_URL 또는 FIGMA_FILE_KEY 설정"
            ]
        }

    @staticmethod
    def figma_file_missing(
        language: str,
        project_info: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Figma 파일 키 누락 응답"""
        return {
            "status": "figma_file_missing",
            "language": language,
            "project_info": project_info,
            "session_id": session_id,
            "message": "Figma 파일 키 또는 URL이 필요합니다.",
            "instructions": "figma_url 파라미터로 Figma 파일 URL을 제공하거나, 환경변수 FIGMA_FILE_URL을 설정해주세요."
        }

    @staticmethod
    def figma_api_error(
        language: str,
        project_info: str,
        error: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Figma API 오류 응답"""
        return {
            "status": "figma_api_error",
            "language": language,
            "project_info": project_info,
            "session_id": session_id,
            "error": error
        }

    @staticmethod
    def figma_data_retrieved(
        language: str,
        project_info: str,
        extracted_info: Dict,
        design_tokens: Dict,
        development_guidelines: List[str],
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Figma 데이터 조회 성공 응답"""
        return {
            "status": "figma_data_retrieved",
            "language": language,
            "project_info": project_info,
            "session_id": session_id,
            "figma_file_info": extracted_info,
            "design_tokens": design_tokens,
            "development_guidelines": development_guidelines,
            "implementation_recommendations": [
                "🔧 **React/TypeScript 구조**: 컴포넌트 기반 아키텍처 적용",
                "🎨 **스타일링**: styled-components 또는 CSS modules 사용",
                "📱 **반응형**: 모바일 우선 디자인 접근법",
                "♿ **접근성**: ARIA 속성 및 시맨틱 HTML 적용",
                "🚀 **성능**: 이미지 최적화 및 지연 로딩 구현"
            ],
            "next_action": "Figma 디자인 정보를 바탕으로 TypeScript 개발 진행"
        }

    @staticmethod
    def figma_processing_error(
        language: str,
        project_info: str,
        error: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Figma 처리 오류 응답"""
        return {
            "status": "figma_processing_error",
            "language": language,
            "project_info": project_info,
            "session_id": session_id,
            "error": f"Figma 디자인 처리 중 오류가 발생했습니다: {error}",
            "fallback_action": "수동으로 Figma 디자인 요소를 확인하여 개발을 진행해주세요."
        }

    @staticmethod
    def development_request_ready(
        language: str,
        development_prompt: str,
        development_guidelines: Dict,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """개발 요청 준비 완료 응답"""
        return {
            "status": "development_request_ready",
            "language": language,
            "session_id": session_id,
            "cursor_prompt": development_prompt,
            "next_action": "Cursor에서 위 프롬프트를 사용하여 개발을 진행하세요.",
            "development_guidelines": development_guidelines
        }

    @staticmethod
    def test_verification_ready(
        language: str,
        framework_info: Dict,
        test_prompt: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """테스트 검증 준비 완료 응답"""
        return {
            "status": "test_verification_ready",
            "language": language,
            "session_id": session_id,
            "test_framework_info": framework_info,
            "test_prompt": test_prompt,
            "next_action": [
                                {
                                  "type": "code_generation",
                                  "description": "test_prompt를 참고하여 테스트 코드 작성",
                                  "language": "python"
                                },
                                {
                                  "type": "code_execution",
                                  "description": "생성된 테스트 코드 실행하여 검증"
                                },
                                {
                                  "type": "tool_call",
                                  "tool": "pr_template_generated",
                                  "description": "PR 템플릿 생성"
                                }
                              ]
        }

    @staticmethod
    def pr_template_generated(
        language: str,
        pr_template: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """PR 템플릿 생성 완료 응답"""
        return {
            "status": "pr_template_generated",
            "language": language,
            "session_id": session_id,
            "pr_template": pr_template,
            "template_file_suggestion": f".github/pull_request_template_{language.lower()}.md",
            "next_action": "생성된 PR 템플릿을 복사하여 Pull Request 생성 시 사용하세요. create_pull_request PR 요청",
            "message": f"{language} 프로젝트용 PR 템플릿이 생성되었습니다."
        }

    @staticmethod
    def pr_creation_success(
        language: str,
        pr_result: Dict[str, Any],
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """PR 생성 성공 응답"""
        return {
            "status": "pr_creation_success",
            "language": language,
            "session_id": session_id,
            "pr_info": pr_result.get("pr_info", {}),
            "repository": pr_result.get("repository"),
            "source_branch": pr_result.get("source_branch"),
            "target_branch": pr_result.get("target_branch"),
            "pr_url": pr_result.get("pr_url"),
            "pr_id": pr_result.get("pr_id"),
            "message": f"✅ {language} 프로젝트에 Pull Request가 성공적으로 생성되었습니다!",
            "next_action": "생성된 PR을 검토하고 필요한 경우 추가 커밋을 진행하세요."
        }

    @staticmethod
    def pr_creation_error(
        language: str,
        error_message: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """PR 생성 실패 응답"""
        return {
            "status": "pr_creation_error",
            "language": language,
            "session_id": session_id,
            "error": error_message,
            "message": f"❌ {language} 프로젝트 PR 생성에 실패했습니다.",
            "troubleshooting": [
                "Bitbucket App Password가 올바르게 설정되었는지 확인하세요",
                "Repository 접근 권한이 있는지 확인하세요",
                "네트워크 연결 상태를 확인하세요",
                "타겟 브랜치가 존재하는지 확인하세요"
            ]
        }

    @staticmethod
    def workflow_completed(
        language: str,
        workflow_summary: Dict,
        results: Dict,
        cursor_prompt: str,
        test_guidelines: str,
        pr_template: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """워크플로우 완료 응답"""
        return {
            "status": "workflow_completed",
            "language": language,
            "session_id": session_id,
            "workflow_summary": workflow_summary,
            "results": results,
            "cursor_development_prompt": cursor_prompt,
            "test_guidelines": test_guidelines,
            "pr_template": pr_template,
            "message": f"✅ {language} 개발 워크플로우가 성공적으로 완료되었습니다!"
        }

    @staticmethod
    def workflow_failed(
        language: str,
        failed_step: int,
        error: str,
        results: Dict,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """워크플로우 실패 응답"""
        return {
            "status": "workflow_failed",
            "language": language,
            "failed_step": failed_step,
            "error": error,
            "session_id": session_id,
            "results": results
        }

    @staticmethod
    def workflow_error(
        language: str,
        error: str,
        partial_results: Dict,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """워크플로우 오류 응답"""
        return {
            "status": "workflow_error",
            "language": language,
            "session_id": session_id,
            "error": error,
            "partial_results": partial_results,
            "message": "워크플로우 실행 중 오류가 발생했습니다. 부분 결과를 확인해주세요."
        }

    @staticmethod
    def workflow_status_found(
        session_id: str,
        project_info: Dict,
        available_workflows: List[str],
        current_workflow: str,
        workflow_steps: List[str]
    ) -> Dict[str, Any]:
        """워크플로우 상태 조회 성공 응답"""
        return {
            "status": "status_found",
            "session_id": session_id,
            "project_info": project_info,
            "available_workflows": available_workflows,
            "current_workflow": current_workflow,
            "workflow_steps": workflow_steps
        }

    @staticmethod
    def workflow_status_not_found(
        session_id: Optional[str],
        available_workflows: List[str]
    ) -> Dict[str, Any]:
        """워크플로우 상태 없음 응답"""
        return {
            "status": "no_status",
            "session_id": session_id,
            "message": "진행 중인 워크플로우가 없습니다.",
            "available_workflows": available_workflows,
            "suggestion": "execute_development_workflow를 사용하여 새 워크플로우를 시작하세요."
        }


class PromptTemplates:
    """프롬프트 템플릿들을 관리하는 클래스"""

    @staticmethod
    def get_development_prompt(
        language: str,
        user_requirements: str,
        standards_applied: List[str],
        include_figma: bool = False
    ) -> str:
        """개발 프롬프트 템플릿"""
        base_prompt = f"""
다음 요구사항에 따라 {language} 개발을 진행해주세요:

## 사용자 요구사항
{user_requirements}

## 적용할 개발 표준
{', '.join(standards_applied)}
"""

        if include_figma:
            figma_section = """
## Figma 디자인 요구사항
- UI/UX 디자인 시안 준수
- 컴포넌트 기반 개발
- 반응형 디자인 적용
- 접근성 가이드라인 준수
"""
            base_prompt += figma_section

        guidelines = f"""
## 개발 지침
1. {language} 베스트 프랙티스 적용
2. 코드 가독성 및 유지보수성 고려
3. 성능 최적화 적용
4. 테스트 가능한 코드 구조
"""
        
        if not include_figma:
            guidelines += "5. 에러 처리 및 로깅 적용\n"

        return base_prompt + guidelines

    @staticmethod
    def get_test_prompt(language: str, framework_info: Dict) -> str:
        """테스트 프롬프트 템플릿"""
        return f"""
## {language} 테스트 코드 작성 및 검증

### 테스트 프레임워크
- 권장: {', '.join(framework_info.get('frameworks', []))}

### 작성할 테스트 유형
{chr(10).join(f"- {test_type}" for test_type in framework_info.get('test_types', []))}

### 테스트 커버리지 목표
- 최소 {framework_info.get('coverage_target', '80%')} 이상

### 실행 명령어
{chr(10).join(f"- {cmd}" for cmd in framework_info.get('commands', []))}

### 테스트 작성 가이드라인
1. 각 함수/메서드에 대한 단위 테스트 작성
2. 경계값 및 예외 상황 테스트
3. 통합 테스트로 전체 플로우 검증
4. Mock을 활용한 외부 의존성 격리
5. 테스트 데이터 정리 (cleanup)

개발된 코드에 대해 위 가이드라인에 따라 테스트 코드를 작성하고 실행해주세요.
"""

    @staticmethod
    def get_pr_template(
        language: str,
        development_summary: str = "",
        test_results: str = ""
    ) -> str:
        """PR 템플릿"""
        return f"""# Pull Request Template - {language}

## 📋 변경 사항 요약
{development_summary if development_summary else "개발 내용을 요약해주세요."}

## 🛠 기술 스택
- **언어**: {language}
- **프레임워크**: [사용된 프레임워크를 명시]
- **라이브러리**: [주요 라이브러리를 명시]

## ✅ 체크리스트

### 개발 표준 준수
- [ ] {language} 코딩 컨벤션 준수
- [ ] 네이밍 규칙 적용
- [ ] 코드 가독성 및 주석 작성
- [ ] 성능 최적화 고려

### 테스트
- [ ] 단위 테스트 작성
- [ ] 통합 테스트 작성
- [ ] 테스트 커버리지 80% 이상
- [ ] 모든 테스트 통과

### 코드 품질
- [ ] 정적 분석 도구 통과 (ESLint/SonarQube/golangci-lint)
- [ ] 보안 취약점 검사 완료
- [ ] 코드 리뷰 요청사항 반영

### 문서화
- [ ] README 업데이트 (필요시)
- [ ] API 문서 업데이트 (필요시)
- [ ] 변경 로그 작성

## 🧪 테스트 결과
{test_results if test_results else "테스트 실행 결과를 첨부해주세요."}

## 📸 스크린샷 (UI 변경 시)
[UI 변경이 있는 경우 스크린샷을 첨부해주세요]

## 🔗 관련 이슈/문서
- Issue: #
- 기능 명세서: 
- 디자인 시안: {"[Figma 링크]" if language == "TypeScript" else "[관련 문서 링크]"}

## 📝 추가 노트
[리뷰어가 알아야 할 특별한 사항이나 주의점을 작성해주세요]

## 🔍 리뷰 포인트
다음 사항을 중점적으로 리뷰해주세요:
1. 비즈니스 로직의 정확성
2. 에러 핸들링 적절성
3. 성능 영향도
4. 보안 취약점 여부
"""


class TestFrameworks:
    """테스트 프레임워크 정보를 관리하는 클래스"""

    @staticmethod
    def get_frameworks() -> Dict[str, Dict]:
        """언어별 테스트 프레임워크 정보"""
        return {
            "TypeScript": {
                "frameworks": ["Jest", "Vitest", "Cypress", "Testing Library"],
                "test_types": ["Unit Tests", "Integration Tests", "E2E Tests"],
                "coverage_target": "80%",
                "commands": ["npm test", "npm run test:coverage", "npm run test:e2e"]
            },
            "Java": {
                "frameworks": ["JUnit 5", "Mockito", "TestContainers", "Spring Boot Test"],
                "test_types": ["Unit Tests", "Integration Tests", "Contract Tests"],
                "coverage_target": "80%",
                "commands": ["mvn test", "./gradlew test", "mvn verify"]
            },
            "Go": {
                "frameworks": ["go test", "testify", "gomock", "httptest"],
                "test_types": ["Unit Tests", "Integration Tests", "Benchmark Tests"],
                "coverage_target": "80%",
                "commands": ["go test", "go test -cover", "go test -bench=."]
            }
        }

# SATC MCP Server

**Standard for AI Tools Commando (SATC) MCP Server**  
TypeScript, Java, Go 개발을 위한 통합 자동화 플랫폼

## 📋 개요

SATC MCP Server는 Model Context Protocol(MCP)을 기반으로 한 포괄적인 개발 자동화 도구입니다. 
6단계 워크플로우를 통해 프로젝트 분석부터 PR 생성까지 전체 개발 프로세스를 자동화하며, 
AI 기반 문서 검색과 클러스터 관리 기능까지 제공합니다.

## ⭐ 핵심 기능

### 🔄 6단계 자동화 워크플로우

1. **프로젝트 분석** (`get_project_language`) - 프로젝트 메타데이터 수집
2. **기능 명세 검색** (`query_functional_specification`) - AI 기반 요구사항 분석  
3. **디자인 연동** (`query_figma_design`) - Figma API 연동 (TypeScript 전용)
4. **개발 가이드 생성** (`request_cursor_development`) - 표준 기반 개발 요청서 생성
5. **테스트 검증** (`execute_test_verification`) - 언어별 테스트 프레임워크 가이드
6. **PR 자동화** (`create_pull_request`) - Bitbucket 연동 자동 PR 생성

### 🤖 AI 기반 문서 검색

- **임베딩 검색**: Sentence Transformers 기반 의미적 문서 검색
- **다중 가중치**: 제목, 본문, 파일명에 대한 개별 가중치 적용
- **스마트 스니펫**: 가장 관련성 높은 문장 추출 및 하이라이팅

### 🎨 Figma 디자인 연동 (TypeScript)

- **자동 디자인 분석**: Figma API를 통한 컴포넌트/색상/타이포그래피 추출
- **디자인 토큰**: CSS 변수 및 TypeScript 상수 생성 가이드
- **React 컴포넌트**: styled-components 기반 구현 권장사항

### 📚 OpenAPI 문서 자동 생성

- **Go**: Gin, Echo, Fiber, Chi, Mux 프레임워크 지원
- **Java**: Spring Boot, Spring MVC 지원  
- **자동 분석**: 구조체/Entity, 핸들러/컨트롤러 자동 탐지
- **Swagger UI**: 즉시 사용 가능한 API 문서 생성

### ⚡ Go 성능 프로파일링

- **프로파일 타입**: CPU, 메모리, 고루틴, 블록, 뮤텍스
- **자동 빌드**: 소스코드에서 실행 파일 자동 생성
- **부하 테스트**: HTTP 엔드포인트 동시 부하 테스트
- **최적화 가이드**: pprof 기반 성능 개선 권장사항

### ☸️ Kubernetes 클러스터 관리

- **클러스터 연결**: SSH 기반 다중 클러스터 관리
- **Pod 모니터링**: 실시간 Pod 상태 조회 및 구조화
- **로그 분석**: AI 기반 에러/성능/보안 로그 자동 분석
- **인사이트 제공**: 우선순위 기반 문제 해결 가이드

### 🔗 Git 연동 및 자동화

- **Bitbucket API**: 자동 브랜치 생성 및 PR 작성
- **언어별 Repository**: Java, Go, TypeScript 별도 저장소 관리
- **커밋 자동화**: 변경사항 자동 커밋 및 푸시

## 🛠️ 기술 스택

### 백엔드 프레임워크
- **FastMCP**: Model Context Protocol 서버 구현
- **FastAPI**: REST API 및 HTTP 인터페이스

### AI/ML 라이브러리
- **Sentence Transformers**: 문서 임베딩 및 의미 검색
- **scikit-learn**: 머신러닝 유틸리티
- **numpy**: 수치 연산

### 외부 API 연동
- **Figma API**: 디자인 정보 추출
- **Bitbucket API**: Git 연동 및 PR 자동화
- **Kubernetes API**: 클러스터 및 Pod 관리

### 지원 언어 및 프레임워크

#### TypeScript
- **프레임워크**: React, Next.js, Vue.js
- **스타일링**: styled-components, CSS-in-JS
- **테스트**: Jest, React Testing Library
- **패키지 관리**: npm, yarn, pnpm

#### Java  
- **프레임워크**: Spring Boot, Spring MVC
- **ORM**: JPA, Hibernate, MyBatis
- **빌드 도구**: Maven, Gradle
- **테스트**: JUnit 5, TestContainers

#### Go
- **웹 프레임워크**: Gin, Echo, Fiber, Chi, Mux
- **ORM**: GORM
- **테스트**: Go standard testing, Testify
- **프로파일링**: pprof 통합

## 📦 실행 방법

### 직접 실행

Python 3.11 이상

```bash
# 저장소 클론
git clone <repository-url>
cd satc-mcp-server

# 환경변수 설정
cp .env.example .env

# .env 파일에서 Figma API 토큰 등 필요한 값 수정


# 가상환경 생성 (이미 있다면 생략)
python -m venv env

# 가상환경 활성화
source ./env/bin/activate   # Linux / macOS

pip install --upgrade pip
pip install -r requirements.txt
# 서버 실행
python main.py

```

### Docker로 실행

#### 1. Docker Compose 사용 (권장)

```bash
# 프로젝트 디렉토리에서
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 서버 중지
docker-compose down
```

#### 2. Docker 직접 사용

```bash
# 이미지 빌드
docker build -t satc-mcp-server .

# 컨테이너 실행
docker run -d \
  --name satc-mcp-server \
  -p 5555:5555 \
  -e FIGMA_API_TOKEN="your_token_here" \
  -e FIGMA_FILE_URL="your_figma_url" \
  satc-mcp-server

# 로그 확인
docker logs -f satc-mcp-server

# 컨테이너 중지
docker stop satc-mcp-server
docker rm satc-mcp-server
```

## ⚙️ 환경 설정

### 필수 환경변수

`.env` 파일을 생성하고 다음 변수들을 설정하세요:

```env
# MCP 서버 설정
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=5555

# Figma API 연동 (TypeScript 프로젝트용)
FIGMA_API_TOKEN=your_figma_token_here
FIGMA_FILE_KEY=your_file_key
FIGMA_FILE_URL=https://www.figma.com/file/your_file_key/your_file_name

# Bitbucket API 연동 (PR 자동화용)
BITBUCKET_USERNAME=your_username
BITBUCKET_APP_PASSWORD=your_app_password
BITBUCKET_WORKSPACE=your_workspace_name
```

### API 토큰 설정 가이드

#### 1. Figma API Token (TypeScript 프로젝트용)

1. Figma 계정에 로그인
2. **Settings** → **Account** → **Personal access tokens**
3. **"Generate new token"** 클릭하여 토큰 생성
4. 생성된 토큰을 `FIGMA_API_TOKEN`에 설정

#### 2. Bitbucket App Password (PR 자동화용)

1. Bitbucket 계정에 로그인  
2. **Personal settings** → **App passwords**
3. **"Create app password"** 클릭
4. 권한 선택:
   - **Repositories**: Read, Write
   - **Pull requests**: Write
   - **Issues**: Write
5. 생성된 패스워드를 `BITBUCKET_APP_PASSWORD`에 설정

#### 3. SSH 키 설정 (Kubernetes 도구용)

Kubernetes 클러스터 관리 기능을 사용하려면 SSH 키가 설정되어 있어야 합니다:

```bash
# SSH 키 생성 (없는 경우)
ssh-keygen -t ed25519 -C "your_email@example.com"

# SSH Agent에 키 추가
ssh-add ~/.ssh/id_ed25519

# 공개 키를 서버에 등록
ssh-copy-id user@your-kubernetes-server
```   

## 🖥️ 서버 실행

```bash
python main.py
```

서버가 `http://0.0.0.0:5555`에서 실행됩니다.

## 📚 사용법

### 1. Cursor에서 MCP 서버 연결

Cursor 설정 파일에 MCP 서버를 추가:

```json
{
    "mcpServers": {
        "satc-mcp-server": {
            "url": "http://127.0.0.1:5555/mcp"
        }
    }
}
```

### 2. 통합 워크플로우 실행

#### 전체 자동화 워크플로우 (권장)

```
@satc-mcp-server
user_login_component 구현해줘
```

자동으로 6단계가 순차 실행됩니다:
1. 프로젝트 언어 확인 → 2. 명세서 검색 → 3. Figma 분석 (TS) → 4. 개발 가이드 → 5. 테스트 → 6. PR 생성

### 3. 개별 기능 실행

#### 🔄 개발 워크플로우 도구들

```python
# 1단계: 프로젝트 분석
get_project_language(
    project_root="/path/to/project",
    language="TypeScript"
)

# 2단계: AI 기반 명세서 검색
query_functional_specification(
    user_input="사용자 인증 및 로그인 시스템",
    language="TypeScript"
)

# 3단계: 개발 가이드 생성
request_cursor_development(
    standards_docs={"documents": [...]},
    user_requirements="로그인 기능 구현",
    language="TypeScript"
)

# 4단계: 테스트 프레임워크 가이드
execute_test_verification(
    language="TypeScript",
    developed_code_info="로그인 컴포넌트 구현 완료"
)

# 5단계: PR 템플릿 생성
generate_pr_template(
    language="TypeScript",
    development_summary="로그인 기능 구현",
    test_results="Jest 테스트 모두 통과"
)

# 6단계: 자동 PR 생성
create_pull_request(
    language="TypeScript",
    pr_template="생성된 PR 템플릿",
    development_summary="로그인 기능 구현",
    target_branch="dev"
)
```

#### ☸️ Kubernetes 클러스터 관리 도구들

```python
# 클러스터 연결 및 Pod 조회
run_sc_and_get_pods(
    cluster_name="oke-dev-cluster",
    namespace="argo"
)

# Pod 로그 조회
get_pod_logs(
    cluster_name="oke-dev-cluster", 
    namespace="argo",
    pod_name="workflow-controller-xxx",
    tail_lines=100
)

# AI 기반 로그 분석
analyze_pod_logs(
    cluster_name="oke-dev-cluster",
    namespace="argo", 
    pod_name="workflow-controller-xxx",
    analysis_type="all"  # error, performance, security, all
)
```

#### 📚 OpenAPI 문서 생성 도구들

```python
# Go 프로젝트 OpenAPI 문서 생성
generate_go_openapi_docs(
    project_path="/path/to/go/project",
    output_format="yaml",
    framework="gin",
    include_examples=True
)

# Java 프로젝트 OpenAPI 문서 생성
generate_java_openapi_docs(
    project_path="/path/to/java/project",
    output_format="yaml", 
    framework="spring",
    include_examples=True
)
```

#### ⚡ Go 성능 분석 도구들

```python
# CPU 프로파일링
analyze_go_performance(
    project_path="/path/to/go/project",
    profile_type="cpu",
    duration=30
)

# 메모리 프로파일링 with 부하 테스트
analyze_go_performance(
    project_path="/path/to/web/project",
    profile_type="mem",
    endpoint="http://localhost:8080/api/users",
    load_test=True,
    duration=60
)
```

## 🏗️ 프로젝트 구조

```
satc-mcp-server/
├── main.py                        # MCP 서버 메인 엔트리포인트
├── config.py                      # 서버 설정 및 환경변수 관리
├── utils.py                       # 유틸리티 함수들
├── EmbeddingDocumentSearcher.py   # AI 기반 문서 검색 엔진
├── requirements.txt               # Python 의존성 목록
├── docker-compose.yml             # Docker Compose 설정
├── Dockerfile                     # Docker 이미지 빌드 설정
├── clients/                       # 외부 API 클라이언트들
│   ├── figma_client.py           # Figma API 클라이언트
│   └── bitbucket_client.py       # Bitbucket API 클라이언트
├── primitives/                    # 핵심 기능 모듈들
│   ├── tools.py                  # MCP Tool 핸들러 (워크플로우 단계들)
│   ├── resources.py              # MCP Resource 핸들러
│   ├── prompts.py                # MCP 프롬프트 및 K8s 관리자
│   ├── responses.py              # 응답 템플릿 및 테스트 프레임워크
│   ├── models.py                 # 데이터 모델 (Pod, 로그 분석 등)
│   ├── analysis_utils.py         # 분석 유틸리티 함수들
│   ├── openapi_generators.py     # OpenAPI 문서 자동 생성
│   └── profiler.py               # Go 성능 프로파일링 도구
├── docs/                          # 문서 저장소
│   ├── DevelopmentStandardsDefinition/  # 개발 표준 문서
│   │   ├── typescript/           # TypeScript 개발 표준 (10개 파일)
│   │   ├── java/                 # Java 개발 표준 (35개 파일)
│   │   └── go/                   # Go 개발 표준 (21개 파일)
│   ├── FunctionalSpecification/  # 기능 명세서 모음
│   └── SshTool/                  # SSH 도구 가이드 문서
├── tests/                         # 테스트 파일들
│   ├── test_bitbucket_client.py  # Bitbucket 클라이언트 테스트
│   ├── test_workflow.py          # 워크플로우 테스트
│   └── simple_bitbucket_test.py  # 간단한 Bitbucket 테스트
└── env/                           # Python 가상환경 (gitignore됨)
```

## 📋 개발 표준 문서

각 언어별로 상세한 개발 표준 문서가 준비되어 있습니다:

### TypeScript (10개 문서)
- **프론트엔드 아키텍처**: 모노레포, 디자인 시스템, 브랜치 전략
- **코드 품질**: ESLint, Prettier, 코드 컨벤션 
- **테스트**: Jest, MSW, 테스트 정책
- **국제화**: 다국어 처리 정책
- **패키지 관리**: npm/yarn 정책

### Java (35개 문서)  
- **Spring 아키텍처**: Spring Boot, MVC, Security
- **데이터 접근**: JPA, Hibernate, 트랜잭션 관리
- **API 설계**: REST API, OpenAPI, 예외처리
- **테스트**: JUnit, TestContainers, 통합 테스트
- **빌드 및 배포**: Maven, Gradle, CI/CD

### Go (21개 문서)
- **웹 프레임워크**: Gin, Echo, 라우팅 설계  
- **동시성**: 고루틴, 채널, 컨텍스트 관리
- **데이터베이스**: GORM, 마이그레이션, 커넥션 풀
- **성능**: 프로파일링, 메모리 관리, 최적화
- **보안**: 암호화, 인증, 권한 관리




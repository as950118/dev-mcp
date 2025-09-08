# MCP 개발 자동화 서버

TypeScript, Java, Go 개발을 위한 6단계 자동화 워크플로우를 제공하는 MCP (Model Context Protocol) 서버입니다.
특히 TypeScript 개발 시 Figma 디자인을 자동으로 분석하여 개발에 활용합니다.

## 🚀 주요 기능

### 6단계 자동화 워크플로우

1. **프로젝트 확인** (`get_project_language`)
2. **기능 요구사항 확인** (`query_functional_specification`)
3. **피그마 확인** (`query_figma_design`) - TypeScript 전용
4. **개발 요청** (`request_cursor_development`)
5. **테스트** (`execute_test_verification`)
6. **PR 작성** (`generate_pr_template`)

### Figma 연동 (TypeScript)

- Figma API를 통한 디자인 정보 자동 조회
- 디자인 토큰 추출 (색상, 타이포그래피, 컴포넌트)
- TypeScript/React 개발 가이드라인 자동 생성

### OpenAPI 문서 자동 생성

- **Go 프로젝트**: 구조체와 HTTP 핸들러 자동 분석
- **Java 프로젝트**: Entity/DTO와 REST 컨트롤러 자동 분석
- **다중 프레임워크 지원**: Gin, Echo, Fiber, Chi, Spring Boot
- **YAML/JSON 출력**: 선택 가능한 문서 형식
- **Swagger UI 통합**: 바로 사용 가능한 API 문서

### Go 성능 프로파일링
- **다중 프로파일 타입**: CPU, 메모리, 고루틴, 블록, 뮤텍스 분석
- **자동 빌드**: 소스코드에서 바이너리 자동 생성
- **실시간 분석**: pprof 기반 성능 병목 지점 식별
- **부하 테스트 연동**: 실제 트래픽 환경에서 프로파일링
- **최적화 권장사항**: 성능 개선을 위한 구체적 가이드 제공

#### Go 성능 프로파일링

```python
# CPU 프로파일링 (30초간)
analyze_go_performance(
    project_path="/path/to/go/project",
    profile_type="cpu",
    duration=30
)

# 메모리 프로파일링
analyze_go_performance(
    project_path="/path/to/go/project",
    profile_type="mem",
    duration=60
)

# 웹 서버 부하 테스트와 함께 고루틴 분석
analyze_go_performance(
    project_path="/path/to/web/project",
    profile_type="goroutine",
    endpoint="http://localhost:8080/api/users",
    load_test=True,
    duration=45
)

# 기존 바이너리로 블록 프로파일링
analyze_go_performance(
    project_path="/path/to/go/project",
    profile_type="block",
    binary_path="/path/to/existing/binary"
)

### 지원 언어

- **TypeScript**
- **Java**
- **Go**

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

### Figma API 연동 (TypeScript 프로젝트용)

1. Figma에서 Personal Access Token 생성:
    - Figma → Settings → Account → Personal access tokens
    - "Generate new token" 클릭하여 토큰 생성

2. 환경변수 설정:

```bash
export FIGMA_API_TOKEN="your_figma_token_here"
export FIGMA_FILE_URL="https://www.figma.com/file/your_file_key/your_file_name"
```

또는 `.env` 파일에 설정:

```env
FIGMA_API_TOKEN=your_figma_token_here
FIGMA_FILE_URL=https://www.figma.com/file/your_file_key/your_file_name
```   

## 🖥️ 서버 실행

```bash
python main.py
```

서버가 `http://0.0.0.0:5555`에서 실행됩니다.

## 📚 사용법

### 1. 통합 워크플로우 실행 (권장)

모든 6단계를 자동으로 실행:

```python
# Cursor MCP Tools 추가
{
    "mcpServers": {
        "satc-mcp-server": {
            "url": "http://127.0.0.1:5555/mcp"
        }
    }
}


```

### 2. 개별 단계 실행

#### Cursor 에서 개발명세서 개발 지시

```python

@stac - mcp - server


golang_openstack_collector
구현해줘


```

#### 1단계: 프로젝트 설정

```python
get_project_language(
    project_root="/path/to/project",
    language="TypeScript"
)
```

#### 2단계: 기능 명세서 조회

```python
query_functional_specification(
    user_input="로그인 기능 구현",
    language="TypeScript"
)
```

#### 3단계: Figma 디자인 조회 (TypeScript만)

```python
query_figma_design(
    project_info="로그인 페이지 프로젝트",
    language="TypeScript",
    figma_url="https://www.figma.com/file/abc123/login-page"
)
```

#### 4단계: 개발 요청 생성

```python
request_cursor_development(
    standards_docs={"documents": [...]},
    user_requirements="로그인 기능 구현",
    figma_info={...},  # Figma 조회 결과
    language="TypeScript"
)
```

#### 5단계: 테스트 가이드라인

```python
execute_test_verification(
    language="TypeScript",
    developed_code_info="로그인 컴포넌트 구현 완료"
)
```

#### 6단계: PR 템플릿 생성

```python
generate_pr_template(
    language="TypeScript",
    development_summary="로그인 기능 구현",
    test_results="Jest 테스트 통과"
)
```

## 🏗️ 프로젝트 구조

```
sample-mcp-server/
├── main.py                    # MCP 서버 엔트리포인트
├── config.py                  # 서버 설정 및 상수
├── figma_client.py           # Figma API 클라이언트
├── utils.py                  # 유틸리티 함수
├── requirements.txt          # Python 의존성
├── primitives/
│   ├── tools.py             # MCP Tool 핸들러들
│   ├── openapi_generators.py # OpenAPI 문서 생성을 위한 함수들 
│   ├── profiler.py          # 성능 프로파일링 도구 
│   ├── resources.py         # MCP Resource 핸들러들
│   └── prompts.py          # MCP 프롬프트 설정
└── docs/
    ├── DevelopmentStandardsDefinition/  # 개발 명세서 문서
    │   ├── typescript/       # TypeScript 표준
    │   ├── java/            # Java 표준  
    │   └── go/              # Go 표준
    └── FunctionalSpecification/         # 기능 명세서
```

## 🔧 개발 표준 문서

각 언어별로 개발 표준 문서가 준비되어 있습니다:

- **TypeScript**: React/Next.js, ESLint, Jest 등
- **Java**: Spring Boot, JPA, Maven/Gradle 등
- **Go**: Gin, GORM, 동시성 처리 등

표준 문서는 `docs/DevelopmentStandardsDefinition/` 디렉토리에 위치합니다.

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
- **이미지 파일 지원**: 피그마 디자인을 작업공간에 이미지로 다운로드하여 AI 에이전트가 직접 분석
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

### 🗄️ MariaDB 데이터베이스 조회

- **스키마 조회**: 모든 데이터베이스(스키마) 목록 조회
- **테이블 정보**: 테이블 구조, 엔진, 행 수 등 메타데이터 조회
- **컬럼 분석**: 컬럼 타입, 제약조건, 인덱스 정보 상세 조회
- **관계 분석**: 외래키 관계 및 테이블 간 연결 정보 조회
- **종합 정보**: 테이블의 모든 정보를 한 번에 조회하는 통합 도구

### 🔍 OpenSearch 인덱스 및 쿼리 관리

- **인덱스 조회**: 모든 OpenSearch 인덱스 목록 및 상태 조회
- **인덱스 정보**: 특정 인덱스의 상세 정보 및 설정 조회
- **컬럼 분석**: 인덱스의 필드(컬럼) 정보 및 매핑 조회
- **쿼리 생성**: 다양한 OpenSearch 쿼리 타입 자동 생성
- **쿼리 실행**: 생성된 쿼리를 OpenSearch에서 실행 및 결과 조회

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
- **MariaDB**: 데이터베이스 스키마 및 테이블 정보 조회
- **OpenSearch**: 인덱스 및 쿼리 관리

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

### 🚀 자동 설치 및 실행 (가장 쉬운 방법)

**원클릭 설치 스크립트**를 사용하면 Python 버전 확인부터 uv 설치, 패키지 빌드, 서버 실행까지 모든 과정이 자동화됩니다.

#### Linux/macOS:
```bash
# 저장소 클론
git clone https://bitbucket.org/okestrolab/satc-mcp-server
cd satc-mcp-server

# 자동 설치 및 실행
./install_and_run.sh
```

#### Windows:
```cmd
:: 저장소 클론
git clone https://bitbucket.org/okestrolab/satc-mcp-server
cd satc-mcp-server

:: 자동 설치 및 실행
install_and_run.bat
```

**자동 설치 스크립트가 수행하는 작업:**
- ✅ Python 3.11+ 버전 확인
- ✅ uv 자동 설치 (없는 경우)
- ✅ .env 템플릿 파일 생성
- ✅ 패키지 빌드 (uv build)
- ✅ 서버 실행 옵션 제공

### 🔧 환경변수 설정 (중요!)

#### 프로젝트 경로 설정
다른 사용자들이 사용할 때는 **반드시** 각자의 로컬 프로젝트 경로를 설정해야 합니다:

```bash
# 환경변수 예시 파일을 복사
cp env.example .env

# .env 파일을 편집하여 실제 값으로 수정
nano .env  # 또는 원하는 에디터 사용
```

**필수 설정 항목:**
```bash
# 각자 환경에 맞게 프로젝트 경로 설정
TYPESCRIPT_PROJECT_PATH=/Users/your_username/workspace/your_project_name
JAVA_PROJECT_PATH=/Users/your_username/workspace/your_java_project  
GO_PROJECT_PATH=/Users/your_username/workspace/your_go_project

# 기본 컴포넌트 생성 경로 (프로젝트 루트 기준 상대경로)
DEFAULT_COMPONENT_PATH=libs/shared/ui/src/form-elements/input-components

# 피그마 API 설정
FIGMA_API_TOKEN=your_figma_api_token
FIGMA_FILE_KEY=your_figma_file_key
FIGMA_FILE_URL=https://www.figma.com/design/your_file_key/your_file_name

# Bitbucket 설정
BITBUCKET_USERNAME=your_username
BITBUCKET_APP_PASSWORD=your_app_password
BITBUCKET_WORKSPACE=your_workspace
```

#### ⚠️ 중요: 하드코딩 제거
- 기존 하드코딩된 경로는 모두 제거되었습니다
- 모든 경로는 환경변수를 통해 동적으로 설정됩니다
- `env.example` 파일을 참고하여 각자 환경에 맞게 수정하세요

### uvx로 실행 (권장)

#### uv 설치 (사전 요구사항)

먼저 **uv**를 설치해야 합니다:

**macOS/Linux:**
```bash
# Homebrew 사용 (권장)
brew install uv

# 또는 curl을 사용한 설치
curl -LsSf https://astral.sh/uv/install.sh | sh

# 설치 확인
uv --version
```

**Windows:**
```powershell
# PowerShell에서 실행
irm https://astral.sh/uv/install.ps1 | iex

# 또는 Scoop 사용
scoop install uv

# 또는 pip 사용
pip install uv

# 설치 확인
uv --version
```

**Python pip로 설치 (모든 OS):**
```bash
pip install uv
```

#### uvx 실행

**uvx**를 사용하면 가상환경 설정 없이 바로 실행할 수 있습니다.

```bash
# 로컬 소스에서 실행
uvx --from . satc-mcp-server

# 빌드된 wheel 파일에서 실행  
uvx --from dist/satc_mcp_server-0.1.0-py3-none-any.whl satc-mcp-server

# PyPI 배포 후에는 (향후)
uvx satc-mcp-server
```

**패키지 빌드:**
```bash
# 배포용 패키지 빌드
uv build

# 빌드 결과 확인
ls -la dist/
# ├── satc_mcp_server-0.1.0-py3-none-any.whl (바이너리 배포판)
# └── satc_mcp_server-0.1.0.tar.gz (소스 배포판)
```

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

`.env.example` 파일을 복사하여 `.env` 파일을 생성하고 필요한 변수들을 설정하세요:

```bash
# 템플릿 파일 복사
cp .env.example .env

# 설정 파일 편집
nano .env  # 또는 code .env
```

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

# MariaDB 설정 (데이터베이스 조회 도구용)
MARIADB_HOST=localhost
MARIADB_PORT=3306
MARIADB_USER=root
MARIADB_PASSWORD=your_password
MARIADB_DATABASE=information_schema

# OpenSearch 설정 (인덱스 및 쿼리 관리 도구용)
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200
```

### 문서 검색 백엔드 (`SEARCH_BACKEND`)

`query_functional_specification` 이 문서를 찾는 저장소를 고른다.

| 환경변수 | 값 | 기본값 | 설명 |
|----------|----|--------|------|
| `SEARCH_BACKEND` | `es`, `postgres` | `es` | `es` 는 Elasticsearch(`ES_HOST`, `ES_PORT`)를 직접 조회한다. `postgres` 는 포털 indexing 서비스의 `GET /api/v1/search-documents`와 `GET /api/v1/documents/{document_id}`를 호출한다. 이 값이 아니면 시작이 거부된다. 앞뒤 공백과 대소문자는 무시하고, 빈 값은 기본값으로 본다. |
| `INDEXING_API_URL` | indexing 서비스 주소 | `http://localhost:8000` | `postgres` 일 때만 쓴다. 이 경로에서는 Elasticsearch 클라이언트를 만들지 않는다. |

두 백엔드의 응답 필드(`filename`, `title`, `document_id`, `score`, `metadata`)는 같다. `score` 의 척도는 저장소마다 다르다. `postgres` 는 indexing 서비스의 `SEARCH_BACKEND` 도 `postgres` 여야 PostgreSQL 결과가 나온다. indexing 이 `es` 이면 이 서버가 `postgres` 여도 결과는 ES 에서 온다. 호출 실패는 `status: error` 로 알린다.

`scripts/seed_elasticsearch.py` 는 ES 에 직접 쓰므로 이 설정과 무관하게 항상 ES 에만 적재한다.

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

Cursor에서 SATC MCP 서버를 연결하는 방법은 **2가지**가 있습니다:

#### 🚀 Quick Start (테스트 완료된 설정)

**가장 빠르고 확실한 연동 방법:**

1. **Cursor 설정 파일 열기**: `~/.cursor/mcp.json`
2. **다음 설정 복사/붙여넣기**:

```json
{
  "mcpServers": {
    "satc-mcp-server": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://YOUR_USERNAME:YOUR_APP_PASSWORD@bitbucket.org/okestrolab/satc-mcp-server.git@main",
        "satc-mcp-server"
      ],
      "env": {
        "PATH": "/Users/YOUR_USER/.local/bin:/usr/local/bin:/usr/bin:/bin",
        "MCP_TRANSPORT": "stdio",
        "BITBUCKET_USERNAME": "YOUR_USERNAME",
        "BITBUCKET_APP_PASSWORD": "YOUR_APP_PASSWORD",
        "BITBUCKET_WORKSPACE": "okestrolab"
      },
      "name": "SATC MCP Server"
    }
  }
}
```

3. **YOUR_USERNAME과 YOUR_APP_PASSWORD 교체**
4. **YOUR_USER를 실제 사용자명으로 교체**
5. **Cursor 재시작**

✅ **연결 확인**: `@satc-mcp-server 안녕하세요!`

#### 🌐 방법 1: Bitbucket 저장소 직접 연동 (가장 쉬운 방법)

**🔒 현재 Private 저장소인 경우 (인증 필요):**

**방법 A: 환경변수 사용 (가장 안전한 방법)**
```json
{
    "mcpServers": {
        "satc-mcp-server": {
            "command": "bash",
            "args": [
                "-c", 
                "uvx --from git+https://${BB_USER}:${BB_PASS}@bitbucket.org/okestrolab/satc-mcp-server.git satc-mcp-server"
            ],
            "env": {
                "BB_USER": "your_username",
                "BB_PASS": "your_app_password"
            },
            "name": "SATC MCP Server"
        }
    }
}
```

**방법 B: 직접 입력 (권장 설정)**
```json
{
    "mcpServers": {
        "satc-mcp-server": {
            "command": "uvx",
            "args": [
                "--from", 
                "git+https://YOUR_USERNAME:YOUR_APP_PASSWORD@bitbucket.org/okestrolab/satc-mcp-server.git", 
                "satc-mcp-server"
            ],
            "env": {
                "PATH": "/Users/YOUR_USER/.local/bin:/usr/local/bin:/usr/bin:/bin",
                "MCP_TRANSPORT": "stdio",
                "BITBUCKET_USERNAME": "YOUR_USERNAME",
                "BITBUCKET_APP_PASSWORD": "YOUR_APP_PASSWORD",
                "BITBUCKET_WORKSPACE": "okestrolab"
            },
            "name": "SATC MCP Server"
        }
    }
}
```

**방법 D: SSH 키 사용 (기본 설정)**
```json
{
    "mcpServers": {
        "satc-mcp-server": {
            "command": "uvx",
            "args": [
                "--from", 
                "git+ssh://git@bitbucket.org/okestrolab/satc-mcp-server.git", 
                "satc-mcp-server"
            ],
            "env": {
                "PATH": "/Users/YOUR_USER/.local/bin:/usr/local/bin:/usr/bin:/bin",
                "MCP_TRANSPORT": "stdio",
                "BITBUCKET_USERNAME": "your_username",
                "BITBUCKET_APP_PASSWORD": "your_password",
                "BITBUCKET_WORKSPACE": "okestrolab"
            },
            "name": "SATC MCP Server"
        }
    }
}
```

**선택적 환경변수 (추가 기능 사용 시):**
```json
{
    "mcpServers": {
        "satc-mcp-server": {
            "command": "uvx",
            "args": [
                "--from", 
                "git+https://YOUR_USERNAME:YOUR_APP_PASSWORD@bitbucket.org/okestrolab/satc-mcp-server.git@main", 
                "satc-mcp-server"
            ],
            "env": {
                "PATH": "/Users/YOUR_USER/.local/bin:/usr/local/bin:/usr/bin:/bin",
                "MCP_TRANSPORT": "stdio",
                "BITBUCKET_USERNAME": "your_username",
                "BITBUCKET_APP_PASSWORD": "your_password",
                "BITBUCKET_WORKSPACE": "okestrolab",
                "FIGMA_API_TOKEN": "your_figma_token",
                "FIGMA_FILE_KEY": "your_figma_file_key",
                "SSH_HOST": "your_ssh_host",
                "SSH_USER": "your_ssh_user"
            },
            "name": "SATC MCP Server"
        }
    }
}
```

#### 🔐 Bitbucket 인증 설정 방법

**Step 1: Bitbucket App Password 생성**

1. **Bitbucket 로그인** → **Personal settings** 클릭
2. **App passwords** 메뉴 선택
3. **"Create app password"** 클릭
4. **Label**: `SATC-MCP-Server` 입력
5. **권한 선택**:
   - ✅ **Repositories**: Read
   - ✅ **Source code**: Read (또는 repository:read)
6. **Create** 클릭하여 패스워드 생성
7. **생성된 패스워드 복사** (다시 볼 수 없으니 안전한 곳에 저장)

**Step 2: 환경변수 설정 (권장)**

터미널에서 환경변수를 안전하게 설정:

```bash
# 방법 1: 직접 설정
export BB_USER=your_username
export BB_PASS=your_app_password

# 방법 2: 안전한 입력 (비밀번호가 화면에 표시되지 않음)
export BB_USER=your_username
read -s BB_PASS
# 프롬프트에서 App Password 입력

# 방법 3: .env 파일 사용 (선택사항)
echo "BB_USER=your_username" >> ~/.env
echo "BB_PASS=your_app_password" >> ~/.env
source ~/.env
```

**Step 3: uvx 실행 테스트**

환경변수가 설정되었는지 확인:

```bash
# 직접 실행 테스트
uvx --from git+https://${BB_USER}:${BB_PASS}@bitbucket.org/okestrolab/satc-mcp-server.git satc-mcp-server

# 최신 안정 브랜치 사용 (권장)
uvx --from git+https://${BB_USER}:${BB_PASS}@bitbucket.org/okestrolab/satc-mcp-server.git@main satc-mcp-server
```

**🎉 장점:**
- ✅ 로컬 클론이나 빌드 불필요
- ✅ 항상 최신 버전 자동 사용
- ✅ uvx가 의존성 자동 관리
- ✅ 설정 후 바로 사용 가능
- ✅ CI/CD 파이프라인에서 활용 가능


**⚠️ 보안 주의사항:**
- **App Password는 절대 공유하지 마세요**
- **정기적으로 패스워드를 갱신하세요**
- **불필요한 권한은 부여하지 마세요**
- **`.bash_history`에 명령어가 남지 않도록 주의하세요**
- **프로덕션 환경에서는 환경변수나 SSH 키 사용 권장**

**💡 추가 보안 팁:**
```bash
# 히스토리에서 민감한 명령어 제외
export HISTIGNORE="*BB_PASS*:*APP_PASSWORD*"

# 세션 종료 시 환경변수 자동 삭제
trap 'unset BB_USER BB_PASS' EXIT

# 임시로만 사용하고 즉시 삭제
uvx --from git+https://${BB_USER}:${BB_PASS}@bitbucket.org/okestrolab/satc-mcp-server.git satc-mcp-server && unset BB_USER BB_PASS
```

#### 💾 방법 2: 로컬 서버 연동 (고급 사용자/개발자용)

**Step 1: MCP 서버 실행**
먼저 SATC MCP 서버를 로컬에서 실행합니다:

```bash
# 🌐 Bitbucket에서 직접 실행
uvx --from git+https://bitbucket.org/okestrolab/satc-mcp-server.git satc-mcp-server

# 💾 또는 로컬 클론 후 실행
uvx --from . satc-mcp-server

# 🐍 또는 직접 실행
python main.py
```

서버가 정상 실행되면 다음과 같은 메시지가 표시됩니다:
```
🖥️  Server name:     Standard for AI Tools Commando(SATC) MCP SERVER
📦 Transport:       Streamable-HTTP
🔗 Server URL:      http://0.0.0.0:5555/mcp
```

**Step 2: Cursor 설정 파일 수정**

**macOS/Linux:**
```bash
# Cursor 설정 디렉토리로 이동
cd ~/.cursor

# settings.json 파일 편집
code settings.json
```

**Windows:**
```bash
# Cursor 설정 디렉토리로 이동  
cd %APPDATA%\Cursor

# settings.json 편집
notepad settings.json
```

**Step 3: MCP 서버 설정 추가**

`settings.json` 파일에 다음 설정을 추가합니다:

```json
{
    "mcpServers": {
        "satc-mcp-server": {
            "url": "http://127.0.0.1:5555/mcp",
            "name": "SATC MCP Server",
            "description": "Standard for AI Tools Commando - TypeScript/Java/Go 개발 자동화"
        }
    }
}
```

## 📝 스펙 워크플로우 (PRD → 기술문서 → SPEC_APPROVED → 구현 → IMPLEMENTED)

docs-portal의 스펙 API(ARCH-0004)를 MCP 도구와 CLI로 부른다. 둘 다 `clients/docs_portal_client.py`를 공유하고, 상태 전이 판단은 서버가 한다.

환경변수: `DOCS_PORTAL_URL`(기본 `http://localhost:8080`), `DOCS_PORTAL_USER`, `DOCS_PORTAL_PASSWORD`.
AI는 **로그인한 사용자의 권한**으로 동작한다. 기획자 계정(`planner`)은 PRD 작성·승인과 영역 선언, 영역 계정(`backend`=BE, `frontend`=FE, `data`=DATA)은 해당 영역 기술문서의 작성·제출·검토를 한다. 구현 승인은 검토자 계정(`reviewer`/`reviewer123`, REVIEWER 역할)만 한다. 역할이 없으면 403 메시지가 나온다. 공유 MCP 서버(HTTP)는 요청마다 사용자 토큰으로 포털을 부르고, CLI와 stdio MCP는 계정 환경변수로 로그인한다.

### 설계 이유: 문서를 정본으로, 추적할 것만 구조화

스펙(PRD, 기술문서)은 DB 테이블이 아니라 **마크다운 문서를 정본**으로 저장하고, 서버가 판정하거나 추적해야 하는 값만 별도 필드로 둔다.

문서를 정본으로 둔 이유:

- 작성자는 기획자와 대화하며 "챗봇 조회는 일반 조회와 다르다" 같은 맥락과 예외를 문장으로 합의한다. 처음부터 스키마에 넣으면 스키마에 맞지 않는 정보가 사라진다.
- AI는 문제 정의와 비목표처럼 "왜"를 담은 서술을 가장 잘 이해한다. 행과 열로 쪼개면 의미가 깎인다.
- 요구사항이 바뀔 때 스키마 마이그레이션 없이 문서만 고치면 된다.

구조화한 값은 서버가 판정해야 하거나 관계로 추적해야 하는 것들이다.

| 값 | 이유 |
| --- | --- |
| `status`, `events` | 상태 전이와 승인 이력은 서버가 판정한다 |
| `techAreas` | 선언하지 않은 영역의 기술문서 생성을 서버가 거부한다 |
| `prdId`, `supersedesId`, `revision` | PRD와 기술문서, 버전의 관계 |
| `prLinks` | 구현과 스펙의 연결 |

RAG와의 관계: 문서 검색(RAG)은 정본이 아니라 조회 계층이다. 청킹은 문서 구조(섹션, AC 단위)를 따를 때 조각이 자기완결적이라 검색 품질이 좋다. DB 행을 그대로 임베딩하면 맥락 없는 조각이 나오기 쉽다. 검색 결과에는 `spec_id`, `kind`, `status` 같은 메타데이터를 붙여 "승인된 PRD만", "BE 문서만" 같은 필터를 걸 수 있게 한다.

한계와 향후: AC(승인 기준)는 아직 본문 안의 텍스트라서 "이 AC를 어느 PR이 구현했나"를 질의하기 어렵다. 필요해지면 AC를 `AC-n` 같은 안정된 id로 파싱해 별도 테이블로 색인한다. 이때도 문서가 정본이고 테이블은 파생물이어야 하며, 반대 방향이면 두 곳이 어긋난다. 참고로 `export_prd_openspec`은 PRD 4절이 `### AC-n: 이름` 형식이 아니면 422를 돌려주므로, AC 형식은 템플릿과 이 도구 사이에 맞춰 두어야 한다.

### 브라우저 로그인 (OAuth, 권장)

`MCP_AUTH_ISSUER_URL`과 `MCP_PUBLIC_URL`을 설정하면 HTTP MCP 서버가 OAuth 보호 리소스(MCP authorization 2025-06-18, RFC 9728)로 동작한다. 토큰 없는 요청은 `401`과 `WWW-Authenticate: Bearer resource_metadata="<MCP_PUBLIC_URL>/.well-known/oauth-protected-resource"`를 받고, 클라이언트는 그 메타데이터에 적힌 포털에서 브라우저 로그인으로 토큰을 받아 온다. 헤더를 직접 넣을 필요가 없다.

```bash
claude mcp add --transport http satc http://localhost:5555/mcp
```

Claude Code에서 `/mcp` → `satc` → 인증을 고르면 브라우저가 열린다. 포털 계정으로 로그인하고 동의 화면에서 `허용`을 누르면 끝이다. 토큰은 포털 `DOCS_OAUTH_TOKEN_TTL`(기본 7일) 동안 유효하고, 만료되면 같은 과정을 다시 한다.

| 환경변수 | 예 | 설명 |
| --- | --- | --- |
| `MCP_AUTH_ISSUER_URL` | `http://localhost:8080` | 포털 백엔드의 공개 주소(포털 `DOCS_OAUTH_ISSUER`와 같은 값). 사용자 브라우저와 MCP 클라이언트가 접근하는 주소다 |
| `MCP_PUBLIC_URL` | `http://localhost:5555` | 이 MCP 서버의 공개 주소(경로 없이). 메타데이터의 `resource`가 되고, OAuth 토큰의 `aud`가 이 값과 다르면 거절한다 |
| `DOCS_PORTAL_URL` | `http://host.docker.internal:8080` | 서버가 토큰을 검증하고 도구를 호출할 때 쓰는 포털 주소. 컨테이너에서는 공개 주소와 다를 수 있다 |

둘 중 하나만 설정하면 기동하지 않는다. 둘 다 비어 있으면 지금처럼 인증 없이 동작한다(아래 헤더 방식, 환경변수 계정, stdio 그대로). 켜져 있으면 HTTP 요청은 포털이 인정한 토큰만 통과하고 환경변수 계정으로 대신 호출하지 않는다. stdio와 CLI는 영향이 없다.

서버는 포털 서명 키를 갖지 않는다. 요청마다 포털 `GET /api/v1/auth/me`로 토큰을 검증하므로, 포털에서 계정을 비활성화하면 그 토큰도 바로 막힌다. 도구는 검증을 통과한 같은 토큰으로 포털을 부른다.

### 사용자별 인증 (HTTP MCP, 헤더 방식)

HTTP(streamable-http)로 띄운 MCP 서버는 요청의 `Authorization: Bearer <포털 토큰>` 헤더를 그대로 포털에 넘긴다. 포털은 그 토큰의 사용자와 역할로 판단하므로, 서버 하나를 여러 사람이 써도 각자 자기 계정으로 동작하고 이력(`get_spec`의 `events.actor`)에도 본인이 남는다.

1. 포털 API로 로그인해 토큰을 받는다.

   ```bash
   curl -s -X POST http://localhost:8080/api/v1/auth/login \
     -H 'Content-Type: application/json' \
     -d '{"username":"planner","password":"planner123"}' | jq -r .data.token
   ```

2. MCP 클라이언트 설정에 헤더로 넣는다. Claude Code:

   ```bash
   claude mcp add --transport http satc http://localhost:5555/mcp --header "Authorization: Bearer <토큰>"
   ```

3. 토큰 유효기간은 12시간(포털 `DOCS_AUTH_TOKEN_TTL`)이다. 만료되면 401(`로그인에 실패했거나 세션이 만료되었습니다`)이 나오니 1~2를 다시 한다.

헤더 처리 규칙:

| 요청 | 동작 |
| --- | --- |
| `Authorization: Bearer <토큰>` 있음 | 그 토큰으로만 호출한다. 토큰이 만료·위조면 401이고, 환경변수 계정으로 대신 시도하지 않는다. |
| `Authorization` 헤더가 Bearer 형식이 아님 | 401 |
| 헤더 없음(stdio 포함) | `DOCS_PORTAL_USER`/`DOCS_PORTAL_PASSWORD`로 로그인한다. 둘 다 없으면 401 |

주의: 토큰은 MCP 클라이언트 설정 파일(예: `~/.claude.json`)에 평문으로 저장된다. 이 방식은 로컬·신뢰 네트워크 전용이며, MCP 엔드포인트(5555)를 신뢰할 수 없는 네트워크에 노출하지 않는다. 서버는 토큰과 `Authorization` 헤더를 로그에 남기지 않는다.

### MCP 도구 흐름

1. PRD: `get_prd_template` → (기획자와 대화로 전 섹션 채움) → `create_prd` → `update_prd` 반복 → 기획자가 명시 승인하면 `approve_prd`.
2. PRD 승인 후 기획자에게 필요한 영역(BE/FE/DATA)을 묻고 `set_tech_areas`로 선언한다.
3. 영역마다 `get_tech_template` → `get_spec`(PRD 본문) → PRD에서 도출해 작성 → `create_tech_doc` → `update_spec`(또는 `update_prd`) 반복 → 작성자 확인 후 `submit_tech_doc`.
4. 검토는 영역 담당자만 한다. 담당자가 명시적으로 결정한 뒤에만 `approve_tech_doc` 또는 `request_tech_doc_changes`(코멘트 필수). 변경 요청이면 `get_spec` 이력을 읽고 `update_spec`으로 고쳐 다시 제출한다.
   상태를 바꾸지 않고 문제·모호함·질문만 남기려면 `add_spec_comment`(PRD·기술문서 id, 코멘트 필수; 이력에 COMMENT, SUPERSEDED PRD는 409).
5. 선언된 영역이 모두 승인되면 PRD가 자동으로 SPEC_APPROVED가 된다. PRD id로 `get_spec`을 불러 확인한다.
6. 구현은 PRD가 SPEC_APPROVED가 된 뒤에만 시작한다. 영역 담당자가 `start_implementation`(기술문서 id) → 기술문서대로 구현하고 PR 생성 → `link_pr`로 PR URL 연결 → `submit_implementation`. PR이 없으면 409다. 잘못 붙인 링크는 IN_IMPLEMENTATION일 때만 `unlink_pr`로 뗀다(제출 뒤 링크는 검토 근거라 고정, 409).
7. 구현 검토와 승인은 REVIEWER가 명시적으로 결정한다. AI가 스스로 승인하지 않는다. `approve_implementation`(기술문서 IMPLEMENTED) 또는 `request_implementation_changes`(코멘트 필수, IN_IMPLEMENTATION으로 복귀). 변경 요청이면 `get_spec` 이력을 읽고 고쳐 다시 제출한다.
8. 선언된 영역이 모두 IMPLEMENTED가 되면 PRD가 자동으로 IMPLEMENTED가 된다. PRD id로 `get_spec`을 불러 확인한다.

9. 승인된 PRD를 바꿔야 하면 `create_prd_version`(PLANNER) → `update_prd` 반복 → 기획자가 명시 승인하면 `approve_prd`(새 버전 id). 직전 버전은 SUPERSEDED(읽기 전용)가 되고 기술문서는 새 버전으로 옮겨진다. APPROVED 기술문서는 IN_REVIEW로 돌아가 영역 담당자가 다시 승인하고, 구현 단계 기술문서는 상태 그대로 `prdChanged: true` 표시만 받는다. 담당자가 영향을 확인하면 `acknowledge_prd_change`. PRD 집계는 같은 규칙으로 다시 계산된다.

10. 승인된 PRD(PRD_APPROVED 이후)를 OpenSpec 저장소로 가져올 때는 `export_prd_openspec`(prd_id). 포털을 바꾸지 않는 읽기 전용 도구이며 `{changeName, files: [{path, content}], lint}`를 돌려준다. `files`는 `openspec/changes/<changeName>/` 아래에 그대로 쓴다(proposal.md, design.md, tasks.md, specs/<스펙 영역>/spec.md). PRD 4절이 `### AC-n: 이름` + `#### 시나리오:` 형식이 아니면 422이고 메시지에 고칠 항목이 나온다. DRAFT, SUPERSEDED PRD는 409다. revision 2 이상은 직전 revision과의 delta이므로 저장소에서 `openspec archive`를 아직 실행하지 않는다.

11. 구현 중 기술 설계 오류를 발견하고 사람이 다시 열기로 결정하면 `reopen_tech_doc`(기술문서 id, 코멘트 필수; IN_IMPLEMENTATION·IMPL_IN_REVIEW → DRAFT, 이력에 REOPEN, PR 링크 유지). 해당 영역 역할 또는 REVIEWER만 가능하고 다른 상태는 409다. 이후 `update_spec` → `submit_tech_doc` → `approve_tech_doc` → `start_implementation`을 다시 밟는다. 작은 문제·질문은 `add_spec_comment`, 기획 변경은 `create_prd_version`을 쓴다.
    다시 열렸던 문서가 재승인되면 같은 PRD의 다른 영역 문서(APPROVED, IN_IMPLEMENTATION, IMPL_IN_REVIEW, IMPLEMENTED)가 `siblingChanged: true`, `siblingChangedAreas`(예: `["BE"]`) 표시를 받는다(이력 SIBLING_REVISED). 담당자가 변경을 읽고 영향을 반영한 뒤 `acknowledge_sibling_change`(코멘트 선택, 영역 역할만, 표시가 없으면 변화 없이 성공)로 지운다.

PR 링크는 사람이 가리킨 근거일 뿐이며 서버가 GitHub에서 존재나 머지 여부를 검증하지 않는다. 연결된 링크는 `get_spec`의 `prLinks`(url, linkedBy, linkedAt)에 나온다.

조회: `list_specs`(kind, status, prd_id 필터, `all_versions`로 이전 버전 포함), `list_tech_docs`, `get_spec`. 응답에 kind, status, prdId, techAreas, revision(PRD 버전 번호), supersedesId, prdChanged가 있다.

도구 실패(포털 4xx/5xx 포함)는 MCP 오류(`isError=true`)로 돌아오고, 본문은 `{"status": "error", "http_status": 409, "message": "..."}` JSON이다. 모든 도구에 공통이며 `primitives/tool_errors.py`가 `status`가 `error`/`*_error`/`*_failed`이거나 `success`가 `false`인 응답을 오류로 바꾼다. CLI 동작과 종료 코드는 그대로다.

### CLI

```bash
export DOCS_PORTAL_USER=planner DOCS_PORTAL_PASSWORD=planner123
python -m cli.specs template
python -m cli.specs create --title "제목" --body-file prd.md   # 파일 대신 stdin도 가능
python -m cli.specs approve <prdId> --comment "확인"
python -m cli.specs tech-areas <prdId> BE,FE                   # PLANNER, PRD_APPROVED일 때

export DOCS_PORTAL_USER=backend DOCS_PORTAL_PASSWORD=backend123
python -m cli.specs tech-template BE
python -m cli.specs tech-create <prdId> BE --title "제목" --body-file be.md
python -m cli.specs submit <techDocId>
python -m cli.specs request-changes <techDocId> --comment "사유"  # 영역 담당자
python -m cli.specs comment <specId> --comment "내용"            # 상태 변경 없이 코멘트
python -m cli.specs update <techDocId> --body-file be.md        # DRAFT, CHANGES_REQUESTED일 때
python -m cli.specs approve <techDocId>                         # 영역 담당자
python -m cli.specs tech-list <prdId>
python -m cli.specs list --prd-id <prdId> --kind TECH_BE --status APPROVED
python -m cli.specs get <id>                                     # prLinks 포함

# 구현 (PRD가 SPEC_APPROVED일 때, 영역 담당 계정)
python -m cli.specs start-impl <techDocId>
python -m cli.specs link-pr <techDocId> https://github.com/org/repo/pull/12
python -m cli.specs unlink-pr <techDocId> https://github.com/org/repo/pull/12   # IN_IMPLEMENTATION일 때만
python -m cli.specs submit-impl <techDocId>                     # PR이 없으면 409

export DOCS_PORTAL_USER=reviewer DOCS_PORTAL_PASSWORD=reviewer123
python -m cli.specs request-impl-changes <techDocId> --comment "사유"
python -m cli.specs approve-impl <techDocId>                    # 모든 영역 완료 시 PRD가 IMPLEMENTED

# 승인 후 PRD 변경 (새 버전)
export DOCS_PORTAL_USER=planner DOCS_PORTAL_PASSWORD=planner123
python -m cli.specs new-version <prdId>                         # 이미 초안이 있으면 그 초안
python -m cli.specs update <newPrdId> --body-file prd-v2.md
python -m cli.specs approve <newPrdId>                          # 이전 버전 SUPERSEDED, 기술문서 재검토/표시
python -m cli.specs list --kind PRD --all-versions
export DOCS_PORTAL_USER=backend DOCS_PORTAL_PASSWORD=backend123
python -m cli.specs ack-prd-change <techDocId> --comment "영향 없음"  # 구현 단계 문서
python -m cli.specs reopen <techDocId> --comment "설계 오류 사유"     # 구현 중 문서를 DRAFT로 (영역 담당 또는 REVIEWER)
python -m cli.specs ack-sibling <techDocId> --comment "영향 반영"      # 다른 영역 문서 변경 확인

# OpenSpec 내보내기 (읽기 전용, 로그인한 누구나)
python -m cli.specs export-openspec <prdId>                     # ./openspec/changes/<changeName>/ 에 파일 쓰기
python -m cli.specs export-openspec <prdId> --out ./some/dir    # 폴더 지정
```

설치하면 `satc-specs`로도 실행된다. 서버의 409 사유(상태 위반, 미선언 영역, 중복 영역 등)와 403 사유는 메시지에 그대로 나오고 종료 코드는 1이다.

## 🚀 연결 확인 및 테스트 (두 방법 공통)

#### Step 1: Cursor 재시작
설정을 저장한 후 **Cursor를 완전히 재시작**합니다.

#### Step 2: 연결 상태 확인
- Cursor 하단 상태바에서 MCP 서버 연결 상태 확인
- 정상 연결 시 "MCP" 표시가 나타납니다

#### Step 3: 연결 테스트
채팅창에서 다음과 같이 테스트해보세요:

```
@satc-mcp-server 안녕하세요! 연결 테스트입니다.
```

**🎯 권장 설정 방법:**
- **일반 사용자**: 🌐 **방법 1 (Bitbucket 직접 연동)** 권장
- **개발자/고급 사용자**: 💾 **방법 2 (로컬 서버)** 권장

## 🔧 연결 문제 해결

### Bitbucket 연동 문제

**🔴 "Authentication failed" 오류:**
```bash
# 해결책 1: App Password 재생성
# 1. Bitbucket에서 기존 App Password 삭제
# 2. 새로운 App Password 생성 (권한: Repositories Read, Source code Read)
# 3. Cursor 설정에서 URL 업데이트

# 해결책 2: SSH 키 사용
# 1. SSH 키 생성 (없는 경우)
ssh-keygen -t ed25519 -C "your_email@example.com"

# 2. Bitbucket에 SSH 키 등록
# Bitbucket → Personal settings → SSH keys → Add key

# 3. Cursor 설정에서 SSH URL 사용
# git+ssh://git@bitbucket.org/okestrolab/satc-mcp-server.git
```

**🔴 "Repository not found" 오류:**
- **원인**: 잘못된 저장소 URL 또는 권한 부족
- **해결**: 저장소 URL 확인 및 접근 권한 확인

**🔴 "uv not found" 오류:**
```bash
# uv 설치 확인
uv --version

# 설치되지 않은 경우
curl -LsSf https://astral.sh/uv/install.sh | sh
# 또는
pip install uv
```

**🔴 "Transport 모드 불일치" 오류:**
```bash
# 증상: MCP 서버가 HTTP 모드로 실행되어 Cursor 연결 실패
# 해결책: 환경변수에 MCP_TRANSPORT=stdio 추가

# Cursor mcp.json 설정에서 다음 환경변수 확인:
{
    "env": {
        "MCP_TRANSPORT": "stdio",  # 필수!
        "BITBUCKET_USERNAME": "your_username",
        "BITBUCKET_APP_PASSWORD": "your_password"
    }
}
```

**🔴 "브랜치 참조 오류" 문제:**
```bash

# 올바른 URL 형식:
git+https://USER:PASS@bitbucket.org/okestrolab/satc-mcp-server.git@main

# 개인 브랜치 사용 URL :
git+https://USER:PASS@bitbucket.org/okestrolab/satc-mcp-server.git@feature/packaging
```

**🔴 "MCP 서버 초기화 실패" 오류:**
```bash
# 디버깅 명령어로 직접 테스트
export MCP_TRANSPORT=stdio
export BITBUCKET_USERNAME=your_username  
export BITBUCKET_APP_PASSWORD=your_password
export BITBUCKET_WORKSPACE=okestrolab

# 테스트 실행
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test-client", "version": "1.0.0"}}}' | uvx --from git+https://${BITBUCKET_USERNAME}:${BITBUCKET_APP_PASSWORD}@bitbucket.org/okestrolab/satc-mcp-server.git@main satc-mcp-server

# 성공 시 JSON 응답 출력됨
```

### 로컬 서버 연동 문제

**🔴 연결 실패 시:**
```bash
# 1. 서버 상태 확인
curl http://127.0.0.1:5555/mcp/health

# 2. 포트 충돌 확인
lsof -i :5555

# 3. 방화벽 설정 확인 (macOS)
sudo pfctl -sr | grep 5555
```

**⚠️ 자주 발생하는 문제:**
- **Transport 모드 불일치**: MCP 서버가 HTTP 모드로 실행되어 Cursor와 연결 실패
- **브랜치 참조 오류**: main 브랜치 사용 권장
- **환경변수 누락**: MCP_TRANSPORT=stdio 및 Bitbucket 인증 정보 필요
- **포트 충돌**: 다른 프로세스가 5555 포트 사용 중
- **환경변수 미설정**: `.env` 파일의 API 토큰 누락
- **권한 문제**: SSH 키 설정 필요 (Kubernetes 기능 사용 시)
- **Python 버전**: Python 3.11+ 필요

#### MCP 서버 상태 모니터링

```bash
# 서버 로그 실시간 확인
tail -f /path/to/satc-mcp-server/logs/server.log

# 서버 상태 체크
curl -s http://127.0.0.1:5555/mcp/status | jq
```

### 2. 통합 워크플로우 실행

#### ✅ 연결 테스트 (필수)

먼저 MCP 서버가 정상 연결되었는지 확인:

```
@satc-mcp-server 안녕하세요! 연결 테스트입니다.
```

#### 🚀 전체 자동화 워크플로우 (권장)

**TypeScript 프로젝트:**
```
@satc-mcp-server
로그인 컴포넌트를 구현해줘. 사용자 이메일과 비밀번호 입력받고, Figma 디자인에 맞춰서 만들어줘.
```

**Java Spring Boot 프로젝트:**
```
@satc-mcp-server  
사용자 관리 REST API를 구현해줘. CRUD 기능과 검증 로직 포함해서.
```

**Go 프로젝트:**
```
@satc-mcp-server
Gin 프레임워크로 상품 목록 API 만들어줘. 페이징과 검색 기능 포함.
```

**자동으로 6단계가 순차 실행됩니다:**
1. **프로젝트 언어 확인** → 2. **명세서 검색** → 3. **Figma 분석** (TS) → 4. **개발 가이드** → 5. **테스트** → 6. **PR 생성**

#### 📱 개별 기능 사용 예시

**AI 문서 검색:**
```
@satc-mcp-server
TypeScript에서 에러 처리 표준이 뭐야?
```

**Kubernetes 관리:**
```
@satc-mcp-server
argo 네임스페이스의 pod 상태 확인해줘
```

**OpenAPI 문서 생성:**
```
@satc-mcp-server
현재 Go 프로젝트의 API 문서를 OpenAPI 형식으로 생성해줘
```

**피그마 이미지 다운로드 (새로운 기능!):**
```
@satc-mcp-server
이 피그마 디자인을 이미지로 다운로드해서 작업공간에 저장해줘: https://www.figma.com/design/abc123/My-Design?node-id=1-2
```

**피그마→스토리북 통합 워크플로우 (완전 자동화!):**
```
@satc-mcp-server
이 피그마 디자인으로 LoginButton 컴포넌트와 스토리북을 자동 생성해줘: https://www.figma.com/design/abc123/Login-Design?node-id=1-2
```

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

#### 🗄️ MariaDB 데이터베이스 조회 도구들

```python
# 1. 모든 스키마(데이터베이스) 목록 조회
get_mariadb_schemas()

# 2. 특정 스키마의 테이블 목록 조회
get_mariadb_tables(schema_name="my_database")

# 3. 테이블의 컬럼 정보 조회
get_mariadb_table_columns(
    schema_name="my_database",
    table_name="users"
)

# 4. 테이블의 인덱스 정보 조회
get_mariadb_table_indexes(
    schema_name="my_database", 
    table_name="users"
)

# 5. 테이블의 외래키 정보 조회
get_mariadb_table_foreign_keys(
    schema_name="my_database",
    table_name="orders"
)

# 6. 테이블의 종합 정보 조회 (컬럼, 인덱스, 외래키 포함)
get_detailed_table_info(
    schema_name="my_database",
    table_name="users"
)
```

#### 🔍 OpenSearch 인덱스 및 쿼리 관리 도구들

```python
# 1. 모든 OpenSearch 인덱스 목록 조회
get_opensearch_indices()

# 2. 특정 인덱스의 상세 정보 조회
get_opensearch_index_info(index_name="my_index")

# 3. 인덱스의 컬럼(필드) 정보 조회
get_opensearch_columns(index_name="my_index")

# 4. OpenSearch 쿼리 생성
generate_opensearch_query(
    index_name="my_index",
    query_type="match",
    query_params={
        "field": "content",
        "value": "search term",
        "fuzziness": "AUTO"
    }
)

# 5. 생성된 쿼리 실행
execute_opensearch_query(
    query={
        "index": "my_index",
        "body": {
            "query": {"match": {"content": "search term"}},
            "size": 10
        }
    }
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
│   ├── bitbucket_client.py       # Bitbucket API 클라이언트
│   ├── elasticsearch_client.py   # Elasticsearch 클라이언트
│   ├── mariadb_client.py         # MariaDB 클라이언트
│   └── opensearch_client.py      # OpenSearch 클라이언트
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
│   ├── simple_bitbucket_test.py  # 간단한 Bitbucket 테스트
│   ├── test_mariadb_client.py    # MariaDB 클라이언트 테스트
│   ├── test_mariadb_integration.py # MariaDB MCP Tool 통합 테스트
│   ├── mariadb_usage_example.py  # MariaDB 사용 예제
│   └── test_opensearch_tools.py  # OpenSearch 도구 테스트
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




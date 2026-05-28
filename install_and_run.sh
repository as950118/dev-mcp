#!/bin/bash

# SATC MCP Server 설치 및 실행 스크립트
# 지원 OS: macOS, Linux
# 최소 요구사항: Python 3.11+

set -e  # 에러 발생 시 스크립트 중단

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 로그 함수들
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Python 버전 확인
check_python_version() {
    log_info "Python 버전 확인 중..."
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_VERSION=$(python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        PYTHON_CMD="python"
    else
        log_error "Python이 설치되어 있지 않습니다!"
        log_info "Python 3.11+ 설치 방법:"
        echo "  - macOS: brew install python@3.11"
        echo "  - Ubuntu/Debian: sudo apt install python3.11"
        echo "  - CentOS/RHEL: sudo yum install python3.11"
        exit 1
    fi
    
    # 버전 비교 (3.11 이상 필요)
    if [[ $(echo "$PYTHON_VERSION >= 3.11" | bc -l 2>/dev/null || python3 -c "print($PYTHON_VERSION >= 3.11)") == *"True"* ]] || 
       [[ $(echo "$PYTHON_VERSION" | awk -F. '{print ($1*100 + $2)}') -ge 311 ]]; then
        log_success "Python $PYTHON_VERSION 감지됨 ✓"
    else
        log_error "Python 3.11 이상이 필요합니다. 현재 버전: $PYTHON_VERSION"
        log_info "Python 업그레이드 방법:"
        echo "  - macOS: brew install python@3.11"
        echo "  - Ubuntu: sudo apt install python3.11"
        exit 1
    fi
}

# uv 설치 확인 및 설치
install_uv() {
    log_info "uv 설치 상태 확인 중..."
    
    if command -v uv &> /dev/null; then
        UV_VERSION=$(uv --version)
        log_success "uv가 이미 설치되어 있습니다: $UV_VERSION"
        return 0
    fi
    
    log_warning "uv가 설치되어 있지 않습니다. 설치를 진행합니다..."
    
    # OS 감지
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            log_info "Homebrew로 uv 설치 중..."
            brew install uv
        else
            log_info "curl로 uv 설치 중..."
            curl -LsSf https://astral.sh/uv/install.sh | sh
            # PATH에 추가
            export PATH="$HOME/.cargo/bin:$PATH"
        fi
    else
        # Linux
        log_info "curl로 uv 설치 중..."
        curl -LsSf https://astral.sh/uv/install.sh | sh
        # PATH에 추가
        export PATH="$HOME/.cargo/bin:$PATH"
    fi
    
    # 설치 확인
    if command -v uv &> /dev/null; then
        UV_VERSION=$(uv --version)
        log_success "uv 설치 완료: $UV_VERSION"
    else
        log_error "uv 설치에 실패했습니다."
        log_info "수동 설치를 시도해보세요: pip install uv"
        exit 1
    fi
}

# 환경변수 설정 확인
setup_environment() {
    log_info "환경변수 설정 확인 중..."
    
    if [[ ! -f ".env" ]]; then
        log_warning ".env 파일이 없습니다. 템플릿을 생성합니다..."
        cat > .env << 'EOF'
# MCP 서버 설정
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=5555

# OAuth 공개 URL — 원격 서버 배포 시 외부에 노출되는 주소로 설정
# (OAuth authorize/callback URL이 이 값으로 발급됩니다)
# 로컬 사용 시 비워두면 http://127.0.0.1:${MCP_SERVER_PORT} 가 사용됩니다.
# SATC_OAUTH_BASE_URL=https://mcp.example.com

# Figma API 연동 (TypeScript 프로젝트용) - 선택사항
# FIGMA_API_TOKEN=your_figma_token_here
# FIGMA_FILE_KEY=your_file_key
# FIGMA_FILE_URL=https://www.figma.com/file/your_file_key/your_file_name

# Bitbucket API 연동 (PR 자동화용) - 선택사항
# BITBUCKET_USERNAME=your_username
# BITBUCKET_APP_PASSWORD=your_app_password
# BITBUCKET_WORKSPACE=your_workspace_name
EOF
        log_success ".env 템플릿 파일이 생성되었습니다."
        log_info "필요에 따라 .env 파일을 편집하여 API 토큰을 설정하세요."
    else
        log_success ".env 파일이 존재합니다 ✓"
    fi
}

# 패키지 빌드
build_package() {
    log_info "패키지 빌드 중..."
    
    if [[ ! -f "pyproject.toml" ]]; then
        log_error "pyproject.toml 파일이 없습니다. SATC MCP 서버 디렉토리에서 실행하세요."
        exit 1
    fi
    
    uv build
    
    if [[ $? -eq 0 ]]; then
        log_success "패키지 빌드 완료 ✓"
        log_info "빌드된 파일들:"
        ls -la dist/ 2>/dev/null || log_warning "dist/ 디렉토리를 찾을 수 없습니다."
    else
        log_error "패키지 빌드에 실패했습니다."
        exit 1
    fi
}

# 서버 실행 (로컬/원격 — OAuth /oauth/login 포함)
run_server() {
    # .env 의 SATC_OAUTH_BASE_URL / MCP_SERVER_PORT 가 안내 URL에도 반영되도록 먼저 로드
    if [[ -f "${SCRIPT_DIR}/.env" ]]; then
        set -a
        . "${SCRIPT_DIR}/.env"
        set +a
    fi
    local _port="${MCP_SERVER_PORT:-5555}"
    local _public_url="${SATC_OAUTH_BASE_URL:-http://127.0.0.1:${_port}}"

    log_info "SATC MCP 서버를 실행합니다..."
    log_info "서버 중지: Ctrl+C"
    log_info "서버 URL: ${_public_url}/mcp"
    log_info "OAuth 로그인: ${_public_url}/oauth/login (Cursor Connect 후 브라우저)"
    echo ""
    exec "${SCRIPT_DIR}/scripts/start-http.sh"
}

# 메인 실행 함수
main() {
    echo "========================================"
    echo "🚀 SATC MCP Server 설치 및 실행 스크립트"
    echo "========================================"
    echo ""
    
    # 1. Python 버전 확인
    check_python_version
    echo ""
    
    # 2. uv 설치
    install_uv
    echo ""
    
    # 3. 환경변수 설정
    setup_environment
    echo ""
    
    # 4. 패키지 빌드
    build_package
    echo ""
    
    # 5. 서버 실행 여부 확인
    echo "========================================="
    log_success "설치가 완료되었습니다! 🎉"
    echo ""
    echo "다음 단계:"
    echo "1. Cursor에서 MCP 서버 설정 추가"
    echo "2. 서버 실행 (아래 명령어 중 선택)"
    echo ""
    echo "💡 실행 방법 (OAuth 로그인 페이지 포함):"
    echo "   ./scripts/start-http.sh"
    echo "   또는"
    echo "   MCP_TRANSPORT=http uv run python main.py"
    echo ""
    
    read -p "지금 서버를 실행하시겠습니까? (y/N): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo ""
        run_server
    else
        log_info "나중에 './scripts/start-http.sh' 로 서버를 실행하세요."
    fi
}

# 스크립트 실행
main "$@"

"""
MCP 서버 설정 및 상수 정의
"""

import os
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# 언어별 워크플로우 스텝 정의 (사용자 요청에 따른 업데이트)
LANGUAGE_TASKS = {
    "TypeScript": [
        "언어에 따른 표준 문서 조회",
        "사용자가 입력한 코드로 개발 명세서 조회",
        "Figma 조회",
        "Figma, 표준 문서 기반으로 cursor에 개발 요청",
        "테스트 코드 작성 및 검증",
        "PR 템플릿 생성",
        "Bitbucket Repository에 자동 PR 생성",
    ],
    "Java": [
        "언어에 따른 표준 문서 조회",
        "사용자가 입력한 코드로 개발 명세서 조회",
        "표준 문서에 맞춰 cursor에 개발 요청",
        "테스트 코드 작성 및 검증",
        "PR 템플릿 생성",
        "Bitbucket Repository에 자동 PR 생성",
    ],
    "Go": [
        "언어에 따른 표준 문서 조회",
        "사용자가 입력한 코드로 개발 명세서 조회",
        "표준 문서에 맞춰 cursor에 개발 요청",
        "테스트 코드 작성 및 검증",
        "PR 템플릿 생성",
        "Bitbucket Repository에 자동 PR 생성",
    ]
}

# 언어별 문서 경로 매핑
LANGUAGE_DOC_PATHS = {
    "TypeScript": "docs/DevelopmentStandardsDefinition/typescript/",
    "Java": "docs/DevelopmentStandardsDefinition/java/",
    "Go": "docs/DevelopmentStandardsDefinition/go/"
}

# 추가 문서 경로 (언어 무관)
ADDITIONAL_DOC_PATHS = {
    "FunctionalSpecification": "docs/FunctionalSpecification/"
}

# 전역 상태 변수
called_meta = False
project_meta_data = {}

# 동적으로 생성될 리소스 목록 저장
registered_resources = []

# 서버 설정
MCP_SERVER_CONFIG = {
    "name": "Standard for AI Tools Commando(SATC) MCP SERVER",
    "host": os.getenv("MCP_SERVER_HOST", "0.0.0.0"),
    "port": int(os.getenv("MCP_SERVER_PORT", "5555"))
}

# Figma 설정
FIGMA_CONFIG = {
    "api_token": os.getenv("FIGMA_API_TOKEN"),
    "file_key": os.getenv("FIGMA_FILE_KEY"),
    "file_url": os.getenv("FIGMA_FILE_URL"),
    "default_image_format": "png",
    "default_scale": 2.0
}

# Bitbucket 설정
BITBUCKET_CONFIG = {
    "username": os.getenv("BITBUCKET_USERNAME", "jyshin2"),
    "app_password": os.getenv("BITBUCKET_APP_PASSWORD"),
    "workspace": os.getenv("BITBUCKET_WORKSPACE", "okestrolab"),
    "default_target_branch": "dev",
    "default_source_branch": "feature/auto-generated-pr"
}

# 언어별 Repository 매핑
LANGUAGE_REPOSITORIES = {
    "Java": {
        "name": "okestro-cmp-java",
        "clone_url": "https://jyshin2@bitbucket.org/okestrolab/okestro-cmp-java.git"
    },
    "Go": {
        "name": "okestro-cmp-go", 
        "clone_url": "https://jyshin2@bitbucket.org/okestrolab/okestro-cmp-go.git"
    },
    "TypeScript": {
        "name": "okestro-cmp-app",
        "clone_url": "https://jyshin2@bitbucket.org/okestrolab/okestro-cmp-app.git"
    }
}

ELASTICSEARCH_CONFIG = {
    "host": os.getenv("ES_HOST", "15.164.158.85"),
    "port": int(os.getenv("ES_PORT", "9200"))
}

# OpenSearch 설정
OPENSEARCH_CONFIG = {
    "host": os.getenv("OPENSEARCH_HOST", "localhost"),
    "port": int(os.getenv("OPENSEARCH_PORT", "9200"))
}

# MariaDB 설정
MARIADB_CONFIG = {
    "host": os.getenv("MARIADB_HOST", "localhost"),
    "port": int(os.getenv("MARIADB_PORT", "3306")),
    "user": os.getenv("MARIADB_USER", "root"),
    "password": os.getenv("MARIADB_PASSWORD", ""),
    "database": os.getenv("MARIADB_DATABASE", "information_schema")
}

# Swagger API 설정
SWAGGER_CONFIG = {
    "admin_api_url": "https://dev.admin.okestro.cloud/v1/maestro/admin/api-docs",
    "swagger_ui_url": "https://dev.admin.okestro.cloud/v1/maestro/admin/webjars/swagger-ui/index.html"
}

# 프로젝트 경로 설정
PROJECT_CONFIG = {
    "typescript_project_path": os.getenv("TYPESCRIPT_PROJECT_PATH", "/Users/jogihyeon1/Desktop/khjo/workspace/maestro/okestro-cmp-app"),
    "java_project_path": os.getenv("JAVA_PROJECT_PATH", "/Users/jogihyeon1/Desktop/khjo/workspace/maestro/okestro-cmp-java"),
    "go_project_path": os.getenv("GO_PROJECT_PATH", "/Users/jogihyeon1/Desktop/khjo/workspace/maestro/okestro-cmp-go"),
    "default_component_path": os.getenv("DEFAULT_COMPONENT_PATH", "libs/shared/ui/src/form-elements/input-components")
}

# 스타일 태그 사용 제한 설정
STYLE_TAG_CONFIG = {
    "disable_style_tags": True,  # 스타일 태그만 사용 안함
    "allowed_style_tags": [],    # 허용된 스타일 태그 목록 (비어있음)
    "blocked_style_tags": [     # 차단된 스타일 태그 목록 (스타일 관련만)
        "style", "link"
    ]
}

# GitLab 설정
GITLAB_CONFIG = {
    "personal_access_token": os.getenv("GITLAB_PERSONAL_ACCESS_TOKEN", ""),
    "host": os.getenv("GITLAB_HOST", "https://gitlab.com")
}

# Atlassian (Jira/Confluence) 설정
ATLASSIAN_CONFIG = {
    "host": os.getenv("ATLASSIAN_HOST", ""),
    "email": os.getenv("ATLASSIAN_EMAIL", ""),
    "api_token": os.getenv("ATLASSIAN_API_TOKEN", "")
}

# JWT 및 인증 설정
import secrets
JWT_CONFIG = {
    "secret_key": os.getenv("JWT_SECRET_KEY", secrets.token_hex(32)),
    "expiry_days": int(os.getenv("JWT_EXPIRY_DAYS", "1"))
}

# 인증용 local DB 경로
AUTH_DB_PATH = os.getenv("AUTH_DB_PATH", "/Users/heonjinjeong/.gemini/antigravity/scratch/mcp_auth.db")

# 관리자 대시보드 및 리포트 설정
ADMIN_CONFIG = {
    "report_export_dir": os.getenv(
        "ADMIN_REPORT_EXPORT_DIR",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports"),
    ),
    "dashboard_enabled": os.getenv("ADMIN_DASHBOARD_ENABLED", "true").lower() == "true",
}
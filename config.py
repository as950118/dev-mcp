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
        "PR 템플릿에 맞춰 PR 요청",
    ],
    "Java": [
        "언어에 따른 표준 문서 조회",
        "사용자가 입력한 코드로 개발 명세서 조회",
        "표준 문서에 맞춰 cursor에 개발 요청",
        "테스트 코드 작성 및 검증",
        "PR 템플릿에 맞춰 PR 요청",
    ],
    "Go": [
        "언어에 따른 표준 문서 조회",
        "사용자가 입력한 코드로 개발 명세서 조회",
        "표준 문서에 맞춰 cursor에 개발 요청",
        "테스트 코드 작성 및 검증",
        "PR 템플릿에 맞춰 PR 요청",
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

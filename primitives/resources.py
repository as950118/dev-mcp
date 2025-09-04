"""
MCP 서버 Resource 핸들러들
"""

import logging
from config import registered_resources

logger = logging.getLogger("FastMCPServer")


def setup_resources(mcp):
    """MCP Resource들을 등록하는 함수"""
    
    @mcp.resource("docs://")
    def get_all_documents_index() -> str:
        """전체 문서 인덱스 반환"""
        result = "# 개발 표준 문서 전체 목록\n\n"
        
        current_language = None
        for resource in sorted(registered_resources, key=lambda x: (x["language"], x["filename"])):
            if current_language != resource["language"]:
                current_language = resource["language"]
                result += f"\n## {current_language}\n\n"
            
            result += f"- [{resource['filename']}]({resource['uri']})\n"
        
        return result

    @mcp.resource("docs://typescript/")
    def get_typescript_docs_index() -> str:
        """TypeScript 문서 목록"""
        docs = [r for r in registered_resources if r["language"] == "TypeScript"]
        result = "# TypeScript 개발 표준 문서\n\n"
        for doc in docs:
            result += f"- [{doc['filename']}]({doc['uri']})\n"
        return result

    @mcp.resource("docs://java/")  
    def get_java_docs_index() -> str:
        """Java 문서 목록"""
        docs = [r for r in registered_resources if r["language"] == "Java"]
        result = "# Java 개발 표준 문서\n\n"
        for doc in docs:
            result += f"- [{doc['filename']}]({doc['uri']})\n"
        return result

    @mcp.resource("docs://go/")
    def get_go_docs_index() -> str:
        """Go 문서 목록"""
        docs = [r for r in registered_resources if r["language"] == "Go"]
        result = "# Go 개발 표준 문서\n\n"
        for doc in docs:
            result += f"- [{doc['filename']}]({doc['uri']})\n"
        return result

    @mcp.resource("docs://functionalspecification/")
    def get_functional_spec_docs_index() -> str:
        """기능 명세 문서 목록"""
        docs = [r for r in registered_resources if r["language"] == "FunctionalSpecification"]
        result = "# 기능 명세 문서\n\n"
        for doc in docs:
            result += f"- [{doc['filename']}]({doc['uri']})\n"
        return result

    # 문서 검색을 위한 리소스
    @mcp.resource("docs://search")
    def get_document_search() -> str:
        """전체 등록된 리소스 목록 반환"""
        result = "# 등록된 개발 표준 문서 리소스\n\n"
        result += f"총 {len(registered_resources)}개 문서가 리소스로 등록되었습니다.\n\n"
        
        # 언어별로 그룹화
        languages = {}
        for resource in registered_resources:
            lang = resource["language"]
            if lang not in languages:
                languages[lang] = []
            languages[lang].append(resource)
        
        for language, docs in languages.items():
            result += f"## {language} ({len(docs)}개)\n\n"
            for doc in sorted(docs, key=lambda x: x["filename"]):
                result += f"- **{doc['filename']}**\n"
                result += f"  - URI: `{doc['uri']}`\n"
                result += f"  - 파일: `{doc['file_path']}`\n\n"
        
        result += "\n## 사용법\n\n"
        result += "Cursor에서 리소스에 접근하려면:\n"
        result += "1. `docs://` - 전체 문서 목록\n" 
        result += "2. `docs://typescript/` - TypeScript 문서 목록\n"
        result += "3. `docs://java/` - Java 문서 목록\n"
        result += "4. `docs://go/` - Go 문서 목록\n"
        result += "5. 개별 문서: 위 목록의 URI 사용\n"
        
        return result

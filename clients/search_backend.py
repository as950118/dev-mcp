"""
query_functional_specification 이 쓰는 검색 저장소 선택 (SEARCH_BACKEND)

두 백엔드는 같은 두 메서드 search_documents(query, size), get_document(document_id)를 낸다.
es 는 기존 ElasticSearchClient 를 그대로 쓰고, postgres 는 indexing 서비스 HTTP API 를 부른다.
"""
import logging
from typing import Any, Dict, Optional
from urllib.parse import quote

import requests

from config import SEARCH_CONFIG

logger = logging.getLogger(__name__)

TIMEOUT = 30


class IndexingSearchBackend:
    """indexing 서비스의 GET /api/v1/search-documents, GET /api/v1/documents/{id} 호출"""

    def __init__(self, base_url: str, session: Optional[requests.Session] = None):
        self.base_url = base_url.rstrip("/")
        self._http = session or requests.Session()

    def search_documents(self, query: str, size: int = 10, from_: int = 0) -> Dict[str, Any]:
        # 오류를 삼키지 않고 올려 보낸다. 호출 쪽이 functional_specification_error 로 알린다.
        response = self._http.get(
            f"{self.base_url}/api/v1/search-documents",
            params={"q": query, "size": size, "from": from_},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        return response.json()

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        response = self._http.get(
            f"{self.base_url}/api/v1/documents/{quote(document_id, safe='')}",
            timeout=TIMEOUT,
        )
        if response.status_code == 404:
            logger.warning(f"Full document not found: {document_id}")
            return None
        response.raise_for_status()
        return response.json()


def create_search_backend():
    if SEARCH_CONFIG["backend"] == "postgres":
        return IndexingSearchBackend(SEARCH_CONFIG["indexing_api_url"])
    # postgres 에서는 ES 클라이언트 모듈(임포트 시 인스턴스 생성)을 아예 불러오지 않는다.
    from clients.elasticsearch_client import elasticsearch_client
    return elasticsearch_client

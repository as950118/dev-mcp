"""
OpenSearch 도구 테스트
"""
import pytest
import os
import sys
from unittest.mock import Mock, patch

# 프로젝트 루트를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.opensearch_tools import setup_opensearch_tools
from clients.opensearch_client import OpenSearchClient


class TestOpenSearchTools:
    """OpenSearch 도구 테스트 클래스"""
    
    def test_setup_opensearch_tools(self):
        """OpenSearch 도구 설정 함수 테스트"""
        # Mock MCP 객체 생성
        mock_mcp = Mock()
        
        # setup_opensearch_tools 함수 호출
        setup_opensearch_tools(mock_mcp)
        
        # @mcp.tool() 데코레이터가 5번 호출되었는지 확인
        assert mock_mcp.tool.call_count == 5
    
    def test_opensearch_client_import(self):
        """OpenSearch 클라이언트 import 테스트"""
        from clients.opensearch_client import OpenSearchClient, opensearch_client
        
        # 클라이언트 인스턴스 생성 테스트
        client = OpenSearchClient()
        assert client is not None
        
        # 전역 클라이언트 인스턴스 테스트
        assert opensearch_client is not None


if __name__ == "__main__":
    pytest.main([__file__])

"""
Full document Elasticsearch client with Korean and code-optimized analyzers
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError as ESConnectionError, NotFoundError
from config import ELASTICSEARCH_CONFIG

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)  # 명시적으로 로그 레벨 설정


class ElasticSearchClient:
    """Elasticsearch client for full document indexing with Korean and code support"""
    
    def __init__(self):
        """Initialize Elasticsearch client for full documents"""
        # Construct Elasticsearch URL
        ES_HOST = ELASTICSEARCH_CONFIG.get("host", "15.164.158.85")
        ES_PORT = ELASTICSEARCH_CONFIG.get("port", "9200")
        es_url = f"http://{ES_HOST}:{ES_PORT}"
        
        self.client = Elasticsearch(
            hosts=[es_url],
            request_timeout=30,
            max_retries=3,
            retry_on_timeout=True
        )
        
        self.index_name = "full_documents"
        
        logger.info(f"Initialized ElasticSearchClient with index: {self.index_name}")
    
    def search_documents(self, query: str, size: int = 10, from_: int = 0) -> Dict[str, Any]:
        """
        Search full documents
        
        Args:
            query: Search query string
            size: Number of results to return
            from_: Starting offset
            
        Returns:
            Search results dictionary
        """
        try:
            search_body = {
                "query": {
                    "multi_match": {
                        "query": query,
                        "fields": [
                            "title^10",
                            "title.mixed^5", 
                            "content^2",
                            "content.mixed",
                            "content.code"
                        ],
                        "type": "best_fields",
                        "fuzziness": "AUTO"
                    }
                },
                "highlight": {
                    "fields": {
                        "title": {},
                        "content": {
                            "fragment_size": 150,
                            "number_of_fragments": 3
                        }
                    }
                },
                "size": size,
                "from": from_
            }
            
            response = self.client.search(
                index=self.index_name,
                body=search_body
            )
            
            hits = response.get("hits", {})
            total = hits.get("total", {})
            
            results = []
            for hit in hits.get("hits", []):
                result = {
                    "document_id": hit["_source"]["document_id"],
                    "title": hit["_source"]["title"],
                    "score": hit["_score"],
                    "metadata": hit["_source"]["metadata"],
                    "highlight": hit.get("highlight", {})
                }
                results.append(result)
            
            return {
                "total_results": total.get("value", 0) if isinstance(total, dict) else total,
                "returned_results": len(results),
                "max_score": hits.get("max_score", 0),
                "results": results
            }
            
        except NotFoundError as e:
            logger.warning(f"ElasticSearch index not found: {e}")
            return {
                "total_results": 0,
                "returned_results": 0,
                "max_score": 0,
                "results": [],
                "error": "Index not found - ElasticSearch may not be properly configured"
            }
        except ESConnectionError as e:
            logger.error(f"ElasticSearch connection error: {e}")
            return {
                "total_results": 0,
                "returned_results": 0,
                "max_score": 0,
                "results": [],
                "error": "ElasticSearch connection failed"
            }
        except Exception as e:
            logger.error(f"Error searching full documents: {e}")
            return {
                "total_results": 0,
                "returned_results": 0,
                "max_score": 0,
                "results": [],
                "error": str(e)
            }
    
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a full document by ID
        
        Args:
            document_id: Document ID to retrieve
            
        Returns:
            Document data or None if not found
        """
        try:
            response = self.client.get(
                index=self.index_name,
                id=document_id
            )
            
            return response.get("_source")
            
        except NotFoundError:
            logger.warning(f"Full document not found: {document_id}")
            return None
        except Exception as e:
            logger.error(f"Error getting full document {document_id}: {e}")
            return None

# Global full document client instance
elasticsearch_client = ElasticSearchClient()

"""
OpenSearch client for index, column, and query operations
"""
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError as ESConnectionError, NotFoundError
from config import OPENSEARCH_CONFIG

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class OpenSearchClient:
    """OpenSearch client for index, column, and query operations"""
    
    def __init__(self):
        """Initialize OpenSearch client"""
        # Construct OpenSearch URL
        OPENSEARCH_HOST = OPENSEARCH_CONFIG.get("host", "localhost")
        OPENSEARCH_PORT = OPENSEARCH_CONFIG.get("port", "9200")
        opensearch_url = f"http://{OPENSEARCH_HOST}:{OPENSEARCH_PORT}"
        
        self.client = Elasticsearch(
            hosts=[opensearch_url],
            request_timeout=30,
            max_retries=3,
            retry_on_timeout=True
        )
        
        logger.info(f"Initialized OpenSearchClient with host: {opensearch_url}")
    
    def get_all_indices(self) -> Dict[str, Any]:
        """
        Get all indices in OpenSearch
        
        Returns:
            Dictionary containing indices information
        """
        try:
            response = self.client.cat.indices(format="json")
            
            indices = []
            for index_info in response:
                indices.append({
                    "name": index_info.get("index", ""),
                    "health": index_info.get("health", ""),
                    "status": index_info.get("status", ""),
                    "docs_count": int(index_info.get("docs.count", 0)),
                    "store_size": index_info.get("store.size", ""),
                    "pri": int(index_info.get("pri", 0)),
                    "rep": int(index_info.get("rep", 0))
                })
            
            return {
                "total_indices": len(indices),
                "indices": indices
            }
            
        except ESConnectionError as e:
            logger.error(f"OpenSearch connection error: {e}")
            return {
                "total_indices": 0,
                "indices": [],
                "error": "OpenSearch connection failed"
            }
        except Exception as e:
            logger.error(f"Error getting indices: {e}")
            return {
                "total_indices": 0,
                "indices": [],
                "error": str(e)
            }
    
    def get_index_info(self, index_name: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific index
        
        Args:
            index_name: Name of the index
            
        Returns:
            Dictionary containing index information
        """
        try:
            # Get index settings and mappings
            settings_response = self.client.indices.get_settings(index=index_name)
            mappings_response = self.client.indices.get_mapping(index=index_name)
            
            index_info = settings_response.get(index_name, {})
            mappings = mappings_response.get(index_name, {}).get("mappings", {})
            
            # Extract field information from mappings
            fields = []
            properties = mappings.get("properties", {})
            
            for field_name, field_config in properties.items():
                field_info = {
                    "name": field_name,
                    "type": field_config.get("type", "unknown"),
                    "analyzer": field_config.get("analyzer"),
                    "search_analyzer": field_config.get("search_analyzer"),
                    "index": field_config.get("index", True),
                    "doc_values": field_config.get("doc_values", True)
                }
                
                # Handle nested fields
                if field_config.get("type") == "nested":
                    nested_properties = field_config.get("properties", {})
                    field_info["nested_fields"] = list(nested_properties.keys())
                
                fields.append(field_info)
            
            return {
                "index_name": index_name,
                "settings": index_info.get("settings", {}),
                "mappings": mappings,
                "fields": fields,
                "total_fields": len(fields)
            }
            
        except NotFoundError:
            logger.warning(f"Index not found: {index_name}")
            return {
                "index_name": index_name,
                "error": "Index not found"
            }
        except ESConnectionError as e:
            logger.error(f"OpenSearch connection error: {e}")
            return {
                "index_name": index_name,
                "error": "OpenSearch connection failed"
            }
        except Exception as e:
            logger.error(f"Error getting index info for {index_name}: {e}")
            return {
                "index_name": index_name,
                "error": str(e)
            }
    
    def get_index_columns(self, index_name: str) -> Dict[str, Any]:
        """
        Get column (field) information for a specific index
        
        Args:
            index_name: Name of the index
            
        Returns:
            Dictionary containing column information
        """
        try:
            mappings_response = self.client.indices.get_mapping(index=index_name)
            mappings = mappings_response.get(index_name, {}).get("mappings", {})
            
            columns = []
            properties = mappings.get("properties", {})
            
            def extract_fields(properties_dict, prefix=""):
                for field_name, field_config in properties_dict.items():
                    full_field_name = f"{prefix}.{field_name}" if prefix else field_name
                    
                    column_info = {
                        "name": full_field_name,
                        "type": field_config.get("type", "unknown"),
                        "analyzer": field_config.get("analyzer"),
                        "search_analyzer": field_config.get("search_analyzer"),
                        "index": field_config.get("index", True),
                        "doc_values": field_config.get("doc_values", True),
                        "format": field_config.get("format"),
                        "null_value": field_config.get("null_value")
                    }
                    
                    # Handle nested fields
                    if field_config.get("type") == "nested":
                        nested_properties = field_config.get("properties", {})
                        column_info["nested_fields"] = list(nested_properties.keys())
                        # Recursively extract nested fields
                        extract_fields(nested_properties, full_field_name)
                    
                    columns.append(column_info)
            
            extract_fields(properties)
            
            return {
                "index_name": index_name,
                "columns": columns,
                "total_columns": len(columns)
            }
            
        except NotFoundError:
            logger.warning(f"Index not found: {index_name}")
            return {
                "index_name": index_name,
                "columns": [],
                "total_columns": 0,
                "error": "Index not found"
            }
        except ESConnectionError as e:
            logger.error(f"OpenSearch connection error: {e}")
            return {
                "index_name": index_name,
                "columns": [],
                "total_columns": 0,
                "error": "OpenSearch connection failed"
            }
        except Exception as e:
            logger.error(f"Error getting columns for {index_name}: {e}")
            return {
                "index_name": index_name,
                "columns": [],
                "total_columns": 0,
                "error": str(e)
            }
    
    def generate_query(self, index_name: str, query_type: str = "match_all", 
                      query_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate OpenSearch query based on type and parameters
        
        Args:
            index_name: Name of the index
            query_type: Type of query (match_all, match, term, range, bool, etc.)
            query_params: Parameters for the query
            
        Returns:
            Dictionary containing generated query
        """
        try:
            query_params = query_params or {}
            
            # Base query structure
            query = {
                "index": index_name,
                "body": {
                    "query": {},
                    "size": query_params.get("size", 10),
                    "from": query_params.get("from", 0)
                }
            }
            
            # Generate query based on type
            if query_type == "match_all":
                query["body"]["query"] = {"match_all": {}}
                
            elif query_type == "match":
                field = query_params.get("field", "content")
                value = query_params.get("value", "")
                query["body"]["query"] = {
                    "match": {
                        field: {
                            "query": value,
                            "fuzziness": query_params.get("fuzziness", "AUTO")
                        }
                    }
                }
                
            elif query_type == "term":
                field = query_params.get("field", "status")
                value = query_params.get("value", "")
                query["body"]["query"] = {
                    "term": {
                        field: value
                    }
                }
                
            elif query_type == "range":
                field = query_params.get("field", "timestamp")
                gte = query_params.get("gte")
                lte = query_params.get("lte")
                gt = query_params.get("gt")
                lt = query_params.get("lt")
                
                range_query = {"range": {field: {}}}
                if gte is not None:
                    range_query["range"][field]["gte"] = gte
                if lte is not None:
                    range_query["range"][field]["lte"] = lte
                if gt is not None:
                    range_query["range"][field]["gt"] = gt
                if lt is not None:
                    range_query["range"][field]["lt"] = lt
                    
                query["body"]["query"] = range_query
                
            elif query_type == "bool":
                must = query_params.get("must", [])
                should = query_params.get("should", [])
                must_not = query_params.get("must_not", [])
                filter_clauses = query_params.get("filter", [])
                
                bool_query = {"bool": {}}
                if must:
                    bool_query["bool"]["must"] = must
                if should:
                    bool_query["bool"]["should"] = should
                if must_not:
                    bool_query["bool"]["must_not"] = must_not
                if filter_clauses:
                    bool_query["bool"]["filter"] = filter_clauses
                    
                query["body"]["query"] = bool_query
                
            elif query_type == "multi_match":
                fields = query_params.get("fields", ["content", "title"])
                value = query_params.get("value", "")
                query["body"]["query"] = {
                    "multi_match": {
                        "query": value,
                        "fields": fields,
                        "type": query_params.get("type", "best_fields"),
                        "fuzziness": query_params.get("fuzziness", "AUTO")
                    }
                }
                
            elif query_type == "wildcard":
                field = query_params.get("field", "content")
                value = query_params.get("value", "*")
                query["body"]["query"] = {
                    "wildcard": {
                        field: {
                            "value": value,
                            "case_insensitive": query_params.get("case_insensitive", True)
                        }
                    }
                }
                
            elif query_type == "regexp":
                field = query_params.get("field", "content")
                value = query_params.get("value", ".*")
                query["body"]["query"] = {
                    "regexp": {
                        field: {
                            "value": value,
                            "case_insensitive": query_params.get("case_insensitive", True)
                        }
                    }
                }
            
            # Add sorting if specified
            if query_params.get("sort"):
                query["body"]["sort"] = query_params["sort"]
            
            # Add aggregation if specified
            if query_params.get("aggs"):
                query["body"]["aggs"] = query_params["aggs"]
            
            # Add highlight if specified
            if query_params.get("highlight"):
                query["body"]["highlight"] = query_params["highlight"]
            
            return {
                "query_type": query_type,
                "index_name": index_name,
                "generated_query": query,
                "description": self._get_query_description(query_type, query_params)
            }
            
        except Exception as e:
            logger.error(f"Error generating query: {e}")
            return {
                "query_type": query_type,
                "index_name": index_name,
                "error": str(e)
            }
    
    def _get_query_description(self, query_type: str, query_params: Dict[str, Any]) -> str:
        """Get human-readable description of the query"""
        descriptions = {
            "match_all": "Returns all documents in the index",
            "match": f"Matches documents where '{query_params.get('field', 'content')}' contains '{query_params.get('value', '')}'",
            "term": f"Matches documents where '{query_params.get('field', 'status')}' exactly equals '{query_params.get('value', '')}'",
            "range": f"Matches documents where '{query_params.get('field', 'timestamp')}' is within specified range",
            "bool": "Combines multiple query clauses using boolean logic",
            "multi_match": f"Matches documents across multiple fields: {query_params.get('fields', [])}",
            "wildcard": f"Matches documents using wildcard pattern in '{query_params.get('field', 'content')}'",
            "regexp": f"Matches documents using regular expression in '{query_params.get('field', 'content')}'"
        }
        return descriptions.get(query_type, "Custom query")
    
    def execute_query(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a query against OpenSearch
        
        Args:
            query: Query dictionary containing index and body
            
        Returns:
            Dictionary containing query results
        """
        try:
            response = self.client.search(
                index=query["index"],
                body=query["body"]
            )
            
            hits = response.get("hits", {})
            total = hits.get("total", {})
            
            results = []
            for hit in hits.get("hits", []):
                result = {
                    "id": hit.get("_id"),
                    "score": hit.get("_score", 0),
                    "source": hit.get("_source", {}),
                    "highlight": hit.get("highlight", {})
                }
                results.append(result)
            
            # Extract aggregations if present
            aggs = response.get("aggregations", {})
            
            return {
                "total_results": total.get("value", 0) if isinstance(total, dict) else total,
                "returned_results": len(results),
                "max_score": hits.get("max_score", 0),
                "took": response.get("took", 0),
                "timed_out": response.get("timed_out", False),
                "results": results,
                "aggregations": aggs
            }
            
        except NotFoundError as e:
            logger.warning(f"Index not found: {e}")
            return {
                "total_results": 0,
                "returned_results": 0,
                "max_score": 0,
                "results": [],
                "error": "Index not found"
            }
        except ESConnectionError as e:
            logger.error(f"OpenSearch connection error: {e}")
            return {
                "total_results": 0,
                "returned_results": 0,
                "max_score": 0,
                "results": [],
                "error": "OpenSearch connection failed"
            }
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return {
                "total_results": 0,
                "returned_results": 0,
                "max_score": 0,
                "results": [],
                "error": str(e)
            }


# Global OpenSearch client instance
opensearch_client = OpenSearchClient()

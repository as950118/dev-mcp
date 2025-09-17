"""
MariaDB client for reading schema and table information
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import pymysql
from pymysql.cursors import DictCursor
from config import MARIADB_CONFIG

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class MariaDBClient:
    """MariaDB client for reading schema and table information"""
    
    def __init__(self):
        """Initialize MariaDB client"""
        self.host = MARIADB_CONFIG.get("host", "172.10.50.30")
        self.port = MARIADB_CONFIG.get("port", 32006)
        self.user = MARIADB_CONFIG.get("user", "maestro")
        self.password = MARIADB_CONFIG.get("password", "okestro2018")
        self.database = MARIADB_CONFIG.get("database", "maestro")
        
        logger.info(f"Initialized MariaDBClient - Host: {self.host}:{self.port}, User: {self.user}")
    
    def _get_connection(self):
        """Get MariaDB connection"""
        try:
            connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                cursorclass=DictCursor,
                autocommit=True
            )
            return connection
        except Exception as e:
            logger.error(f"Failed to connect to MariaDB: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test MariaDB connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                connection.close()
                return result is not None
        except Exception as e:
            logger.error(f"MariaDB connection test failed: {e}")
            return False
    
    def get_schemas(self) -> Dict[str, Any]:
        """
        Get all schemas (databases) from MariaDB
        
        Returns:
            Dictionary containing schema information
        """
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                # Get all schemas except system schemas
                cursor.execute("""
                    SELECT 
                        SCHEMA_NAME as schema_name,
                        DEFAULT_CHARACTER_SET_NAME as charset,
                        DEFAULT_COLLATION_NAME as collation,
                        SQL_PATH as sql_path
                    FROM information_schema.SCHEMATA 
                    WHERE SCHEMA_NAME NOT IN ('information_schema', 'performance_schema', 'mysql', 'sys')
                    ORDER BY SCHEMA_NAME
                """)
                
                schemas = cursor.fetchall()
                connection.close()
                
                return {
                    "status": "success",
                    "total_schemas": len(schemas),
                    "schemas": schemas,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
        except Exception as e:
            logger.error(f"Error getting schemas: {e}")
            return {
                "status": "error",
                "error": str(e),
                "schemas": [],
                "total_schemas": 0
            }
    
    def get_tables(self, schema_name: str) -> Dict[str, Any]:
        """
        Get all tables from a specific schema
        
        Args:
            schema_name: Name of the schema
            
        Returns:
            Dictionary containing table information
        """
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                # Get table information
                cursor.execute("""
                    SELECT 
                        TABLE_NAME as table_name,
                        TABLE_TYPE as table_type,
                        ENGINE as engine,
                        TABLE_ROWS as table_rows,
                        AVG_ROW_LENGTH as avg_row_length,
                        DATA_LENGTH as data_length,
                        MAX_DATA_LENGTH as max_data_length,
                        INDEX_LENGTH as index_length,
                        DATA_FREE as data_free,
                        AUTO_INCREMENT as auto_increment,
                        CREATE_TIME as create_time,
                        UPDATE_TIME as update_time,
                        CHECK_TIME as check_time,
                        TABLE_COLLATION as table_collation,
                        CHECKSUM as checksum,
                        CREATE_OPTIONS as create_options,
                        TABLE_COMMENT as table_comment
                    FROM information_schema.TABLES 
                    WHERE TABLE_SCHEMA = %s
                    ORDER BY TABLE_NAME
                """, (schema_name,))
                
                tables = cursor.fetchall()
                connection.close()
                
                return {
                    "status": "success",
                    "schema_name": schema_name,
                    "total_tables": len(tables),
                    "tables": tables,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
        except Exception as e:
            logger.error(f"Error getting tables for schema '{schema_name}': {e}")
            return {
                "status": "error",
                "schema_name": schema_name,
                "error": str(e),
                "tables": [],
                "total_tables": 0
            }
    
    def get_table_columns(self, schema_name: str, table_name: str) -> Dict[str, Any]:
        """
        Get column information for a specific table
        
        Args:
            schema_name: Name of the schema
            table_name: Name of the table
            
        Returns:
            Dictionary containing column information
        """
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                # Get column information
                cursor.execute("""
                    SELECT 
                        COLUMN_NAME as column_name,
                        ORDINAL_POSITION as ordinal_position,
                        COLUMN_DEFAULT as column_default,
                        IS_NULLABLE as is_nullable,
                        DATA_TYPE as data_type,
                        CHARACTER_MAXIMUM_LENGTH as character_maximum_length,
                        CHARACTER_OCTET_LENGTH as character_octet_length,
                        NUMERIC_PRECISION as numeric_precision,
                        NUMERIC_SCALE as numeric_scale,
                        DATETIME_PRECISION as datetime_precision,
                        CHARACTER_SET_NAME as character_set_name,
                        COLLATION_NAME as collation_name,
                        COLUMN_TYPE as column_type,
                        COLUMN_KEY as column_key,
                        EXTRA as extra,
                        PRIVILEGES as privileges,
                        COLUMN_COMMENT as column_comment,
                        GENERATION_EXPRESSION as generation_expression
                    FROM information_schema.COLUMNS 
                    WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
                    ORDER BY ORDINAL_POSITION
                """, (schema_name, table_name))
                
                columns = cursor.fetchall()
                connection.close()
                
                return {
                    "status": "success",
                    "schema_name": schema_name,
                    "table_name": table_name,
                    "total_columns": len(columns),
                    "columns": columns,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
        except Exception as e:
            logger.error(f"Error getting columns for table '{schema_name}.{table_name}': {e}")
            return {
                "status": "error",
                "schema_name": schema_name,
                "table_name": table_name,
                "error": str(e),
                "columns": [],
                "total_columns": 0
            }
    
    def get_table_indexes(self, schema_name: str, table_name: str) -> Dict[str, Any]:
        """
        Get index information for a specific table
        
        Args:
            schema_name: Name of the schema
            table_name: Name of the table
            
        Returns:
            Dictionary containing index information
        """
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                # Get index information
                cursor.execute("""
                    SELECT 
                        INDEX_NAME as index_name,
                        COLUMN_NAME as column_name,
                        SEQ_IN_INDEX as seq_in_index,
                        NON_UNIQUE as non_unique,
                        INDEX_TYPE as index_type,
                        INDEX_COMMENT as index_comment
                    FROM information_schema.STATISTICS 
                    WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
                    ORDER BY INDEX_NAME, SEQ_IN_INDEX
                """, (schema_name, table_name))
                
                indexes = cursor.fetchall()
                connection.close()
                
                return {
                    "status": "success",
                    "schema_name": schema_name,
                    "table_name": table_name,
                    "total_indexes": len(indexes),
                    "indexes": indexes,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
        except Exception as e:
            logger.error(f"Error getting indexes for table '{schema_name}.{table_name}': {e}")
            return {
                "status": "error",
                "schema_name": schema_name,
                "table_name": table_name,
                "error": str(e),
                "indexes": [],
                "total_indexes": 0
            }
    
    def get_table_foreign_keys(self, schema_name: str, table_name: str) -> Dict[str, Any]:
        """
        Get foreign key information for a specific table
        
        Args:
            schema_name: Name of the schema
            table_name: Name of the table
            
        Returns:
            Dictionary containing foreign key information
        """
        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                # Get foreign key information
                cursor.execute("""
                    SELECT 
                        CONSTRAINT_NAME as constraint_name,
                        COLUMN_NAME as column_name,
                        REFERENCED_TABLE_SCHEMA as referenced_table_schema,
                        REFERENCED_TABLE_NAME as referenced_table_name,
                        REFERENCED_COLUMN_NAME as referenced_column_name,
                        UPDATE_RULE as update_rule,
                        DELETE_RULE as delete_rule
                    FROM information_schema.KEY_COLUMN_USAGE 
                    WHERE TABLE_SCHEMA = %s 
                    AND TABLE_NAME = %s 
                    AND REFERENCED_TABLE_NAME IS NOT NULL
                    ORDER BY CONSTRAINT_NAME, ORDINAL_POSITION
                """, (schema_name, table_name))
                
                foreign_keys = cursor.fetchall()
                connection.close()
                
                return {
                    "status": "success",
                    "schema_name": schema_name,
                    "table_name": table_name,
                    "total_foreign_keys": len(foreign_keys),
                    "foreign_keys": foreign_keys,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
        except Exception as e:
            logger.error(f"Error getting foreign keys for table '{schema_name}.{table_name}': {e}")
            return {
                "status": "error",
                "schema_name": schema_name,
                "table_name": table_name,
                "error": str(e),
                "foreign_keys": [],
                "total_foreign_keys": 0
            }
    
    def get_detailed_table_info(self, schema_name: str, table_name: str) -> Dict[str, Any]:
        """
        Get comprehensive table information including columns, indexes, and foreign keys
        
        Args:
            schema_name: Name of the schema
            table_name: Name of the table
            
        Returns:
            Dictionary containing comprehensive table information
        """
        try:
            # Get basic table info
            tables_result = self.get_tables(schema_name)
            if tables_result["status"] != "success":
                return tables_result
            
            # Find the specific table
            target_table = None
            for table in tables_result["tables"]:
                if table["table_name"] == table_name:
                    target_table = table
                    break
            
            if not target_table:
                return {
                    "status": "error",
                    "error": f"Table '{table_name}' not found in schema '{schema_name}'",
                    "schema_name": schema_name,
                    "table_name": table_name
                }
            
            # Get additional information
            columns_result = self.get_table_columns(schema_name, table_name)
            indexes_result = self.get_table_indexes(schema_name, table_name)
            foreign_keys_result = self.get_table_foreign_keys(schema_name, table_name)
            
            return {
                "status": "success",
                "schema_name": schema_name,
                "table_name": table_name,
                "table_info": target_table,
                "columns": columns_result.get("columns", []),
                "indexes": indexes_result.get("indexes", []),
                "foreign_keys": foreign_keys_result.get("foreign_keys", []),
                "summary": {
                    "total_columns": columns_result.get("total_columns", 0),
                    "total_indexes": indexes_result.get("total_indexes", 0),
                    "total_foreign_keys": foreign_keys_result.get("total_foreign_keys", 0)
                },
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
        except Exception as e:
            logger.error(f"Error getting detailed table info for '{schema_name}.{table_name}': {e}")
            return {
                "status": "error",
                "schema_name": schema_name,
                "table_name": table_name,
                "error": str(e)
            }


# Global MariaDB client instance
mariadb_client = MariaDBClient()

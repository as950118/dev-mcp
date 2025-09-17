"""
MariaDB 클라이언트 테스트
"""
import unittest
import os
import sys
from unittest.mock import patch, MagicMock

# 프로젝트 루트를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clients.mariadb_client import MariaDBClient


class TestMariaDBClient(unittest.TestCase):
    """MariaDB 클라이언트 테스트 클래스"""
    
    def setUp(self):
        """테스트 설정"""
        self.client = MariaDBClient()
    
    def test_client_initialization(self):
        """클라이언트 초기화 테스트"""
        self.assertIsNotNone(self.client)
        self.assertIsNotNone(self.client.host)
        self.assertIsNotNone(self.client.port)
        self.assertIsNotNone(self.client.user)
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_test_connection_success(self, mock_connect):
        """연결 테스트 성공 케이스"""
        # Mock 설정
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (1,)
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # 테스트 실행
        result = self.client.test_connection()
        
        # 검증
        self.assertTrue(result)
        mock_connect.assert_called_once()
        mock_cursor.execute.assert_called_once_with("SELECT 1")
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_test_connection_failure(self, mock_connect):
        """연결 테스트 실패 케이스"""
        # Mock 설정 - 예외 발생
        mock_connect.side_effect = Exception("Connection failed")
        
        # 테스트 실행
        result = self.client.test_connection()
        
        # 검증
        self.assertFalse(result)
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_get_schemas_success(self, mock_connect):
        """스키마 조회 성공 테스트"""
        # Mock 설정
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_schemas = [
            {
                'schema_name': 'test_db1',
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci',
                'sql_path': None
            },
            {
                'schema_name': 'test_db2',
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci',
                'sql_path': None
            }
        ]
        mock_cursor.fetchall.return_value = mock_schemas
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # 테스트 실행
        result = self.client.get_schemas()
        
        # 검증
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['total_schemas'], 2)
        self.assertEqual(len(result['schemas']), 2)
        self.assertEqual(result['schemas'][0]['schema_name'], 'test_db1')
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_get_schemas_failure(self, mock_connect):
        """스키마 조회 실패 테스트"""
        # Mock 설정 - 예외 발생
        mock_connect.side_effect = Exception("Database error")
        
        # 테스트 실행
        result = self.client.get_schemas()
        
        # 검증
        self.assertEqual(result['status'], 'error')
        self.assertEqual(result['total_schemas'], 0)
        self.assertEqual(len(result['schemas']), 0)
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_get_tables_success(self, mock_connect):
        """테이블 조회 성공 테스트"""
        # Mock 설정
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_tables = [
            {
                'table_name': 'users',
                'table_type': 'BASE TABLE',
                'engine': 'InnoDB',
                'table_rows': 100,
                'table_comment': 'User table'
            },
            {
                'table_name': 'orders',
                'table_type': 'BASE TABLE',
                'engine': 'InnoDB',
                'table_rows': 50,
                'table_comment': 'Order table'
            }
        ]
        mock_cursor.fetchall.return_value = mock_tables
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # 테스트 실행
        result = self.client.get_tables('test_db')
        
        # 검증
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['schema_name'], 'test_db')
        self.assertEqual(result['total_tables'], 2)
        self.assertEqual(len(result['tables']), 2)
        self.assertEqual(result['tables'][0]['table_name'], 'users')
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_get_table_columns_success(self, mock_connect):
        """테이블 컬럼 조회 성공 테스트"""
        # Mock 설정
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_columns = [
            {
                'column_name': 'id',
                'ordinal_position': 1,
                'data_type': 'int',
                'is_nullable': 'NO',
                'column_key': 'PRI',
                'extra': 'auto_increment'
            },
            {
                'column_name': 'name',
                'ordinal_position': 2,
                'data_type': 'varchar',
                'character_maximum_length': 255,
                'is_nullable': 'YES',
                'column_key': '',
                'extra': ''
            }
        ]
        mock_cursor.fetchall.return_value = mock_columns
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # 테스트 실행
        result = self.client.get_table_columns('test_db', 'users')
        
        # 검증
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['schema_name'], 'test_db')
        self.assertEqual(result['table_name'], 'users')
        self.assertEqual(result['total_columns'], 2)
        self.assertEqual(len(result['columns']), 2)
        self.assertEqual(result['columns'][0]['column_name'], 'id')
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_get_table_indexes_success(self, mock_connect):
        """테이블 인덱스 조회 성공 테스트"""
        # Mock 설정
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_indexes = [
            {
                'index_name': 'PRIMARY',
                'column_name': 'id',
                'seq_in_index': 1,
                'non_unique': 0,
                'index_type': 'BTREE'
            },
            {
                'index_name': 'idx_name',
                'column_name': 'name',
                'seq_in_index': 1,
                'non_unique': 1,
                'index_type': 'BTREE'
            }
        ]
        mock_cursor.fetchall.return_value = mock_indexes
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # 테스트 실행
        result = self.client.get_table_indexes('test_db', 'users')
        
        # 검증
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['schema_name'], 'test_db')
        self.assertEqual(result['table_name'], 'users')
        self.assertEqual(result['total_indexes'], 2)
        self.assertEqual(len(result['indexes']), 2)
        self.assertEqual(result['indexes'][0]['index_name'], 'PRIMARY')
    
    @patch('clients.mariadb_client.pymysql.connect')
    def test_get_table_foreign_keys_success(self, mock_connect):
        """테이블 외래키 조회 성공 테스트"""
        # Mock 설정
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_foreign_keys = [
            {
                'constraint_name': 'fk_user_id',
                'column_name': 'user_id',
                'referenced_table_schema': 'test_db',
                'referenced_table_name': 'users',
                'referenced_column_name': 'id',
                'update_rule': 'RESTRICT',
                'delete_rule': 'RESTRICT'
            }
        ]
        mock_cursor.fetchall.return_value = mock_foreign_keys
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # 테스트 실행
        result = self.client.get_table_foreign_keys('test_db', 'orders')
        
        # 검증
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['schema_name'], 'test_db')
        self.assertEqual(result['table_name'], 'orders')
        self.assertEqual(result['total_foreign_keys'], 1)
        self.assertEqual(len(result['foreign_keys']), 1)
        self.assertEqual(result['foreign_keys'][0]['constraint_name'], 'fk_user_id')
    
    @patch('clients.mariadb_client.MariaDBClient.get_tables')
    @patch('clients.mariadb_client.MariaDBClient.get_table_columns')
    @patch('clients.mariadb_client.MariaDBClient.get_table_indexes')
    @patch('clients.mariadb_client.MariaDBClient.get_table_foreign_keys')
    def test_get_detailed_table_info_success(self, mock_fk, mock_idx, mock_col, mock_tables):
        """상세 테이블 정보 조회 성공 테스트"""
        # Mock 설정
        mock_tables.return_value = {
            'status': 'success',
            'tables': [{'table_name': 'users', 'engine': 'InnoDB'}]
        }
        mock_col.return_value = {
            'status': 'success',
            'columns': [{'column_name': 'id', 'data_type': 'int'}],
            'total_columns': 1
        }
        mock_idx.return_value = {
            'status': 'success',
            'indexes': [{'index_name': 'PRIMARY'}],
            'total_indexes': 1
        }
        mock_fk.return_value = {
            'status': 'success',
            'foreign_keys': [],
            'total_foreign_keys': 0
        }
        
        # 테스트 실행
        result = self.client.get_detailed_table_info('test_db', 'users')
        
        # 검증
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['schema_name'], 'test_db')
        self.assertEqual(result['table_name'], 'users')
        self.assertIn('table_info', result)
        self.assertIn('columns', result)
        self.assertIn('indexes', result)
        self.assertIn('foreign_keys', result)
        self.assertIn('summary', result)


if __name__ == '__main__':
    unittest.main()

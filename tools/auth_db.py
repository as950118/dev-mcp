"""
사용자 인증 및 감사(Audit) 로그 관리를 위한 SQLite 데이터베이스 모듈
"""
import sqlite3
import os
import logging
from datetime import datetime, timedelta
import json
from typing import Dict, Any, List, Optional
from config import AUTH_DB_PATH

logger = logging.getLogger("AuthDB")
logger.setLevel(logging.INFO)

def get_db_connection() -> sqlite3.Connection:
    """SQLite 데이터베이스 연결 반환"""
    # 데이터베이스 폴더 확인 및 생성
    db_dir = os.path.dirname(AUTH_DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
        
    conn = sqlite3.connect(AUTH_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_auth_db():
    """인증 관련 테이블 초기화"""
    logger.info(f"인증 데이터베이스 초기화 중: {AUTH_DB_PATH}")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. 사용자 테이블
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        salt TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'user',
        created_at TEXT NOT NULL
    )
    """)
    
    # 2. 로그인 기록 테이블
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS login_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        session_id TEXT,
        ip_address TEXT,
        login_time TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)
    
    # 3. 감사 로그 테이블
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        action TEXT NOT NULL,
        tool_name TEXT,
        arguments TEXT,
        timestamp TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)
    
    # 4. 활성 세션 테이블
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS active_sessions (
        session_id TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        login_time TEXT NOT NULL,
        expires_at TEXT NOT NULL
    )
    """)
    
    # 기본 관리자 계정 생성 (최초 실행 시에만)
    try:
        # 패스워드는 'admin123'으로 설정 (기본값)
        # 실제 운영시에는 register_user 툴이나 다른 방식으로 변경 권장
        # 여기서는 기본 해시와 솔트를 임시로 저장하며, 초기 설치 가이드 제공
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            logger.info("최초 실행: 기본 사용자 정보 없음. 사용자 등록 대기 상태.")
    except Exception as e:
        logger.error(f"기본 계정 상태 확인 중 오류: {e}")
        
    conn.commit()
    conn.close()
    logger.info("인증 데이터베이스 초기화 완료!")

# ==========================================
# 사용자 관련 함수
# ==========================================

def add_user(username: str, password_hash: str, salt: str, role: str = 'user') -> bool:
    """신규 사용자 등록"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, salt, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (username, password_hash, salt, role, datetime.now().isoformat())
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        logger.warning(f"사용자 등록 실패: 이미 존재하는 사용자명 ({username})")
        return False
    finally:
        conn.close()

def get_user(username: str) -> Optional[Dict[str, Any]]:
    """사용자 조회"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

# ==========================================
# 로그인 및 세션 관련 함수
# ==========================================

def record_login(username: str, session_id: Optional[str], ip_address: Optional[str], status: str):
    """로그인 시도 기록"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO login_history (username, session_id, ip_address, login_time, status) VALUES (?, ?, ?, ?, ?)",
            (username, session_id, ip_address, datetime.now().isoformat(), status)
        )
        conn.commit()
    except Exception as e:
        logger.error(f"로그인 기록 중 오류: {e}")
    finally:
        conn.close()

def create_session(session_id: str, username: str, expires_at: datetime):
    """활성 세션 등록"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 기존 세션 정보 삭제 (중복 방지)
        cursor.execute("DELETE FROM active_sessions WHERE session_id = ?", (session_id,))
        cursor.execute(
            "INSERT INTO active_sessions (session_id, username, login_time, expires_at) VALUES (?, ?, ?, ?)",
            (session_id, username, datetime.now().isoformat(), expires_at.isoformat())
        )
        conn.commit()
    except Exception as e:
        logger.error(f"세션 등록 중 오류: {e}")
    finally:
        conn.close()

def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    """세션 조회"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM active_sessions WHERE session_id = ?", (session_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        session_data = dict(row)
        # 만료 여부 확인
        expires_at = datetime.fromisoformat(session_data["expires_at"])
        if expires_at < datetime.now():
            delete_session(session_id)
            return None
        return session_data
    return None

def delete_session(session_id: str):
    """세션 삭제 (로그아웃)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM active_sessions WHERE session_id = ?", (session_id,))
        conn.commit()
    except Exception as e:
        logger.error(f"세션 삭제 중 오류: {e}")
    finally:
        conn.close()

def clean_expired_sessions():
    """만료된 세션 자동 정리"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        now_str = datetime.now().isoformat()
        cursor.execute("DELETE FROM active_sessions WHERE expires_at < ?", (now_str,))
        conn.commit()
    except Exception as e:
        logger.error(f"만료 세션 정리 중 오류: {e}")
    finally:
        conn.close()

# ==========================================
# 감사 로그(Audit) 및 통계 관련 함수
# ==========================================

def record_audit(username: str, action: str, tool_name: Optional[str], arguments: Optional[Dict[str, Any]], status: str):
    """작업 수행 감사 로그 기록"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        args_json = json.dumps(arguments, ensure_ascii=False) if arguments else None
        cursor.execute(
            "INSERT INTO audit_logs (username, action, tool_name, arguments, timestamp, status) VALUES (?, ?, ?, ?, ?, ?)",
            (username, action, tool_name, args_json, datetime.now().isoformat(), status)
        )
        conn.commit()
    except Exception as e:
        logger.error(f"감사 로그 기록 중 오류: {e}")
    finally:
        conn.close()

def get_login_history_records(limit: int = 100) -> List[Dict[str, Any]]:
    """로그인 내역 전체 조회"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM login_history ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_audit_records(limit: int = 100) -> List[Dict[str, Any]]:
    """감사 로그 전체 조회"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

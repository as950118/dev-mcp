"""
비밀번호 해싱 및 JWT 생성/검증 등 보안 유틸리티 함수들을 정의한 모듈
"""
import hmac
import hashlib
import base64
import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional, Tuple
from config import JWT_CONFIG
from tools.auth_db import get_user, get_session

# ==========================================
# 비밀번호 보안 처리 함수 (PBKDF2-HMAC-SHA256)
# ==========================================

def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """
    비밀번호 해싱 처리
    salt가 제공되지 않으면 새로운 무작위 salt를 생성함.
    반환값: (해시_16진수_문자열, 솔트_16진수_문자열)
    """
    if salt is None:
        salt_bytes = secrets.token_bytes(16)
        salt = salt_bytes.hex()
    else:
        salt_bytes = bytes.fromhex(salt)
        
    pwd_bytes = password.encode('utf-8')
    
    # 100,000번 반복 PBKDF2 해싱 수행
    hash_bytes = hashlib.pbkdf2_hmac(
        'sha256',
        pwd_bytes,
        salt_bytes,
        100000
    )
    
    return hash_bytes.hex(), salt

def verify_password(password: str, hashed: str, salt: str) -> bool:
    """비밀번호 검증"""
    new_hashed, _ = hash_password(password, salt)
    return hmac.compare_digest(new_hashed, hashed)

# ==========================================
# Base64URL 인코딩 및 디코딩 유틸리티
# ==========================================

def base64url_encode(payload_bytes: bytes) -> str:
    """Base64URL 인코딩 (Padding '=' 제거 및 '+', '/' 변환)"""
    encoded = base64.urlsafe_b64encode(payload_bytes)
    return encoded.decode('utf-8').rstrip('=')

def base64url_decode(payload_str: str) -> bytes:
    """Base64URL 디코딩 (필요한 패딩 복원)"""
    rem = len(payload_str) % 4
    if rem > 0:
        payload_str += '=' * (4 - rem)
    return base64.urlsafe_b64decode(payload_str.encode('utf-8'))

# ==========================================
# 무의존성 JWT 생성 및 검증
# ==========================================

def generate_jwt(username: str, role: str = "user", expires_in_days: int = 1, permanent: bool = False) -> str:
    """
    JWT 토큰 생성
    - permanent=True 이면 만료 시간이 매우 긴 반영구 토큰을 발행
    """
    header = {"alg": "HS256", "typ": "JWT"}
    header_json = json.dumps(header, separators=(',', ':')).encode('utf-8')
    header_b64 = base64url_encode(header_json)
    
    now = datetime.now(timezone.utc)
    if permanent:
        # 100년 만료 기한 설정 (반영구)
        expiry = now + timedelta(days=36500)
    else:
        expiry = now + timedelta(days=expires_in_days)
        
    payload = {
        "sub": username,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(expiry.timestamp()),
        "iss": "satc-mcp-server"
    }
    payload_json = json.dumps(payload, separators=(',', ':')).encode('utf-8')
    payload_b64 = base64url_encode(payload_json)
    
    # 서명 생성
    signing_input = f"{header_b64}.{payload_b64}".encode('utf-8')
    secret = JWT_CONFIG["secret_key"].encode('utf-8')
    
    signature = hmac.new(secret, signing_input, hashlib.sha256).digest()
    signature_b64 = base64url_encode(signature)
    
    return f"{header_b64}.{payload_b64}.{signature_b64}"

def verify_jwt(token: str) -> Optional[Dict[str, Any]]:
    """
    JWT 토큰 검증
    서명이 일치하고 만료 시간이 남아있으면 디코딩된 페이로드를 반환하고,
    그렇지 않으면 None을 반환함
    """
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None
            
        header_b64, payload_b64, signature_b64 = parts
        
        # 1. 서명 일치 여부 검증
        signing_input = f"{header_b64}.{payload_b64}".encode('utf-8')
        secret = JWT_CONFIG["secret_key"].encode('utf-8')
        expected_sig = hmac.new(secret, signing_input, hashlib.sha256).digest()
        expected_sig_b64 = base64url_encode(expected_sig)
        
        if not hmac.compare_digest(signature_b64, expected_sig_b64):
            return None
            
        # 2. 페이로드 디코딩 및 만료 시간 확인
        payload_bytes = base64url_decode(payload_b64)
        payload = json.loads(payload_bytes.decode('utf-8'))
        
        exp = payload.get("exp")
        if exp is None:
            return None
            
        now_ts = int(datetime.now(timezone.utc).timestamp())
        if now_ts > exp:
            return None # 토큰 만료됨
            
        return payload
        
    except Exception:
        return None

# ==========================================
# 종합 인증 판단 함수
# ==========================================

def authenticate_session_or_token(session_id: Optional[str], token: Optional[str]) -> Tuple[bool, Optional[Dict[str, Any]]]:
    """
    세션 ID 또는 JWT 토큰을 기반으로 인증 상태 검증
    반환값: (인증성공여부, 사용자정보 딕셔너리)
    """
    # 1. JWT 토큰 검증 우선
    if token:
        payload = verify_jwt(token)
        if payload:
            return True, {
                "username": payload["sub"],
                "role": payload.get("role", "user"),
                "auth_method": "token"
            }
            
    # 2. 세션 ID 검증
    if session_id:
        session_info = get_session(session_id)
        if session_info:
            user_data = get_user(session_info["username"])
            if user_data:
                return True, {
                    "username": user_data["username"],
                    "role": user_data["role"],
                    "auth_method": "session"
                }
                
    return False, None

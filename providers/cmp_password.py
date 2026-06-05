"""CMP(bzcm_password) 평문 비밀번호 검증 — IAM PasswordServiceImpl 과 동일 규칙."""
from __future__ import annotations

import base64
import hashlib
import json
from typing import Any

PBKDF2_ALGORITHM = "PBKDF2WithHmacSHA256"


def _hash_pbkdf2_sha256(plain_password: str, salt_b64: str, iteration: int) -> str:
    salt = base64.b64decode(salt_b64)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        plain_password.encode("utf-8"),
        salt,
        iteration,
        dklen=32,
    )
    return base64.b64encode(digest).decode("ascii")


def _hash_sha3_256_with_salt(plain_password: str, salt: str) -> str:
    data = (plain_password + salt).encode("utf-8")
    digest = hashlib.sha3_256(data).digest()
    return base64.b64encode(digest).decode("ascii")


def _parse_credential_data(raw: Any) -> dict[str, Any] | None:
    if raw is None:
        return None
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, (bytes, bytearray)):
        raw = raw.decode("utf-8")
    if isinstance(raw, str):
        text = raw.strip()
        if not text:
            return None
        return json.loads(text)
    return None


def verify_cmp_password(
    plain_password: str,
    stored_hash: str,
    credential_data: Any,
) -> bool:
    """평문 비밀번호가 DB hashed_password 와 일치하는지 검증."""
    if not plain_password or not stored_hash:
        return False

    cred = _parse_credential_data(credential_data)
    if not cred:
        return False

    algorithm = (cred.get("algorithm") or "").strip()
    salt = cred.get("salt")
    if not salt:
        return False

    if algorithm == PBKDF2_ALGORITHM:
        try:
            iteration = int(cred.get("iteration") or 0)
        except (TypeError, ValueError):
            return False
        if iteration <= 0:
            return False
        computed = _hash_pbkdf2_sha256(plain_password, str(salt), iteration)
        return computed == stored_hash

    # 구형 SHA3-256 (plain + salt)
    computed = _hash_sha3_256_with_salt(plain_password, str(salt))
    return computed == stored_hash

def hash_cmp_password(plain_password: str) -> tuple[str, str]:
    """
    새로운 비밀번호를 해싱하고, DB에 저장할 (hashed_password, credential_data_json) 튜플을 반환합니다.
    """
    import os
    # Generate a random 32-byte salt and base64 encode it
    salt_bytes = os.urandom(32)
    salt_b64 = base64.b64encode(salt_bytes).decode('ascii')
    iteration = 200000
    
    hashed = _hash_pbkdf2_sha256(plain_password, salt_b64, iteration)
    
    cred_data = {
        "salt": salt_b64,
        "algorithm": PBKDF2_ALGORITHM,
        "iteration": iteration,
        "params": None
    }
    
    return hashed, json.dumps(cred_data)

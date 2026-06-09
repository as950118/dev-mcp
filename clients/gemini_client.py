"""
Gemini API 클라이언트 — 감사 로그 에러 원인 분석용.

사용량은 사내 팀 단위라 무료 티어로 충분하며, 동일 (tool_name, args_json,
error_message) 조합은 TinyDB 캐시에 저장해 재호출 시 토큰을 소비하지 않는다.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from tinydb import Query, TinyDB

logger = logging.getLogger("GeminiClient")

_DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / ".data" / "db.json"
_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{_MODEL}:generateContent"
)
_CACHE_TABLE = "error_analysis_cache"
_TIMEOUT = 30


def _cache_key(tool_name: str, args_json: str, error_message: str) -> str:
    raw = f"{tool_name}\n{args_json}\n{error_message}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _build_prompt(log: Dict[str, Any]) -> str:
    pretty_args = log.get("args_json") or "{}"
    try:
        pretty_args = json.dumps(json.loads(pretty_args), ensure_ascii=False, indent=2)
    except Exception:
        pass
    return (
        "아래는 MCP 서버에서 실행된 도구 호출의 감사 로그 한 건입니다.\n"
        "에러가 발생한 원인을 추정하고, 재현 조건과 해결 힌트를 한국어로 제시하세요.\n"
        "코드 베이스 전체를 모를 수 있으니, 일반적인 원인을 함께 나열해도 좋습니다.\n"
        "분량은 6~10줄, 마크다운 가능, 헤더 사용은 자제하세요.\n\n"
        f"- tool_name: {log.get('tool_name')}\n"
        f"- status: {log.get('status')}\n"
        f"- duration_ms: {log.get('duration_ms')}\n"
        f"- called_at: {log.get('called_at')}\n"
        f"- user_id: {log.get('user_id')}\n"
        f"- error_message:\n{log.get('error_message') or '(없음)'}\n"
        f"- args:\n{pretty_args}\n"
    )


def _call_gemini(api_key: str, prompt: str) -> str:
    url = f"{_ENDPOINT}?key={api_key}"
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    resp = requests.post(url, json=payload, timeout=_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini 응답에 candidates가 없습니다: {data}")
    parts = ((candidates[0].get("content") or {}).get("parts")) or []
    text = "".join(p.get("text", "") for p in parts).strip()
    if not text:
        raise RuntimeError(f"Gemini 응답이 비어 있습니다: {data}")
    return text


def analyze_error_log(log: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    """에러 로그 한 건의 원인 분석. 같은 입력은 TinyDB 캐시에서 반환."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"status": "error", "message": "GEMINI_API_KEY가 설정되지 않았습니다."}

    key = _cache_key(
        log.get("tool_name") or "",
        log.get("args_json") or "",
        log.get("error_message") or "",
    )

    db = TinyDB(db_path or _DEFAULT_DB_PATH)
    cache = db.table(_CACHE_TABLE)
    cached = cache.get(Query().key == key)
    if cached:
        return {"status": "success", "analysis": cached["analysis"], "cached": True}

    try:
        analysis = _call_gemini(api_key, _build_prompt(log))
    except requests.HTTPError as e:
        resp = e.response
        body = resp.text if resp is not None else ""
        status = resp.status_code if resp is not None else "?"
        logger.error(f"Gemini 호출 실패: HTTP {status} body={body[:300]}")
        # Google API 에러 응답에서 사람이 읽을 수 있는 메시지 추출
        detail = body[:200]
        try:
            err = json.loads(body).get("error") or {}
            detail = err.get("message") or detail
        except Exception:
            pass
        return {"status": "error", "message": f"Gemini HTTP {status}: {detail}"}
    except Exception as e:
        logger.error(f"Gemini 호출 실패: {e}")
        return {"status": "error", "message": str(e)}

    cache.insert({"key": key, "analysis": analysis})
    return {"status": "success", "analysis": analysis, "cached": False}

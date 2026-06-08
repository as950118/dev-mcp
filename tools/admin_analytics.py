"""
관리자 대시보드 및 일별 사용 통계 집계
"""
from collections import Counter
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from tools.auth_db import (
    get_active_user_count,
    get_audit_records_for_analytics,
    get_daily_usage_stats,
    get_registered_user_count,
    upsert_daily_usage_stats,
)
from tools.atlassian_urls import enrich_references


def _date_key(timestamp: str) -> str:
    return timestamp[:10]


def _is_success(status: str) -> bool:
    return status == "success"


def _count_atlassian_refs(record: Dict[str, Any]) -> int:
    summary = record.get("result_summary") or {}
    if not isinstance(summary, dict):
        return 0
    refs = summary.get("references") or []
    return sum(
        1 for ref in refs
        if isinstance(ref, dict) and "atlassian" in ref.get("source", "")
    )


def aggregate_daily_stats_for_date(date: str) -> Dict[str, Any]:
    """특정 날짜의 사용 통계 집계 및 캐시 저장"""
    records = get_audit_records_for_analytics(start_date=date, end_date=date)
    tool_counter: Counter = Counter()
    user_counter: Counter = Counter()
    jira_calls = 0
    confluence_calls = 0
    atlassian_refs = 0
    success_count = 0
    failure_count = 0

    for record in records:
        username = record.get("username") or "unknown"
        user_counter[username] += 1
        tool_name = record.get("tool_name") or record.get("action") or "unknown"
        tool_counter[tool_name] += 1

        if tool_name and tool_name.startswith("jira_"):
            jira_calls += 1
        if tool_name and tool_name.startswith("confluence_"):
            confluence_calls += 1

        atlassian_refs += _count_atlassian_refs(record)
        if _is_success(record.get("status", "")):
            success_count += 1
        else:
            failure_count += 1

    stats = {
        "date": date,
        "total_calls": len(records),
        "unique_users": len(user_counter),
        "success_count": success_count,
        "failure_count": failure_count,
        "jira_calls": jira_calls,
        "confluence_calls": confluence_calls,
        "atlassian_refs": atlassian_refs,
        "top_tools": [{"tool": k, "count": v} for k, v in tool_counter.most_common(5)],
        "top_users": [{"username": k, "count": v} for k, v in user_counter.most_common(5)],
        "aggregated_at": datetime.now().isoformat(),
    }
    upsert_daily_usage_stats(stats)
    return stats


def refresh_daily_stats(start_date: str, end_date: str) -> List[Dict[str, Any]]:
    """기간 내 모든 날짜의 일별 통계 재집계"""
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    results = []
    current = start
    while current <= end:
        date_str = current.strftime("%Y-%m-%d")
        results.append(aggregate_daily_stats_for_date(date_str))
        current += timedelta(days=1)
    return results


def get_daily_stats(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    refresh: bool = False,
) -> List[Dict[str, Any]]:
    """일별 통계 조회 (필요 시 재집계)"""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")

    if refresh:
        return refresh_daily_stats(start_date, end_date)

    cached = get_daily_usage_stats(start_date=start_date, end_date=end_date)
    cached_dates = {row["date"] for row in cached}

    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    current = start
    while current <= end:
        date_str = current.strftime("%Y-%m-%d")
        if date_str not in cached_dates:
            aggregate_daily_stats_for_date(date_str)
        current += timedelta(days=1)

    return get_daily_usage_stats(start_date=start_date, end_date=end_date)


def get_dashboard_overview(days: int = 30) -> Dict[str, Any]:
    """관리자 대시보드 요약 데이터"""
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=days - 1)).strftime("%Y-%m-%d")
    daily_stats = get_daily_stats(start_date=start_date, end_date=end_date)
    records = get_audit_records_for_analytics(start_date=start_date, end_date=end_date)

    tool_counter: Counter = Counter()
    user_counter: Counter = Counter()
    atlassian_doc_counter: Counter = Counter()
    recent_activity = []

    for record in records:
        tool_name = record.get("tool_name") or record.get("action")
        if tool_name:
            tool_counter[tool_name] += 1
        user_counter[record.get("username", "unknown")] += 1

        summary = record.get("result_summary") or {}
        refs = summary.get("references", []) if isinstance(summary, dict) else []
        for ref in enrich_references(refs):
            if "atlassian" in ref.get("source", ""):
                label = ref.get("link_label") or ref.get("title") or ref.get("key") or ref.get("id")
                atlassian_doc_counter[label] += 1

    for record in reversed(records[-20:]):
        summary = record.get("result_summary") or {}
        refs = summary.get("references", []) if isinstance(summary, dict) else []
        recent_activity.append({
            "timestamp": record.get("timestamp"),
            "username": record.get("username"),
            "tool_name": record.get("tool_name"),
            "action": record.get("action"),
            "status": record.get("status"),
            "referenced_documents": enrich_references(refs),
        })

    totals = {
        "total_calls": sum(d.get("total_calls", 0) for d in daily_stats),
        "unique_users": len(user_counter),
        "success_count": sum(d.get("success_count", 0) for d in daily_stats),
        "failure_count": sum(d.get("failure_count", 0) for d in daily_stats),
        "jira_calls": sum(d.get("jira_calls", 0) for d in daily_stats),
        "confluence_calls": sum(d.get("confluence_calls", 0) for d in daily_stats),
        "atlassian_refs": sum(d.get("atlassian_refs", 0) for d in daily_stats),
    }

    return {
        "period": {"start_date": start_date, "end_date": end_date, "days": days},
        "totals": totals,
        "active_sessions": get_active_user_count(),
        "registered_users": get_registered_user_count(),
        "daily_stats": daily_stats,
        "top_tools": [{"tool": k, "count": v} for k, v in tool_counter.most_common(10)],
        "top_users": [{"username": k, "count": v} for k, v in user_counter.most_common(10)],
        "top_atlassian_documents": [
            {"document": k, "access_count": v} for k, v in atlassian_doc_counter.most_common(10)
        ],
        "recent_activity": recent_activity,
        "generated_at": datetime.now().isoformat(),
    }


def build_atlassian_report_rows(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 500,
) -> List[Dict[str, Any]]:
    """Confluence/Jira 참조가 포함된 사용 내역 행 생성"""
    records = get_audit_records_for_analytics(start_date=start_date, end_date=end_date)
    rows: List[Dict[str, Any]] = []

    for record in records:
        summary = record.get("result_summary") or {}
        refs = summary.get("references", []) if isinstance(summary, dict) else []
        enriched = enrich_references(refs)
        atlassian_refs = [r for r in enriched if "atlassian" in r.get("source", "")]

        if not atlassian_refs and not (
            (record.get("tool_name") or "").startswith("jira_")
            or (record.get("tool_name") or "").startswith("confluence_")
        ):
            continue

        rows.append({
            "timestamp": record.get("timestamp"),
            "username": record.get("username"),
            "tool_name": record.get("tool_name"),
            "action": record.get("action"),
            "parameters": record.get("arguments"),
            "status": record.get("status"),
            "atlassian_references": atlassian_refs or enriched,
        })
        if len(rows) >= limit:
            break

    return list(reversed(rows))


def _record_to_usage_row(record: Dict[str, Any]) -> Dict[str, Any]:
    summary = record.get("result_summary") or {}
    refs = summary.get("references", []) if isinstance(summary, dict) else []
    return {
        "id": record.get("id"),
        "timestamp": record.get("timestamp"),
        "username": record.get("username"),
        "session_id": record.get("session_id"),
        "action": record.get("action"),
        "tool_name": record.get("tool_name"),
        "parameters": record.get("arguments"),
        "referenced_documents": enrich_references(refs),
        "status": record.get("status"),
    }


def _default_period(start_date: Optional[str], end_date: Optional[str]) -> tuple[str, str]:
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    return start_date, end_date


def search_usage_by_user(
    username: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> Dict[str, Any]:
    from tools.auth_db import search_audit_records, count_audit_records

    start_date, end_date = _default_period(start_date, end_date)
    records = search_audit_records(
        username=username,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    total = count_audit_records(username=username, start_date=start_date, end_date=end_date)
    tool_counter = Counter(r.get("tool_name") or "unknown" for r in records)

    return {
        "search_type": "user",
        "query": {"username": username},
        "period": {"start_date": start_date, "end_date": end_date},
        "total_records": total,
        "returned_records": len(records),
        "offset": offset,
        "limit": limit,
        "summary": {
            "top_tools": [{"tool": k, "count": v} for k, v in tool_counter.most_common(5)],
        },
        "records": [_record_to_usage_row(r) for r in records],
    }


def search_usage_by_tool(
    tool_name: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> Dict[str, Any]:
    from tools.auth_db import search_audit_records, count_audit_records

    start_date, end_date = _default_period(start_date, end_date)
    records = search_audit_records(
        tool_name=tool_name,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    total = count_audit_records(tool_name=tool_name, start_date=start_date, end_date=end_date)
    user_counter = Counter(r.get("username") or "unknown" for r in records)

    return {
        "search_type": "tool",
        "query": {"tool_name": tool_name},
        "period": {"start_date": start_date, "end_date": end_date},
        "total_records": total,
        "returned_records": len(records),
        "offset": offset,
        "limit": limit,
        "summary": {
            "top_users": [{"username": k, "count": v} for k, v in user_counter.most_common(5)],
        },
        "records": [_record_to_usage_row(r) for r in records],
    }


def search_usage_by_document(
    document_query: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> Dict[str, Any]:
    from tools.auth_db import search_audit_records, count_audit_records

    start_date, end_date = _default_period(start_date, end_date)
    records = search_audit_records(
        document_query=document_query,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    total = count_audit_records(
        document_query=document_query,
        start_date=start_date,
        end_date=end_date,
    )
    user_counter = Counter(r.get("username") or "unknown" for r in records)
    tool_counter = Counter(r.get("tool_name") or "unknown" for r in records)

    return {
        "search_type": "document",
        "query": {"document_query": document_query},
        "period": {"start_date": start_date, "end_date": end_date},
        "total_records": total,
        "returned_records": len(records),
        "offset": offset,
        "limit": limit,
        "summary": {
            "top_users": [{"username": k, "count": v} for k, v in user_counter.most_common(5)],
            "top_tools": [{"tool": k, "count": v} for k, v in tool_counter.most_common(5)],
        },
        "records": [_record_to_usage_row(r) for r in records],
    }


def get_usage_filter_options(limit: int = 100) -> Dict[str, Any]:
    from tools.auth_db import get_distinct_usernames, get_distinct_tool_names, get_audit_records_for_analytics

    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
    records = get_audit_records_for_analytics(start_date=start_date, end_date=end_date)

    doc_counter: Counter = Counter()
    for record in records:
        summary = record.get("result_summary") or {}
        refs = summary.get("references", []) if isinstance(summary, dict) else []
        for ref in enrich_references(refs):
            label = (
                ref.get("link_label")
                or ref.get("title")
                or ref.get("filename")
                or ref.get("key")
                or ref.get("document_id")
                or ref.get("id")
            )
            if label:
                doc_counter[str(label)] += 1

    return {
        "users": get_distinct_usernames(limit),
        "tools": get_distinct_tool_names(limit),
        "documents": [
            {"label": k, "access_count": v}
            for k, v in doc_counter.most_common(limit)
        ],
    }

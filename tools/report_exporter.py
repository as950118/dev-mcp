"""
MCP 사용 내역 리포트 export (HTML / Markdown / CSV)
"""
import csv
import html
import io
import os
from datetime import datetime
from typing import Any, Dict, List, Literal

from config import ADMIN_CONFIG
from tools.admin_analytics import build_atlassian_report_rows, get_daily_stats, get_dashboard_overview

ReportFormat = Literal["html", "markdown", "csv"]


def _ensure_export_dir() -> str:
    export_dir = ADMIN_CONFIG["report_export_dir"]
    os.makedirs(export_dir, exist_ok=True)
    return export_dir


def _format_ref_links_markdown(refs: List[Dict[str, Any]]) -> str:
    parts = []
    for ref in refs:
        label = ref.get("link_label") or ref.get("title") or ref.get("key") or "Link"
        url = ref.get("url")
        if url:
            parts.append(f"[{label}]({url})")
        else:
            parts.append(label)
    return ", ".join(parts) if parts else "-"


def _format_ref_links_html(refs: List[Dict[str, Any]]) -> str:
    if not refs:
        return "-"
    links = []
    for ref in refs:
        label = html.escape(str(ref.get("link_label") or ref.get("title") or ref.get("key") or "Link"))
        url = ref.get("url")
        if url:
            links.append(f'<a href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{label}</a>')
        else:
            links.append(label)
    return ", ".join(links)


def export_report_markdown(
    rows: List[Dict[str, Any]],
    daily_stats: List[Dict[str, Any]],
    period: Dict[str, Any],
) -> str:
    lines = [
        "# SATC MCP Usage Report",
        "",
        f"- Generated: {datetime.now().isoformat()}",
        f"- Period: {period.get('start_date')} ~ {period.get('end_date')}",
        "",
        "## Daily Summary",
        "",
        "| Date | Total Calls | Users | Jira | Confluence | Atlassian Refs | Success | Failed |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for day in daily_stats:
        lines.append(
            f"| {day['date']} | {day['total_calls']} | {day['unique_users']} | "
            f"{day['jira_calls']} | {day['confluence_calls']} | {day['atlassian_refs']} | "
            f"{day['success_count']} | {day['failure_count']} |"
        )

    lines.extend([
        "",
        "## Atlassian Document References",
        "",
        "| Timestamp | User | Tool | Status | References |",
        "| --- | --- | --- | --- | --- |",
    ])

    for row in rows:
        refs = _format_ref_links_markdown(row.get("atlassian_references", []))
        lines.append(
            f"| {row.get('timestamp', '')} | {row.get('username', '')} | "
            f"{row.get('tool_name') or row.get('action', '')} | {row.get('status', '')} | {refs} |"
        )

    return "\n".join(lines) + "\n"


def export_report_csv(rows: List[Dict[str, Any]], daily_stats: List[Dict[str, Any]]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["section", "date", "timestamp", "username", "tool_name", "status", "reference_label", "reference_url"])
    for day in daily_stats:
        writer.writerow([
            "daily_summary",
            day["date"],
            "",
            "",
            "",
            "",
            f"calls={day['total_calls']};jira={day['jira_calls']};confluence={day['confluence_calls']}",
            "",
        ])

    for row in rows:
        refs = row.get("atlassian_references") or []
        if not refs:
            writer.writerow([
                "usage",
                (row.get("timestamp") or "")[:10],
                row.get("timestamp"),
                row.get("username"),
                row.get("tool_name") or row.get("action"),
                row.get("status"),
                "",
                "",
            ])
            continue
        for ref in refs:
            writer.writerow([
                "usage",
                (row.get("timestamp") or "")[:10],
                row.get("timestamp"),
                row.get("username"),
                row.get("tool_name") or row.get("action"),
                row.get("status"),
                ref.get("link_label") or ref.get("title") or ref.get("key"),
                ref.get("url") or "",
            ])

    return output.getvalue()


def export_report_html(
    rows: List[Dict[str, Any]],
    daily_stats: List[Dict[str, Any]],
    overview: Dict[str, Any],
    period: Dict[str, Any],
) -> str:
    totals = overview.get("totals", {})
    daily_rows = "".join(
        f"<tr><td>{d['date']}</td><td>{d['total_calls']}</td><td>{d['unique_users']}</td>"
        f"<td>{d['jira_calls']}</td><td>{d['confluence_calls']}</td><td>{d['atlassian_refs']}</td>"
        f"<td>{d['success_count']}</td><td>{d['failure_count']}</td></tr>"
        for d in daily_stats
    )
    usage_rows = "".join(
        f"<tr>"
        f"<td>{html.escape(str(row.get('timestamp', '')))}</td>"
        f"<td>{html.escape(str(row.get('username', '')))}</td>"
        f"<td>{html.escape(str(row.get('tool_name') or row.get('action') or ''))}</td>"
        f"<td>{html.escape(str(row.get('status', '')))}</td>"
        f"<td>{_format_ref_links_html(row.get('atlassian_references', []))}</td>"
        f"</tr>"
        for row in rows
    )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>SATC MCP Usage Report</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 24px; color: #1f2937; }}
    h1, h2 {{ color: #111827; }}
    .meta {{ color: #6b7280; margin-bottom: 24px; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin: 20px 0; }}
    .card {{ background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 10px; padding: 16px; }}
    .card strong {{ display: block; font-size: 24px; margin-top: 8px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
    th, td {{ border: 1px solid #e5e7eb; padding: 8px 10px; text-align: left; vertical-align: top; }}
    th {{ background: #f3f4f6; }}
    a {{ color: #2563eb; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>SATC MCP Usage Report</h1>
  <div class="meta">
    Generated: {html.escape(datetime.now().isoformat())}<br>
    Period: {html.escape(str(period.get('start_date')))} ~ {html.escape(str(period.get('end_date')))}
  </div>

  <div class="cards">
    <div class="card">Total Calls<strong>{totals.get('total_calls', 0)}</strong></div>
    <div class="card">Unique Users<strong>{totals.get('unique_users', 0)}</strong></div>
    <div class="card">Jira Calls<strong>{totals.get('jira_calls', 0)}</strong></div>
    <div class="card">Confluence Calls<strong>{totals.get('confluence_calls', 0)}</strong></div>
    <div class="card">Atlassian Refs<strong>{totals.get('atlassian_refs', 0)}</strong></div>
    <div class="card">Failures<strong>{totals.get('failure_count', 0)}</strong></div>
  </div>

  <h2>Daily Summary</h2>
  <table>
    <thead>
      <tr>
        <th>Date</th><th>Calls</th><th>Users</th><th>Jira</th><th>Confluence</th>
        <th>Atlassian Refs</th><th>Success</th><th>Failed</th>
      </tr>
    </thead>
    <tbody>{daily_rows}</tbody>
  </table>

  <h2>Atlassian Document References</h2>
  <table>
    <thead>
      <tr><th>Timestamp</th><th>User</th><th>Tool</th><th>Status</th><th>References</th></tr>
    </thead>
    <tbody>{usage_rows}</tbody>
  </table>
</body>
</html>
"""


def export_usage_report(
    start_date: str,
    end_date: str,
    report_format: ReportFormat = "html",
    limit: int = 500,
) -> Dict[str, Any]:
    """리포트 파일 생성 후 경로 반환"""
    export_dir = _ensure_export_dir()
    daily_stats = get_daily_stats(start_date=start_date, end_date=end_date)
    overview = get_dashboard_overview(
        days=max(1, (datetime.fromisoformat(end_date) - datetime.fromisoformat(start_date)).days + 1)
    )
    rows = build_atlassian_report_rows(start_date=start_date, end_date=end_date, limit=limit)
    period = {"start_date": start_date, "end_date": end_date}
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if report_format == "markdown":
        content = export_report_markdown(rows, daily_stats, period)
        filename = f"usage_report_{start_date}_{end_date}_{timestamp}.md"
    elif report_format == "csv":
        content = export_report_csv(rows, daily_stats)
        filename = f"usage_report_{start_date}_{end_date}_{timestamp}.csv"
    else:
        content = export_report_html(rows, daily_stats, overview, period)
        filename = f"usage_report_{start_date}_{end_date}_{timestamp}.html"
        report_format = "html"

    filepath = os.path.join(export_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return {
        "format": report_format,
        "filepath": filepath,
        "filename": filename,
        "record_count": len(rows),
        "daily_stats_count": len(daily_stats),
        "period": period,
    }

"""
관리자 웹 대시보드 HTTP 라우트
"""
import os
from datetime import datetime, timedelta
from typing import Optional

from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, Response

from config import ADMIN_CONFIG
from tools.admin_analytics import (
    get_dashboard_overview,
    get_daily_stats,
    search_usage_by_user,
    search_usage_by_tool,
    search_usage_by_document,
    get_usage_filter_options,
)
from tools.admin_auth import require_admin
from tools.report_exporter import export_usage_report as write_usage_report_file
from tools.web_auth import authenticate_web_login, COOKIE_NAME

ADMIN_DIR = os.path.dirname(__file__)


def _extract_token(request: Request) -> Optional[str]:
    cookie_token = request.cookies.get(COOKIE_NAME)
    if cookie_token:
        return cookie_token.strip()

    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth[7:].strip()
    return request.query_params.get("token")


def _set_auth_cookie(response: Response, token: str, max_age: int) -> Response:
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=max_age,
        httponly=True,
        samesite="lax",
        path="/",
    )
    return response


def _clear_auth_cookie(response: Response) -> Response:
    response.delete_cookie(key=COOKIE_NAME, path="/")
    return response


def _admin_guard(request: Request):
    token = _extract_token(request)
    ok, user_info, error = require_admin(None, token)
    return ok, user_info, error, token


def _period_from_request(request: Request) -> tuple[Optional[str], Optional[str]]:
    end_date = request.query_params.get("end_date") or None
    start_date = request.query_params.get("start_date") or None
    return start_date, end_date


def _pagination_from_request(request: Request) -> tuple[int, int]:
    limit = int(request.query_params.get("limit", "50"))
    offset = int(request.query_params.get("offset", "0"))
    return limit, offset


def register_admin_routes(mcp):
    """FastMCP HTTP 서버에 관리자 대시보드 라우트 등록"""

    dashboard_path = os.path.join(ADMIN_DIR, "dashboard.html")
    search_path = os.path.join(ADMIN_DIR, "search.html")
    login_path = os.path.join(ADMIN_DIR, "login.html")
    static_dir = os.path.join(ADMIN_DIR, "static")

    @mcp.custom_route("/admin", methods=["GET"])
    async def admin_root(request: Request) -> Response:
        return Response(status_code=302, headers={"Location": "/admin/login"})

    @mcp.custom_route("/admin/login", methods=["GET"])
    async def admin_login_page(request: Request) -> Response:
        if not ADMIN_CONFIG["dashboard_enabled"]:
            return HTMLResponse("<h1>Admin portal is disabled</h1>", status_code=404)
        with open(login_path, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())

    @mcp.custom_route("/admin/api/login", methods=["POST"])
    async def admin_login_api(request: Request) -> Response:
        try:
            body = await request.json()
        except Exception:
            body = {}
        username = body.get("username", "")
        password = body.get("password", "")
        client_ip = request.client.host if request.client else None

        result = authenticate_web_login(username, password, admin_only=True, ip_address=client_ip)
        if result.get("status") != "success":
            return JSONResponse(result, status_code=401)

        response = JSONResponse(result)
        _set_auth_cookie(response, result["token"], result["cookie_max_age"])
        return response

    @mcp.custom_route("/admin/api/logout", methods=["POST"])
    async def admin_logout_api(request: Request) -> Response:
        response = JSONResponse({"status": "success", "message": "로그아웃되었습니다."})
        _clear_auth_cookie(response)
        return response

    @mcp.custom_route("/admin/api/me", methods=["GET"])
    async def admin_me_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=401)
        return JSONResponse({
            "status": "success",
            "username": user_info["username"],
            "role": user_info["role"],
            "auth_method": user_info.get("auth_method"),
        })

    @mcp.custom_route("/admin/static/{filepath:path}", methods=["GET"])
    async def admin_static(request: Request) -> Response:
        filepath = request.path_params["filepath"]
        full_path = os.path.join(static_dir, filepath)
        if not os.path.isfile(full_path):
            return Response("Not found", status_code=404)
        media = "text/css" if filepath.endswith(".css") else "application/javascript"
        return FileResponse(full_path, media_type=media)

    @mcp.custom_route("/admin/dashboard", methods=["GET"])
    async def admin_dashboard_page(request: Request) -> Response:
        if not ADMIN_CONFIG["dashboard_enabled"]:
            return HTMLResponse("<h1>Admin dashboard is disabled</h1>", status_code=404)
        with open(dashboard_path, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())

    @mcp.custom_route("/admin/search", methods=["GET"])
    async def admin_search_page(request: Request) -> Response:
        if not ADMIN_CONFIG["dashboard_enabled"]:
            return HTMLResponse("<h1>Admin search is disabled</h1>", status_code=404)
        with open(search_path, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())

    @mcp.custom_route("/admin/api/dashboard", methods=["GET"])
    async def admin_dashboard_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        days = int(request.query_params.get("days", "30"))
        data = get_dashboard_overview(days=days)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return JSONResponse(data)

    @mcp.custom_route("/admin/api/daily-stats", methods=["GET"])
    async def admin_daily_stats_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        start_date, end_date = _period_from_request(request)
        end_date = end_date or datetime.now().strftime("%Y-%m-%d")
        start_date = start_date or (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        refresh = request.query_params.get("refresh", "false").lower() == "true"

        stats = get_daily_stats(start_date=start_date, end_date=end_date, refresh=refresh)
        return JSONResponse({
            "status": "success",
            "requested_by": user_info["username"],
            "period": {"start_date": start_date, "end_date": end_date},
            "daily_stats": stats,
        })

    @mcp.custom_route("/admin/api/search/filters", methods=["GET"])
    async def admin_search_filters_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        data = get_usage_filter_options()
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return JSONResponse(data)

    @mcp.custom_route("/admin/api/search/user", methods=["GET"])
    async def admin_search_user_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        username = request.query_params.get("username", "").strip()
        if not username:
            return JSONResponse({"status": "error", "message": "username is required"}, status_code=400)

        start_date, end_date = _period_from_request(request)
        limit, offset = _pagination_from_request(request)
        data = search_usage_by_user(username, start_date, end_date, limit, offset)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return JSONResponse(data)

    @mcp.custom_route("/admin/api/search/tool", methods=["GET"])
    async def admin_search_tool_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        tool_name = request.query_params.get("tool_name", "").strip()
        if not tool_name:
            return JSONResponse({"status": "error", "message": "tool_name is required"}, status_code=400)

        start_date, end_date = _period_from_request(request)
        limit, offset = _pagination_from_request(request)
        data = search_usage_by_tool(tool_name, start_date, end_date, limit, offset)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return JSONResponse(data)

    @mcp.custom_route("/admin/api/search/document", methods=["GET"])
    async def admin_search_document_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        document_query = request.query_params.get("document_query", "").strip()
        if not document_query:
            return JSONResponse({"status": "error", "message": "document_query is required"}, status_code=400)

        start_date, end_date = _period_from_request(request)
        limit, offset = _pagination_from_request(request)
        data = search_usage_by_document(document_query, start_date, end_date, limit, offset)
        data["status"] = "success"
        data["requested_by"] = user_info["username"]
        return JSONResponse(data)

    @mcp.custom_route("/admin/api/export", methods=["GET"])
    async def admin_export_api(request: Request) -> Response:
        ok, user_info, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        end_date = request.query_params.get("end_date") or datetime.now().strftime("%Y-%m-%d")
        start_date = request.query_params.get("start_date") or (
            datetime.now() - timedelta(days=30)
        ).strftime("%Y-%m-%d")
        report_format = request.query_params.get("format", "html")
        if report_format not in ("html", "markdown", "csv"):
            return JSONResponse({"status": "error", "message": "format must be html, markdown, or csv"}, status_code=400)

        result = write_usage_report_file(
            start_date=start_date,
            end_date=end_date,
            report_format=report_format,
        )
        result["status"] = "success"
        result["requested_by"] = user_info["username"]
        return JSONResponse(result)

    @mcp.custom_route("/admin/api/export/download", methods=["GET"])
    async def admin_export_download(request: Request) -> Response:
        ok, _, error, _ = _admin_guard(request)
        if not ok:
            return JSONResponse({"status": "error", "message": error}, status_code=403)

        end_date = request.query_params.get("end_date") or datetime.now().strftime("%Y-%m-%d")
        start_date = request.query_params.get("start_date") or (
            datetime.now() - timedelta(days=30)
        ).strftime("%Y-%m-%d")
        report_format = request.query_params.get("format", "html")
        if report_format not in ("html", "markdown", "csv"):
            return JSONResponse({"status": "error", "message": "invalid format"}, status_code=400)

        result = write_usage_report_file(
            start_date=start_date,
            end_date=end_date,
            report_format=report_format,
        )
        filepath = result["filepath"]
        media_types = {"html": "text/html", "markdown": "text/markdown", "csv": "text/csv"}
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return Response(
            content,
            media_type=f"{media_types[report_format]}; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{result["filename"]}"'},
        )

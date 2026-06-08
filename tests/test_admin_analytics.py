import os
import sys
import unittest
from datetime import datetime, timedelta

workspace_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if workspace_path not in sys.path:
    sys.path.append(workspace_path)

test_db_path = os.path.join(workspace_path, "mcp_admin_test.db")
export_dir = os.path.join(workspace_path, "test_exports")
os.environ["AUTH_DB_PATH"] = test_db_path
os.environ["ADMIN_REPORT_EXPORT_DIR"] = export_dir
os.environ["ATLASSIAN_HOST"] = "https://okestro.atlassian.net"

from tools.auth_db import init_auth_db, record_audit, add_user
from tools.auth_utils import hash_password, generate_jwt
from tools.admin_analytics import (
    aggregate_daily_stats_for_date,
    get_dashboard_overview,
    get_daily_stats,
    build_atlassian_report_rows,
)
from tools.admin_auth import require_admin
from tools.atlassian_urls import build_jira_issue_url, build_confluence_page_url, enrich_references
from tools.report_exporter import export_usage_report as write_usage_report_file


class TestAdminAnalytics(unittest.TestCase):
    admin_token = None

    @classmethod
    def setUpClass(cls):
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        init_auth_db()

        hashed, salt = hash_password("adminpass")
        add_user("adminuser", hashed, salt, role="admin")
        cls.admin_token = generate_jwt("adminuser", role="admin")

        today = datetime.now().strftime("%Y-%m-%d")
        record_audit(
            "tester",
            "call_confluence_get_page",
            "confluence_get_page",
            {"page_id": "999"},
            "success",
            result_summary={
                "references": [{
                    "source": "atlassian_confluence",
                    "type": "page",
                    "id": "999",
                    "title": "Dev Guide",
                }]
            },
        )
        record_audit(
            "tester",
            "call_jira_get_issue",
            "jira_get_issue",
            {"issue_key": "CMP-42"},
            "success",
            result_summary={
                "references": [{
                    "source": "atlassian_jira",
                    "type": "issue",
                    "key": "CMP-42",
                    "title": "Fix login bug",
                }]
            },
        )

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        for fname in os.listdir(export_dir) if os.path.exists(export_dir) else []:
            os.remove(os.path.join(export_dir, fname))

    def test_01_atlassian_url_builders(self):
        self.assertEqual(
            build_jira_issue_url("CMP-42"),
            "https://okestro.atlassian.net/browse/CMP-42",
        )
        self.assertEqual(
            build_confluence_page_url(page_id="999"),
            "https://okestro.atlassian.net/wiki/pages/viewpage.action?pageId=999",
        )

    def test_02_enrich_references(self):
        refs = enrich_references([{"source": "atlassian_jira", "key": "CMP-42", "title": "Bug"}])
        self.assertIn("url", refs[0])
        self.assertIn("browse/CMP-42", refs[0]["url"])

    def test_03_daily_aggregation(self):
        today = datetime.now().strftime("%Y-%m-%d")
        stats = aggregate_daily_stats_for_date(today)
        self.assertGreaterEqual(stats["total_calls"], 2)
        self.assertGreaterEqual(stats["jira_calls"], 1)
        self.assertGreaterEqual(stats["confluence_calls"], 1)

    def test_04_dashboard_overview(self):
        overview = get_dashboard_overview(days=7)
        self.assertIn("totals", overview)
        self.assertIn("daily_stats", overview)
        self.assertGreaterEqual(overview["totals"]["total_calls"], 2)

    def test_05_atlassian_report_rows(self):
        end = datetime.now().strftime("%Y-%m-%d")
        start = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        rows = build_atlassian_report_rows(start_date=start, end_date=end, limit=10)
        self.assertGreaterEqual(len(rows), 2)
        self.assertTrue(any("url" in ref for row in rows for ref in row["atlassian_references"]))

    def test_06_report_export(self):
        end = datetime.now().strftime("%Y-%m-%d")
        start = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        for fmt in ("html", "markdown", "csv"):
            result = write_usage_report_file(start, end, report_format=fmt)
            self.assertTrue(os.path.exists(result["filepath"]))
            with open(result["filepath"], "r", encoding="utf-8") as f:
                content = f.read()
            if fmt == "html":
                self.assertIn("browse/CMP-42", content)
                self.assertIn("<a href=", content)

    def test_07_admin_auth(self):
        ok, user, err = require_admin(None, self.admin_token)
        self.assertTrue(ok)
        self.assertEqual(user["role"], "admin")

        ok, _, err = require_admin(None, None)
        self.assertFalse(ok)
        self.assertIsNotNone(err)

    def test_08_get_daily_stats(self):
        end = datetime.now().strftime("%Y-%m-%d")
        start = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")
        stats = get_daily_stats(start_date=start, end_date=end)
        self.assertGreaterEqual(len(stats), 1)


if __name__ == "__main__":
    unittest.main()

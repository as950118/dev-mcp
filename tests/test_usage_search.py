import os
import sys
import unittest
from datetime import datetime, timedelta

workspace_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if workspace_path not in sys.path:
    sys.path.insert(0, workspace_path)

test_db_path = os.path.join(workspace_path, "mcp_search_test.db")
os.environ["AUTH_DB_PATH"] = test_db_path
os.environ["ATLASSIAN_HOST"] = "https://okestro.atlassian.net"

from tools.auth_db import init_auth_db, record_audit
from tools.admin_analytics import (
    search_usage_by_user,
    search_usage_by_tool,
    search_usage_by_document,
    get_usage_filter_options,
)


class TestUsageSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        init_auth_db()
        record_audit(
            "developer1", "call_confluence_get_page", "confluence_get_page",
            {"page_id": "123"}, "success",
            result_summary={"references": [{"source": "atlassian_confluence", "title": "MNRP-BE-7", "id": "123"}]},
        )
        record_audit(
            "developer2", "call_jira_get_issue", "jira_get_issue",
            {"issue_key": "CMP-42"}, "success",
            result_summary={"references": [{"source": "atlassian_jira", "key": "CMP-42", "title": "Bug"}]},
        )

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(test_db_path):
            os.remove(test_db_path)

    def test_search_by_user(self):
        result = search_usage_by_user("developer1")
        self.assertEqual(result["total_records"], 1)
        self.assertEqual(result["records"][0]["username"], "developer1")

    def test_search_by_tool(self):
        result = search_usage_by_tool("jira_get_issue")
        self.assertEqual(result["total_records"], 1)
        self.assertEqual(result["records"][0]["tool_name"], "jira_get_issue")

    def test_search_by_document(self):
        result = search_usage_by_document("CMP-42")
        self.assertEqual(result["total_records"], 1)
        self.assertTrue(any("CMP-42" in str(r) for r in result["records"][0]["referenced_documents"]))

    def test_filter_options(self):
        options = get_usage_filter_options()
        self.assertIn("developer1", options["users"])
        self.assertIn("jira_get_issue", options["tools"])


if __name__ == "__main__":
    unittest.main()

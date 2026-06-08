import os
import sys
import unittest

workspace_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if workspace_path not in sys.path:
    sys.path.insert(0, workspace_path)

test_db_path = os.path.join(workspace_path, "mcp_web_auth_test.db")
os.environ["AUTH_DB_PATH"] = test_db_path

from tools.auth_db import init_auth_db, add_user
from tools.auth_utils import hash_password
from tools.web_auth import authenticate_web_login


class TestWebAuth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        init_auth_db()
        hashed, salt = hash_password("admin123")
        add_user("admin", hashed, salt, "admin")
        hashed2, salt2 = hash_password("dev123")
        add_user("dev", hashed2, salt2, "user")

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(test_db_path):
            os.remove(test_db_path)

    def test_admin_login_success(self):
        result = authenticate_web_login("admin", "admin123")
        self.assertEqual(result["status"], "success")
        self.assertIn("token", result)
        self.assertEqual(result["role"], "admin")

    def test_non_admin_rejected(self):
        result = authenticate_web_login("dev", "dev123")
        self.assertEqual(result["status"], "error")

    def test_invalid_password(self):
        result = authenticate_web_login("admin", "wrong")
        self.assertEqual(result["status"], "error")


if __name__ == "__main__":
    unittest.main()

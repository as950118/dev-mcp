import asyncio
import os
import sys
import unittest
import json
from unittest.mock import patch, MagicMock

# Resolve workspace root dynamically
workspace_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if workspace_path not in sys.path:
    sys.path.append(workspace_path)

from fastmcp import FastMCP, Context
from fastmcp.server.middleware import MiddlewareContext
from fastmcp.tools.tool import ToolResult
from mcp.types import CallToolRequestParams, TextContent
import mcp.types as mcp_types

# Set temporary auth DB path for testing in the current directory
test_db_path = os.path.join(workspace_path, "mcp_auth_test.db")
os.environ["AUTH_DB_PATH"] = test_db_path

# Import auth modules
from tools.auth_db import init_auth_db, get_user, record_audit, get_login_history_records, get_audit_records
from tools.auth_utils import hash_password, verify_password, generate_jwt, verify_jwt
from tools.auth_middleware import AuthAndAuditMiddleware
from fastmcp.server.context import _current_context

class TestAuthSubsystem(unittest.TestCase):
    test_token = None
    mock_session_id = "test-session-id"

    @classmethod
    def setUpClass(cls):
        # Clear test database if exists
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        init_auth_db()
        
        # Monkey-patch the session_id property of the Context class for testing
        Context.session_id = property(lambda self: TestAuthSubsystem.mock_session_id)
        
        # Set up active context var using a real Context instance
        cls.server = FastMCP("TestAuthServer")
        cls.real_ctx = Context(cls.server)

    @classmethod
    def tearDownClass(cls):
        # Clean up test database
        if os.path.exists(test_db_path):
            try:
                os.remove(test_db_path)
            except Exception:
                pass

    def test_01_password_hashing(self):
        print("Testing password hashing...")
        pwd = "secure_password"
        hashed, salt = hash_password(pwd)
        self.assertIsNotNone(hashed)
        self.assertIsNotNone(salt)
        self.assertTrue(verify_password(pwd, hashed, salt))
        self.assertFalse(verify_password("wrong_password", hashed, salt))
        print("Password hashing test passed!")

    def test_02_jwt_generation_and_verification(self):
        print("Testing JWT token generation and verification...")
        username = "johndoe"
        token = generate_jwt(username, role="user", expires_in_days=1)
        self.assertIsNotNone(token)
        
        payload = verify_jwt(token)
        self.assertIsNotNone(payload)
        self.assertEqual(payload["sub"], username)
        self.assertEqual(payload["role"], "user")
        
        # Verify invalid token
        self.assertIsNone(verify_jwt(token + "invalid"))
        print("JWT test passed!")

    def test_03_registration_and_login_flow(self):
        print("Testing user registration and login tools...")
        server = TestAuthSubsystem.server
        from tools.auth_tools import setup_auth_tools
        setup_auth_tools(server)
        
        async def run_flow():
            _current_context.set(TestAuthSubsystem.real_ctx)
            
            # Test Register User
            res_reg = await server._tool_manager.call_tool("register_user", {"username": "tester", "password": "mypassword"})
            self.assertTrue(isinstance(res_reg, ToolResult))
            reg_data = json.loads(res_reg.content[0].text)
            self.assertEqual(reg_data["status"], "success")
            
            # Duplicate registration should fail
            res_reg_dup = await server._tool_manager.call_tool("register_user", {"username": "tester", "password": "mypassword"})
            reg_dup_data = json.loads(res_reg_dup.content[0].text)
            self.assertEqual(reg_dup_data["status"], "error")
            
            # Test Login
            res_login = await server._tool_manager.call_tool("login", {"username": "tester", "password": "mypassword"})
            login_data = json.loads(res_login.content[0].text)
            self.assertEqual(login_data["status"], "success")
            self.assertIn("token", login_data)
            token = login_data["token"]
            
            # Test Login Failure (Wrong password)
            res_login_fail = await server._tool_manager.call_tool("login", {"username": "tester", "password": "wrongpassword"})
            login_fail_data = json.loads(res_login_fail.content[0].text)
            self.assertEqual(login_fail_data["status"], "error")
            
            return token

        token = asyncio.run(run_flow())
        TestAuthSubsystem.test_token = token
        
        # Verify user exists in database
        user = get_user("tester")
        self.assertIsNotNone(user)
        self.assertEqual(user["username"], "tester")
        print("Registration & Login tools test passed!")

    def test_04_middleware_auth_and_audit(self):
        print("Testing AuthAndAuditMiddleware interception and audit logging...")
        server = FastMCP("TestMiddlewareServer")
        
        @server.tool()
        def dummy_tool(param: str) -> str:
            return f"Processed: {param}"
            
        from tools.auth_tools import setup_auth_tools
        setup_auth_tools(server)
        
        middleware = AuthAndAuditMiddleware()
        server.add_middleware(middleware)
        
        async def final_handler(context):
            clean_args = {k: v for k, v in context.message.arguments.items() if k != "token"}
            return await server._tool_manager.call_tool(
                key=context.message.name,
                arguments=clean_args
            )
            
        # Call restricted tool WITHOUT token (should be blocked)
        mw_context_no_token = MiddlewareContext[CallToolRequestParams](
            message=mcp_types.CallToolRequestParams(name="dummy_tool", arguments={"param": "hello"}),
            source="client",
            type="request",
            method="tools/call",
            fastmcp_context=TestAuthSubsystem.real_ctx
        )
        
        # Set session_id to None/empty on the context to trigger auth rejection
        TestAuthSubsystem.mock_session_id = None
        
        res_blocked = asyncio.run(server._apply_middleware(mw_context_no_token, final_handler))
        self.assertTrue(isinstance(res_blocked, ToolResult))
        self.assertIn("Error: Unauthorized", res_blocked.content[0].text)
        
        # Call restricted tool WITH token (should be allowed)
        mw_context_with_token = MiddlewareContext[CallToolRequestParams](
            message=mcp_types.CallToolRequestParams(name="dummy_tool", arguments={"param": "hello", "token": TestAuthSubsystem.test_token}),
            source="client",
            type="request",
            method="tools/call",
            fastmcp_context=TestAuthSubsystem.real_ctx
        )
        
        res_allowed = asyncio.run(server._apply_middleware(mw_context_with_token, final_handler))
        self.assertEqual(res_allowed.content[0].text, "Processed: hello")
        
        # Verify audit log was recorded in DB
        audits = get_audit_records(5)
        self.assertTrue(len(audits) > 0)
        dummy_audit = next((a for a in audits if a["tool_name"] == "dummy_tool"), None)
        self.assertIsNotNone(dummy_audit)
        self.assertEqual(dummy_audit["username"], "tester")
        self.assertEqual(dummy_audit["status"], "success")
        print("Middleware authentication and audit logging test passed!")

    def test_05_gitlab_and_atlassian_loading(self):
        print("Verifying loading of GitLab and Atlassian tools...")
        server = FastMCP("TestExternalServer")
        
        from tools.gitlab_tools import setup_gitlab_tools
        from tools.atlassian_tools import setup_atlassian_tools
        
        # This will verify there are no compilation/syntax errors in our tool modules
        setup_gitlab_tools(server)
        setup_atlassian_tools(server)
        
        # Make sure they are registered in the server
        tools = asyncio.run(server.get_tools())
        gitlab_tools = list(tools.keys())
            
        self.assertIn("gitlab_list_projects", gitlab_tools)
        self.assertIn("jira_search_issues", gitlab_tools)
        self.assertIn("confluence_search_pages", gitlab_tools)
        print("GitLab and Atlassian tool loading test passed!")

if __name__ == "__main__":
    unittest.main()

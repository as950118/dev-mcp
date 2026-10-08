"""docs_sync CLI 테스트 (TASK-0003)"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import docs_sync  # noqa: E402

CONTROLLER = """
package com.example.demo;

@RestController
@RequestMapping("/api/v1/items")
public class {name}Controller {{
    @GetMapping("/{name_lower}")
    public ItemDto get() {{ return null; }}

    @PostMapping("/{name_lower}")
    public ItemDto create(@RequestBody ItemDto dto) {{ return dto; }}
}}
"""

DTO = """
package com.example.demo;

public class ItemDto {
    private String id;
    private Integer count;
}
"""


def write_java_project(root: Path, controllers=("Alpha", "Beta")):
    src = root / "src" / "main" / "java" / "com" / "example" / "demo"
    src.mkdir(parents=True, exist_ok=True)
    for name in controllers:
        (src / f"{name}Controller.java").write_text(CONTROLLER.format(name=name, name_lower=name.lower()))
    (src / "ItemDto.java").write_text(DTO)
    return root


class FakeResponse:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body
        self.text = json.dumps(body)

    @property
    def ok(self):
        return 200 <= self.status_code < 300

    def json(self):
        return self._body


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def put(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self.response


class NormalizeTest(unittest.TestCase):
    def test_key_order_does_not_change_hash(self):
        a = "openapi: 3.0.0\npaths:\n  /b: {}\n  /a: {}\n"
        b = "paths:\n  /a: {}\n  /b: {}\nopenapi: 3.0.0\n"
        self.assertEqual(docs_sync.content_hash(docs_sync.normalize_spec(a)),
                         docs_sync.content_hash(docs_sync.normalize_spec(b)))

    def test_content_change_changes_hash(self):
        a = docs_sync.normalize_spec("paths:\n  /a: {}\n")
        b = docs_sync.normalize_spec("paths:\n  /a: {}\n  /b: {}\n")
        self.assertNotEqual(docs_sync.content_hash(a), docs_sync.content_hash(b))


class SourceResolutionTest(unittest.TestCase):
    def test_parse_repo_from_remote(self):
        cases = {
            "https://github.com/as950118/dev-mcp": "as950118/dev-mcp",
            "https://github.com/as950118/dev-mcp.git": "as950118/dev-mcp",
            "git@github.com:as950118/dev-mcp.git": "as950118/dev-mcp",
            "ssh://git@gitlab.intra:2222/team/app.git": "team/app",
        }
        for url, expected in cases.items():
            self.assertEqual(docs_sync.parse_repo_from_remote(url), expected, url)

    def test_source_key_and_file_name(self):
        self.assertEqual(docs_sync.build_source_key("o/r", "backend", "java"), "o/r:backend#java")
        self.assertEqual(docs_sync.build_file_name("o/r", ".", "go"), "r-go-openapi.yaml")
        self.assertEqual(docs_sync.build_file_name("o/r", "svc/api", "java"), "r-svc_api-java-openapi.yaml")

    def test_github_env_takes_precedence_over_git(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": "o/r", "GITHUB_SHA": "abc"}, clear=False):
            os.environ.pop("DOCS_SYNC_SOURCE_REPO", None)
            os.environ.pop("DOCS_SYNC_SOURCE_COMMIT", None)
            self.assertEqual(docs_sync.resolve_source_repo(None, Path(tmp)), "o/r")
            self.assertEqual(docs_sync.resolve_source_commit(None, Path(tmp)), "abc")


class GenerateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _generate(self, project, out):
        return docs_sync.generate("java", project, out, source_repo="o/r", source_commit="c1")

    def test_writes_spec_and_manifest(self):
        project = write_java_project(self.root / "proj")
        manifest = self._generate(project, self.root / "out")

        spec = (self.root / "out" / docs_sync.SPEC_FILE).read_bytes()
        self.assertEqual(hashlib.sha256(spec).hexdigest(), manifest["contentHash"])
        self.assertEqual(manifest["sourceKey"], "o/r:.#java")
        self.assertEqual(manifest["sourceCommit"], "c1")
        self.assertGreater(manifest["statistics"]["paths_generated"], 0)
        saved = json.loads((self.root / "out" / docs_sync.MANIFEST_FILE).read_text())
        self.assertEqual(saved, manifest)

    def test_same_code_in_different_location_gives_same_hash(self):
        """파일 생성 순서가 달라도(=os.walk 순서 차이) 같은 해시"""
        a = write_java_project(self.root / "a", controllers=("Alpha", "Beta"))
        b = write_java_project(self.root / "b", controllers=("Beta", "Alpha"))
        self.assertEqual(self._generate(a, self.root / "oa")["contentHash"],
                         self._generate(b, self.root / "ob")["contentHash"])

    def test_code_change_changes_hash(self):
        project = write_java_project(self.root / "proj", controllers=("Alpha",))
        before = self._generate(project, self.root / "o1")["contentHash"]
        write_java_project(project, controllers=("Gamma",))
        after = self._generate(project, self.root / "o2")["contentHash"]
        self.assertNotEqual(before, after)

    def test_empty_project_is_rejected(self):
        (self.root / "empty").mkdir()
        with self.assertRaises(docs_sync.DocsSyncError) as ctx:
            self._generate(self.root / "empty", self.root / "out")
        self.assertEqual(ctx.exception.exit_code, docs_sync.EXIT_GENERATE_FAILED)

    def test_source_path_is_relative_to_git_root(self):
        repo = self.root / "repo"
        project = write_java_project(repo / "backend")
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        manifest = self._generate(project, self.root / "out")
        self.assertEqual(manifest["sourcePath"], "backend")
        self.assertEqual(manifest["sourceKey"], "o/r:backend#java")


class PushTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.out = root / "out"
        self.manifest = docs_sync.generate("java", write_java_project(root / "proj"), self.out,
                                           source_repo="o/r", source_commit="c1")
        self.env = mock.patch.dict(os.environ, {"DOCS_SYNC_TOKEN": "secret"})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_sends_manifest_and_token(self):
        session = FakeSession(FakeResponse(200, {"status": 200, "data": {"result": "created", "documentId": "d1"}}))
        data = docs_sync.push(self.out, "https://portal.intra/", session=session)

        self.assertEqual(data["result"], "created")
        url, kwargs = session.calls[0]
        self.assertEqual(url, "https://portal.intra/api/v1/docs/sync")
        self.assertEqual(kwargs["headers"], {"X-Docs-Sync-Token": "secret"})
        self.assertEqual(kwargs["data"]["contentHash"], self.manifest["contentHash"])
        self.assertEqual(kwargs["data"]["sourceKey"], "o/r:.#java")
        self.assertNotIn("parentId", kwargs["data"])
        self.assertIs(kwargs["verify"], True)

    def test_ca_bundle_is_used_for_tls(self):
        session = FakeSession(FakeResponse(200, {"status": 200, "data": {}}))
        docs_sync.push(self.out, "https://portal.intra", ca_bundle="/etc/ca.pem", session=session)
        self.assertEqual(session.calls[0][1]["verify"], "/etc/ca.pem")

    def test_http_error_raises_sync_failed(self):
        session = FakeSession(FakeResponse(401, {"status": 401, "errorMessage": "invalid token"}))
        with self.assertRaises(docs_sync.DocsSyncError) as ctx:
            docs_sync.push(self.out, "https://portal.intra", session=session)
        self.assertEqual(ctx.exception.exit_code, docs_sync.EXIT_SYNC_FAILED)
        self.assertIn("invalid token", str(ctx.exception))

    def test_error_in_body_with_http_200_raises(self):
        """기존 포털 컨트롤러는 HTTP 200 + body status 500 으로 오류를 반환한다"""
        session = FakeSession(FakeResponse(200, {"status": 500, "errorMessage": "boom"}))
        with self.assertRaises(docs_sync.DocsSyncError):
            docs_sync.push(self.out, "https://portal.intra", session=session)

    def test_tampered_spec_is_not_sent(self):
        (self.out / docs_sync.SPEC_FILE).write_text("paths: {}\n")
        session = FakeSession(FakeResponse(200, {"status": 200, "data": {}}))
        with self.assertRaises(docs_sync.DocsSyncError):
            docs_sync.push(self.out, "https://portal.intra", session=session)
        self.assertEqual(session.calls, [])

    def test_missing_token_fails_before_request(self):
        os.environ.pop("DOCS_SYNC_TOKEN")
        session = FakeSession(FakeResponse(200, {"status": 200, "data": {}}))
        with self.assertRaises(docs_sync.DocsSyncError) as ctx:
            docs_sync.push(self.out, "https://portal.intra", session=session)
        self.assertEqual(ctx.exception.exit_code, docs_sync.EXIT_USAGE)
        self.assertEqual(session.calls, [])


class CliTest(unittest.TestCase):
    def test_generate_exit_code_for_missing_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = docs_sync.main(["generate", "--lang", "java", "--project", f"{tmp}/nope",
                                   "--out", f"{tmp}/out", "--source-repo", "o/r", "--source-commit", "c"])
        self.assertEqual(code, docs_sync.EXIT_USAGE)


if __name__ == "__main__":
    unittest.main()

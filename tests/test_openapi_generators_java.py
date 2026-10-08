"""Java OpenAPI 생성기 테스트 (TASK-0007: 상수 기반 매핑 경로)"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

import yaml

_MODULE_PATH = Path(__file__).resolve().parents[1] / "primitives" / "openapi_generators.py"
_spec = importlib.util.spec_from_file_location("openapi_generators_under_test", _MODULE_PATH)
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)

PATH_CONSTANTS = """
package com.example.common;

public class Path {
    public static final String API_PREFIX   =   "/api";
    public static final String API_VERSION  =   "/v1";
    public static final String API_COMMON   =   API_PREFIX + API_VERSION;
    public static final String DOCS         =   "/docs";
    public static final String API_DOCS     =   API_COMMON + DOCS;
    public static final String API_DOCS_ID  =   API_DOCS + "/{documentId}";
    public static final String API_DOCS_TREE =  API_DOCS + "/tree";
}
"""

# satc-docs-portal DocumentController 와 같은 스타일
STATIC_IMPORT_CONTROLLER = """
package com.example.controller;

import static com.example.common.Path.*;

import org.springframework.web.bind.annotation.*;

@RestController
public class DocumentController {

    // 문서 업로드
    @PostMapping(value = API_DOCS, consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public RestResponse<Boolean> uploadDocument(
            @RequestParam("file") MultipartFile file,
            @RequestParam(value = "parentId", required = false) String parentId) {
        return null;
    }

    @GetMapping(value = API_DOCS_TREE)
    public RestResponse<DocumentTreeResponse> getDocumentTree() {
        return null;
    }

    @DeleteMapping(value = API_DOCS_ID)
    public RestResponse<Boolean> deleteDocument(@PathVariable String documentId,
                                                @RequestHeader("X-Trace") String trace) {
        return null;
    }

    @RequestMapping(value = "/hello")
    public String hello() {
        return "hello";
    }
}
"""

QUALIFIED_CONTROLLER = """
package com.example.controller;

import com.example.common.Path;

@RestController
@RequestMapping(Path.API_COMMON + "/items")
public class ItemController {
    private static final String ITEM = "/{itemId}";

    @GetMapping(ITEM)
    public ResponseEntity<List<Map<String, ItemDto>>> get(@PathVariable("itemId") Long itemId) {
        return null;
    }

    @PutMapping(path = {ITEM, ITEM + "/replace"})
    @PreAuthorize("hasRole('ADMIN')")
    public ItemDto update(@PathVariable Long itemId, @RequestBody ItemDto body) {
        return body;
    }

    @RequestMapping(value = "/search", method = {RequestMethod.GET, RequestMethod.POST})
    public List<ItemDto> search(@RequestParam(defaultValue = "a,b") String q) {
        return null;
    }

    @GetMapping(UNKNOWN_CONSTANT)
    public void broken() {
    }
}
"""

LITERAL_CONTROLLER = """
package com.example.controller;

@RestController
@RequestMapping("/api/v1/auth")
public class AuthController {
    @PostMapping("/login")
    public RestResponse<LoginResponse> login(@RequestBody LoginRequest request, HttpServletRequest http) {
        return null;
    }

    @GetMapping
    public String root() {
        return "";
    }
}
"""


def write_project(root: Path, files):
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class JavaConstantPathTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        write_project(Path(self.tmp.name), {
            "src/main/java/com/example/common/Path.java": PATH_CONSTANTS,
            "src/main/java/com/example/controller/DocumentController.java": STATIC_IMPORT_CONTROLLER,
            "src/main/java/com/example/controller/ItemController.java": QUALIFIED_CONTROLLER,
            "src/main/java/com/example/controller/AuthController.java": LITERAL_CONTROLLER,
            "src/test/java/com/example/TestOnlyController.java":
                '@RestController\npublic class TestOnlyController {\n    @GetMapping("/test-only")\n    public String t() { return ""; }\n}\n',
            "src/main/java/com/example/controller/CommentedController.java":
                '@RestController\n@RequestMapping("/c")\npublic class CommentedController {\n'
                '    /*@GetMapping("/gone")\n    public String gone() { return ""; }*/\n'
                '    // @GetMapping("/gone2")\n'
                '    @GetMapping("/kept") // http://example.com\n    public String kept() { return "//not-a-comment"; }\n}\n',
        })
        result = gen.generate_java_openapi(self.tmp.name)
        self.assertEqual(result["status"], "success", result.get("error"))
        self.result = result
        self.paths = yaml.safe_load(result["openapi_spec"])["paths"]

    def tearDown(self):
        self.tmp.cleanup()

    def operations(self):
        return {(path, method) for path, ops in self.paths.items() for method in ops}

    def test_static_import_constants_are_resolved(self):
        ops = self.operations()
        self.assertIn(("/api/v1/docs", "post"), ops)
        self.assertIn(("/api/v1/docs/tree", "get"), ops)
        self.assertIn(("/api/v1/docs/{documentId}", "delete"), ops)

    def test_qualified_and_class_local_constants_are_resolved(self):
        ops = self.operations()
        self.assertIn(("/api/v1/items/{itemId}", "get"), ops)
        self.assertIn(("/api/v1/items/{itemId}", "put"), ops)
        self.assertIn(("/api/v1/items/{itemId}/replace", "put"), ops)

    def test_request_mapping_with_multiple_methods(self):
        ops = self.operations()
        self.assertIn(("/api/v1/items/search", "get"), ops)
        self.assertIn(("/api/v1/items/search", "post"), ops)

    def test_literal_paths_still_work(self):
        ops = self.operations()
        self.assertIn(("/api/v1/auth/login", "post"), ops)
        self.assertIn(("/api/v1/auth", "get"), ops)

    def test_class_level_mapping_is_not_taken_from_method(self):
        # DocumentController 에는 클래스 레벨 매핑이 없다 → 메서드 레벨 "/hello" 가 base 가 되면 안 됨
        self.assertFalse(any(p.startswith("/hello/") for p in self.paths))

    def test_parameters_with_annotation_arguments(self):
        upload = self.paths["/api/v1/docs"]["post"]
        names = {(p["name"], p["in"]) for p in upload["parameters"]}
        self.assertEqual(names, {("file", "query"), ("parentId", "query")})

        delete = self.paths["/api/v1/docs/{documentId}"]["delete"]
        names = {(p["name"], p["in"]) for p in delete["parameters"]}
        self.assertEqual(names, {("documentId", "path"), ("X-Trace", "header")})

        search = self.paths["/api/v1/items/search"]["get"]
        self.assertEqual([p["name"] for p in search["parameters"]], ["q"])

        update = self.paths["/api/v1/items/{itemId}"]["put"]
        self.assertIn("requestBody", update)

    def test_servlet_types_are_not_parameters(self):
        login = self.paths["/api/v1/auth/login"]["post"]
        self.assertIn("requestBody", login)
        self.assertEqual(login.get("parameters", []), [])

    def test_test_sources_and_commented_mappings_are_excluded(self):
        self.assertNotIn("/test-only", self.paths)
        self.assertNotIn("/c/gone", self.paths)
        self.assertNotIn("/c/gone2", self.paths)
        self.assertIn("/c/kept", self.paths)

    def test_unresolved_paths_are_reported(self):
        unresolved = self.result["statistics"]["unresolved_paths"]
        self.assertEqual(len(unresolved), 1)
        self.assertEqual(unresolved[0]["function"], "broken")
        self.assertEqual(unresolved[0]["expression"], "UNKNOWN_CONSTANT")


class ConstantResolverTest(unittest.TestCase):
    def test_cycle_does_not_recurse_forever(self):
        files = [{"content": 'class A { static final String X = Y; static final String Y = X; }',
                  "relative_path": "A.java"}]
        index = gen._build_java_constant_index(files)
        self.assertIsNone(gen._resolve_java_string_expr("X", index, files[0]))

    def test_same_name_in_other_class_is_ambiguous_without_import(self):
        files = [
            {"content": 'class A { static final String P = "/a"; }', "relative_path": "A.java"},
            {"content": 'class B { static final String P = "/b"; }', "relative_path": "B.java"},
            {"content": 'class C { }', "relative_path": "C.java"},
        ]
        index = gen._build_java_constant_index(files)
        self.assertIsNone(gen._resolve_java_string_expr("P", index, files[2]))
        self.assertEqual(gen._resolve_java_string_expr("P", index, files[0]), "/a")
        self.assertEqual(gen._resolve_java_string_expr("B.P", index, files[2]), "/b")


if __name__ == "__main__":
    unittest.main()

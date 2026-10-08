"""
OpenAPI 문서 생성을 위한 함수들
"""
import os
import re
import json
import yaml
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger("OpenAPIGenerator")


def generate_go_openapi(
    project_path: str,
    output_format: str = "yaml",
    framework: str = "gin",
    include_examples: bool = True
) -> Dict[str, Any]:
    """
    Go 프로젝트에서 OpenAPI 문서 생성
    """
    try:
        logger.info(f"Go OpenAPI 문서 생성 시작 - 프로젝트: {project_path}")

        # 1. Go 파일들 스캔
        go_files = _scan_go_files(project_path)

        # 2. 구조체 분석
        structs = _parse_go_structs(go_files)

        # 3. HTTP 핸들러 분석
        handlers = _parse_go_handlers(go_files, framework)

        # 4. OpenAPI 스펙 구성
        openapi_spec = _create_base_spec()
        openapi_spec['info']['title'] = f"Go API ({framework})"

        # 스키마 추가
        for struct in structs:
            schema = _convert_go_struct_to_schema(struct, include_examples)
            openapi_spec['components']['schemas'][struct['name']] = schema

        # 경로 추가
        for handler in handlers:
            path_spec = _convert_go_handler_to_path(handler, include_examples)
            path = handler['path']
            method = handler['method'].lower()

            if path not in openapi_spec['paths']:
                openapi_spec['paths'][path] = {}
            openapi_spec['paths'][path][method] = path_spec

        # 5. 출력 형식 변환
        output = _format_output(openapi_spec, output_format)

        return {
            "status": "success",
            "language": "Go",
            "framework": framework,
            "project_path": project_path,
            "openapi_spec": output,
            "output_format": output_format,
            "statistics": {
                "go_files_scanned": len(go_files),
                "structs_found": len(structs),
                "handlers_found": len(handlers),
                "schemas_generated": len(openapi_spec['components']['schemas']),
                "paths_generated": len(openapi_spec['paths'])
            }
        }

    except Exception as e:
        logger.error(f"Go OpenAPI 생성 실패: {e}")
        return {
            "status": "error",
            "language": "Go",
            "project_path": project_path,
            "error": str(e),
            "error_type": type(e).__name__
        }


def generate_java_openapi(
    project_path: str,
    output_format: str = "yaml",
    framework: str = "spring",
    include_examples: bool = True
) -> Dict[str, Any]:
    """
    Java/Spring 프로젝트에서 OpenAPI 문서 생성
    """
    try:
        logger.info(f"Java OpenAPI 문서 생성 시작 - 프로젝트: {project_path}")

        # 1. Java 파일들 스캔
        java_files = _scan_java_files(project_path)

        # 2. Entity/DTO 클래스 분석
        entities = _parse_java_entities(java_files)

        # 3. REST 컨트롤러 분석
        controllers = _parse_java_controllers(java_files)

        # 4. OpenAPI 스펙 구성
        openapi_spec = _create_base_spec()
        openapi_spec['info']['title'] = f"Java API ({framework})"

        # 스키마 추가
        for entity in entities:
            schema = _convert_java_entity_to_schema(entity, include_examples)
            openapi_spec['components']['schemas'][entity['name']] = schema

        # 경로 추가
        for controller in controllers:
            for endpoint in controller['endpoints']:
                path_spec = _convert_java_endpoint_to_path(endpoint, include_examples)
                path = endpoint['full_path']
                method = endpoint['method'].lower()

                if path not in openapi_spec['paths']:
                    openapi_spec['paths'][path] = {}
                openapi_spec['paths'][path][method] = path_spec

        # 5. 출력 형식 변환
        output = _format_output(openapi_spec, output_format)

        return {
            "status": "success",
            "language": "Java",
            "framework": framework,
            "project_path": project_path,
            "openapi_spec": output,
            "output_format": output_format,
            "statistics": {
                "java_files_scanned": len(java_files),
                "entities_found": len(entities),
                "controllers_found": len(controllers),
                "unresolved_paths": [u for c in controllers for u in c.get('unresolved', [])],
                "schemas_generated": len(openapi_spec['components']['schemas']),
                "paths_generated": len(openapi_spec['paths'])
            }
        }

    except Exception as e:
        logger.error(f"Java OpenAPI 생성 실패: {e}")
        return {
            "status": "error",
            "language": "Java",
            "project_path": project_path,
            "error": str(e),
            "error_type": type(e).__name__
        }


# ===== 공통 헬퍼 함수들 =====

def _create_base_spec() -> Dict[str, Any]:
    """기본 OpenAPI 스펙 구조 생성"""
    return {
        "openapi": "3.0.0",
        "info": {
            "title": "Generated API Documentation",
            "version": "1.0.0",
            "description": "Auto-generated OpenAPI documentation"
        },
        "paths": {},
        "components": {
            "schemas": {}
        }
    }


def _format_output(openapi_spec: Dict, output_format: str) -> str:
    """OpenAPI 스펙을 지정된 형식으로 변환"""
    if output_format.lower() == "yaml":
        return yaml.dump(openapi_spec, default_flow_style=False, sort_keys=False)
    else:
        return json.dumps(openapi_spec, indent=2, ensure_ascii=False)


# ===== Go 관련 헬퍼 함수들 =====

def _scan_go_files(project_path: str) -> List[Dict]:
    """Go 파일들 스캔"""
    go_files = []

    if not os.path.exists(project_path):
        logger.warning(f"프로젝트 경로가 존재하지 않습니다: {project_path}")
        return go_files

    for root, dirs, files in os.walk(project_path):
        # 제외할 디렉토리들
        # 정렬: 실행 환경과 무관하게 동일한 스펙이 나오도록 순회 순서 고정
        dirs[:] = sorted(d for d in dirs if d not in ['vendor', '.git', 'node_modules', '.vscode', '.idea'])

        for file in sorted(files):
            if file.endswith('.go') and not file.endswith('_test.go'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        go_files.append({
                            'path': file_path,
                            'name': file,
                            'content': content,
                            'relative_path': os.path.relpath(file_path, project_path)
                        })
                except Exception as e:
                    logger.warning(f"Go 파일 읽기 실패: {file_path} - {e}")

    logger.info(f"Go 파일 {len(go_files)}개 스캔 완료")
    return go_files


def _parse_go_structs(go_files: List[Dict]) -> List[Dict]:
    """Go 구조체 파싱"""
    structs = []
    struct_pattern = r'type\s+(\w+)\s+struct\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}'

    for file_info in go_files:
        content = file_info['content']

        for match in re.finditer(struct_pattern, content, re.DOTALL):
            struct_name = match.group(1)
            struct_body = match.group(2)

            # 내부 구조체는 제외 (대문자로 시작하는 것만)
            if not struct_name[0].isupper():
                continue

            fields = _parse_go_struct_fields(struct_body)

            if fields:  # 필드가 있는 구조체만 추가
                structs.append({
                    'name': struct_name,
                    'fields': fields,
                    'file': file_info['relative_path']
                })

    logger.info(f"Go 구조체 {len(structs)}개 발견")
    return structs


def _parse_go_struct_fields(struct_body: str) -> List[Dict]:
    """Go 구조체 필드 파싱"""
    fields = []

    # 필드 패턴들
    patterns = [
        # Name Type `json:"name" example:"value"`
        r'(\w+)\s+(\*?[\w\[\]\.]+)\s+`([^`]+)`',
        # Name Type (태그 없음)
        r'(\w+)\s+(\*?[\w\[\]\.]+)\s*$'
    ]

    lines = struct_body.strip().split('\n')

    for line in lines:
        line = line.strip()
        if not line or line.startswith('//'):
            continue

        # 임베딩된 구조체 제외
        if ' ' not in line.strip():
            continue

        for pattern in patterns:
            match = re.match(pattern, line)
            if match:
                field_name = match.group(1)
                field_type = match.group(2)
                tags = match.group(3) if len(match.groups()) > 2 else ""

                # 대문자로 시작하는 public 필드만
                if not field_name[0].isupper():
                    continue

                # JSON 태그 파싱
                json_name = field_name.lower()
                example = None

                if tags:
                    json_match = re.search(r'json:"([^"]+)"', tags)
                    if json_match:
                        json_tag = json_match.group(1)
                        if json_tag != "-":  # json:"-" 제외
                            json_name = json_tag.split(',')[0]  # json:"name,omitempty"

                    example_match = re.search(r'example:"([^"]+)"', tags)
                    if example_match:
                        example = example_match.group(1)

                fields.append({
                    'name': field_name,
                    'type': field_type,
                    'json_name': json_name,
                    'example': example,
                    'required': 'omitempty' not in tags if tags else True
                })
                break

    return fields


def _parse_go_handlers(go_files: List[Dict], framework: str) -> List[Dict]:
    """Go HTTP 핸들러 파싱"""
    handlers = []

    # 프레임워크별 패턴
    patterns = {
        'gin': [
            r'(\w+)\.(\w+)\("([^"]+)",\s*(\w+)\)',  # r.GET("/path", handler)
            r'(\w+)\.(\w+)\("([^"]+)",\s*\w+\.\w+,\s*(\w+)\)'  # r.GET("/path", middleware, handler)
        ],
        'echo': [
            r'(\w+)\.(\w+)\("([^"]+)",\s*(\w+)\)',
        ],
        'fiber': [
            r'(\w+)\.(\w+)\("([^"]+)",\s*(\w+)\)',
        ],
        'chi': [
            r'(\w+)\.(\w+)\("([^"]+)",\s*(\w+)\)',
        ],
        'mux': [
            r'(\w+)\.HandleFunc\("([^"]+)",\s*(\w+)\)\.Methods\("(\w+)"\)',
        ]
    }

    framework_patterns = patterns.get(framework, patterns['gin'])

    for file_info in go_files:
        content = file_info['content']

        for pattern in framework_patterns:
            for match in re.finditer(pattern, content):
                if framework == 'mux':
                    router_var = match.group(1)
                    path = match.group(2)
                    handler_func = match.group(3)
                    method = match.group(4)
                else:
                    router_var = match.group(1)
                    method = match.group(2).upper()
                    path = match.group(3)
                    handler_func = match.group(4)

                # HTTP 메서드 정규화
                if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'HEAD']:
                    handlers.append({
                        'method': method.upper(),
                        'path': path,
                        'handler': handler_func,
                        'file': file_info['relative_path'],
                        'router': router_var
                    })

    logger.info(f"Go 핸들러 {len(handlers)}개 발견")
    return handlers


# ===== Java 관련 헬퍼 함수들 =====

def _scan_java_files(project_path: str) -> List[Dict]:
    """Java 파일들 스캔"""
    java_files = []

    if not os.path.exists(project_path):
        logger.warning(f"프로젝트 경로가 존재하지 않습니다: {project_path}")
        return java_files

    for root, dirs, files in os.walk(project_path):
        # 제외할 디렉토리들
        # 정렬: 실행 환경과 무관하게 동일한 스펙이 나오도록 순회 순서 고정
        dirs[:] = sorted(d for d in dirs if d not in ['target', '.git', 'node_modules', '.mvn', '.idea', '.vscode'])
        # src/test 의 테스트용 컨트롤러는 실제 API 가 아니므로 제외 (Maven/Gradle 표준 레이아웃)
        if os.path.basename(root) == 'src':
            dirs[:] = [d for d in dirs if d != 'test']

        for file in sorted(files):
            if file.endswith('.java'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        java_files.append({
                            'path': file_path,
                            'name': file,
                            'content': content,
                            'relative_path': os.path.relpath(file_path, project_path)
                        })
                except Exception as e:
                    logger.warning(f"Java 파일 읽기 실패: {file_path} - {e}")

    logger.info(f"Java 파일 {len(java_files)}개 스캔 완료")
    return java_files


def _parse_java_entities(java_files: List[Dict]) -> List[Dict]:
    """Java Entity/DTO 클래스 파싱"""
    entities = []

    for file_info in java_files:
        content = file_info['content']

        # @Entity, @Table, public class 패턴 찾기
        class_patterns = [
            r'@Entity.*?public\s+class\s+(\w+).*?\{(.*?)(?=\n\s*public\s+class|\n\s*@|\Z)',
            r'@Table.*?public\s+class\s+(\w+).*?\{(.*?)(?=\n\s*public\s+class|\n\s*@|\Z)',
            r'public\s+class\s+(\w+)(?:DTO|Entity|Model|Request|Response).*?\{(.*?)(?=\n\s*public\s+class|\n\s*@|\Z)'
        ]

        for pattern in class_patterns:
            for match in re.finditer(pattern, content, re.DOTALL | re.IGNORECASE):
                class_name = match.group(1)
                class_body = match.group(2)

                fields = _parse_java_fields(class_body)

                if fields:  # 필드가 있는 클래스만 추가
                    entities.append({
                        'name': class_name,
                        'fields': fields,
                        'file': file_info['relative_path'],
                        'is_entity': '@Entity' in content or '@Table' in content
                    })

    logger.info(f"Java Entity/DTO {len(entities)}개 발견")
    return entities


def _parse_java_fields(class_body: str) -> List[Dict]:
    """Java 클래스 필드 파싱"""
    fields = []

    # 필드 패턴들
    field_patterns = [
        # private Type fieldName;
        r'private\s+(\w+(?:<[^>]+>)?)\s+(\w+)\s*;',
        # @Column private Type fieldName;
        r'@\w+.*?private\s+(\w+(?:<[^>]+>)?)\s+(\w+)\s*;',
        # public Type fieldName; (DTO의 경우)
        r'public\s+(\w+(?:<[^>]+>)?)\s+(\w+)\s*;'
    ]

    lines = class_body.split('\n')

    for line in lines:
        line = line.strip()
        if not line or line.startswith('//') or line.startswith('/*'):
            continue

        # 메서드나 생성자 제외
        if '(' in line and ')' in line:
            continue

        for pattern in field_patterns:
            match = re.search(pattern, line)
            if match:
                field_type = match.group(1)
                field_name = match.group(2)

                # static final 상수 제외
                if 'static' in line or 'final' in line:
                    continue

                # 어노테이션 정보 파싱
                annotations = _parse_java_annotations(line)

                fields.append({
                    'name': field_name,
                    'type': field_type,
                    'json_name': field_name,  # Jackson은 기본적으로 필드명 사용
                    'annotations': annotations,
                    'required': '@NotNull' in line or '@NotEmpty' in line
                })
                break

    return fields


def _parse_java_annotations(line: str) -> List[str]:
    """Java 어노테이션 파싱"""
    annotations = []
    annotation_pattern = r'@(\w+)(?:\([^)]*\))?'

    for match in re.finditer(annotation_pattern, line):
        annotations.append(match.group(1))

    return annotations


# ===== Java 소스 토큰 헬퍼 (TASK-0007) =====
# 정규식만으로는 괄호 중첩·문자열 안의 쉼표/괄호를 다룰 수 없어, 문자열을 인식하는 최소 스캐너를 둔다.

_JAVA_MAPPING_ANNOTATION_RE = re.compile(r'@(Get|Post|Put|Delete|Patch|Request)Mapping\b')
_JAVA_STRING_CONST_RE = re.compile(
    r'\b(?:static\s+final|final\s+static)\s+String\s+(\w+)\s*=\s*((?:"(?:[^"\\]|\\.)*"|[^;"])+);'
)
_JAVA_TYPE_DECL_RE = re.compile(r'\b(?:class|interface|enum|record)\s+(\w+)')
_JAVA_STATIC_IMPORT_RE = re.compile(r'import\s+static\s+([\w.]+)\.(\w+|\*)\s*;')
_JAVA_METHOD_AFTER_ANNOTATIONS_RE = re.compile(
    r'\s*(?:@[\w.]+\s*(?:\((?:[^()"]|"(?:[^"\\]|\\.)*"|\([^()]*\))*\))?\s*)*'
    r'(?:(?:public|protected|private|static|final|synchronized|abstract|default)\s+)*'
    r'(?:<[^>]+>\s+)?'
    r'([\w.$<>\[\]?,\s]+?)\s+(\w+)\s*\('
)

# 어노테이션 없이 선언돼도 요청 파라미터가 아닌 프레임워크 주입 타입
_JAVA_FRAMEWORK_PARAM_TYPES = {
    'HttpServletRequest', 'HttpServletResponse', 'HttpSession', 'ServletRequest', 'ServletResponse',
    'Model', 'ModelMap', 'Principal', 'Authentication', 'BindingResult', 'Errors', 'Locale',
    'WebRequest', 'NativeWebRequest', 'ServerHttpRequest', 'ServerHttpResponse', 'ServerWebExchange',
}

_JAVA_PARAM_LOCATION = {
    'PathVariable': 'path',
    'RequestBody': 'body',
    'RequestHeader': 'header',
    'CookieValue': 'cookie',
    'RequestParam': 'query',
    'RequestPart': 'query',
    'ModelAttribute': 'query',
}


def _strip_java_comments(content: str) -> str:
    """주석 제거 (문자열 리터럴 안의 // 는 보존)"""
    out = []
    i, n = 0, len(content)
    while i < n:
        ch = content[i]
        if ch == '"' or ch == "'":
            j = i + 1
            while j < n and content[j] != ch:
                j += 2 if content[j] == '\\' else 1
            out.append(content[i:j + 1])
            i = j + 1
        elif content.startswith('//', i):
            j = content.find('\n', i)
            i = n if j == -1 else j
        elif content.startswith('/*', i):
            j = content.find('*/', i + 2)
            i = n if j == -1 else j + 2
        else:
            out.append(ch)
            i += 1
    return ''.join(out)


def _java_balanced(content: str, open_pos: int):
    """content[open_pos] 의 여는 괄호에 대응하는 닫는 괄호 위치 (문자열 인식). 없으면 -1"""
    pairs = {'(': ')', '{': '}', '[': ']'}
    stack = []
    i, n = open_pos, len(content)
    while i < n:
        ch = content[i]
        if ch == '"' or ch == "'":
            j = i + 1
            while j < n and content[j] != ch:
                j += 2 if content[j] == '\\' else 1
            i = j + 1
            continue
        if ch in pairs:
            stack.append(pairs[ch])
        elif stack and ch == stack[-1]:
            stack.pop()
            if not stack:
                return i
        i += 1
    return -1


def _java_split_top_level(text: str, sep: str) -> List[str]:
    """괄호·중괄호·제네릭·문자열 밖의 sep 로만 분리"""
    parts, depth, buf = [], 0, []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == '"' or ch == "'":
            j = i + 1
            while j < n and text[j] != ch:
                j += 2 if text[j] == '\\' else 1
            buf.append(text[i:j + 1])
            i = j + 1
            continue
        if ch in '({[<':
            depth += 1
        elif ch in ')}]>':
            depth -= 1
        if ch == sep and depth == 0:
            parts.append(''.join(buf).strip())
            buf = []
        else:
            buf.append(ch)
        i += 1
    tail = ''.join(buf).strip()
    if tail or parts:
        parts.append(tail)
    return parts


def _parse_java_annotation_args(args: str):
    """어노테이션 인자 → (positional 첫 값 또는 None, {이름: 표현식})"""
    positional, named = None, {}
    for part in _java_split_top_level(args, ','):
        match = re.match(r'^(\w+)\s*=(?!=)\s*(.+)$', part, re.DOTALL)
        if match:
            named[match.group(1)] = match.group(2).strip()
        elif part and positional is None:
            positional = part
    return positional, named


def _java_array_elements(expr: str) -> List[str]:
    """{A, B} → [A, B], 단일 표현식 → [expr]"""
    expr = expr.strip()
    if expr.startswith('{') and expr.endswith('}'):
        return [e for e in _java_split_top_level(expr[1:-1], ',') if e]
    return [expr]


def _unescape_java_string(literal: str) -> str:
    return literal[1:-1].replace('\\"', '"').replace('\\\\', '\\')


# ===== Java 문자열 상수 해석 =====

def _build_java_constant_index(java_files: List[Dict]) -> Dict[str, Any]:
    """프로젝트 전체 `static final String` 상수 색인"""
    index = {'by_class': {}, 'by_name': {}, 'class_file': {}, 'file_class': {}}
    for file_info in java_files:
        content = _strip_java_comments(file_info['content'])
        type_match = _JAVA_TYPE_DECL_RE.search(content)
        if not type_match:
            continue
        class_name = type_match.group(1)
        index['file_class'][file_info['relative_path']] = class_name
        index['class_file'].setdefault(class_name, file_info)
        constants = index['by_class'].setdefault(class_name, {})
        for match in _JAVA_STRING_CONST_RE.finditer(content):
            constants[match.group(1)] = match.group(2).strip()
            index['by_name'].setdefault(match.group(1), []).append(class_name)
    return index


def _resolve_java_constant(class_name: str, name: str, index: Dict, seen: set):
    key = (class_name, name)
    expr = index['by_class'].get(class_name, {}).get(name)
    if expr is None or key in seen:
        return None
    return _resolve_java_string_expr(expr, index, index['class_file'].get(class_name), seen | {key})


def _resolve_java_identifier(identifier: str, index: Dict, file_info: Optional[Dict], seen: set):
    segments = identifier.split('.')
    if len(segments) >= 2:
        # Path.API_DOCS 또는 com.example.Path.API_DOCS
        return _resolve_java_constant(segments[-2], segments[-1], index, seen)

    name = segments[0]
    if file_info is not None:
        own_class = index['file_class'].get(file_info['relative_path'])
        if own_class and name in index['by_class'].get(own_class, {}):
            return _resolve_java_constant(own_class, name, index, seen)

        content = file_info['content']
        for match in _JAVA_STATIC_IMPORT_RE.finditer(content):
            imported_class = match.group(1).split('.')[-1]
            if match.group(2) in (name, '*') and name in index['by_class'].get(imported_class, {}):
                return _resolve_java_constant(imported_class, name, index, seen)

    # 전역에서 유일하게 정의된 경우만 허용 (동명이의 상수는 추측하지 않음)
    owners = index['by_name'].get(name, [])
    values = {_resolve_java_constant(owner, name, index, seen) for owner in owners}
    if len(values) == 1:
        return values.pop()
    return None


def _resolve_java_string_expr(expr: str, index: Dict, file_info: Optional[Dict], seen: set = frozenset()):
    """"/a" + CONST + Cls.CONST 형태 문자열 표현식 해석. 해석 불가 시 None"""
    result = []
    for part in _java_split_top_level(expr, '+'):
        part = part.strip()
        while part.startswith('(') and _java_balanced(part, 0) == len(part) - 1:
            part = part[1:-1].strip()
        if len(part) >= 2 and part[0] == '"' and part[-1] == '"':
            result.append(_unescape_java_string(part))
        elif re.fullmatch(r'[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*', part):
            value = _resolve_java_identifier(part, index, file_info, set(seen))
            if value is None:
                return None
            result.append(value)
        else:
            return None
    return ''.join(result)


# ===== Java 컨트롤러 파싱 =====

def _find_java_mapping_annotations(content: str, start: int = 0, end: Optional[int] = None):
    """[(kind, args or None, annotation_end)]"""
    end = len(content) if end is None else end
    found = []
    for match in _JAVA_MAPPING_ANNOTATION_RE.finditer(content, start, end):
        pos = match.end()
        while pos < len(content) and content[pos] in ' \t':
            pos += 1
        args = None
        if pos < len(content) and content[pos] == '(':
            close = _java_balanced(content, pos)
            if close == -1:
                continue
            args = content[pos + 1:close]
            pos = close + 1
        found.append((match.group(1), args, pos))
    return found


def _java_mapping_path_exprs(args: Optional[str]) -> List[str]:
    if not args:
        return ['""']
    positional, named = _parse_java_annotation_args(args)
    expr = named.get('value') or named.get('path') or positional
    return _java_array_elements(expr) if expr else ['""']


def _join_java_paths(base: str, path: str) -> str:
    if path and not path.startswith('/'):
        path = '/' + path
    if base and not base.startswith('/'):
        base = '/' + base
    full = re.sub(r'/{2,}', '/', base + path).rstrip('/')
    return full or '/'


def _parse_java_controllers(java_files: List[Dict]) -> List[Dict]:
    """Java REST 컨트롤러 파싱 (상수·static import·다중 경로/메서드 지원)"""
    controllers = []
    index = _build_java_constant_index(java_files)

    for file_info in java_files:
        content = _strip_java_comments(file_info['content'])

        if '@RestController' not in content and '@Controller' not in content:
            continue

        class_match = re.search(r'\bclass\s+(\w+)', content)
        if not class_match:
            continue
        class_name = class_match.group(1)
        unresolved = []

        # 클래스 선언 이전의 @RequestMapping 만 클래스 레벨 기본 경로로 본다
        base_paths = ['']
        class_mappings = [m for m in _find_java_mapping_annotations(content, 0, class_match.start())
                          if m[0] == 'Request']
        if class_mappings:
            base_paths = []
            for expr in _java_mapping_path_exprs(class_mappings[-1][1]):
                value = _resolve_java_string_expr(expr, index, file_info)
                if value is None:
                    unresolved.append({'controller': class_name, 'function': None,
                                       'expression': expr, 'file': file_info['relative_path']})
                else:
                    base_paths.append(value)

        endpoints = _parse_java_endpoints(content, base_paths, class_match.end(), index, file_info,
                                          class_name, unresolved)

        if endpoints or unresolved:
            controllers.append({
                'name': class_name,
                'file': file_info['relative_path'],
                'base_path': base_paths[0] if base_paths else '',
                'endpoints': endpoints,
                'unresolved': unresolved,
            })

    logger.info(f"Java 컨트롤러 {len(controllers)}개 발견")
    return controllers


def _parse_java_endpoints(content: str, base_paths: List[str], body_start: int, index: Dict,
                          file_info: Dict, class_name: str, unresolved: List[Dict]) -> List[Dict]:
    """Java 엔드포인트 파싱"""
    endpoints = []

    for kind, args, annotation_end in _find_java_mapping_annotations(content, body_start):
        method_match = _JAVA_METHOD_AFTER_ANNOTATIONS_RE.match(content, annotation_end)
        if not method_match:
            continue
        function_name = method_match.group(2)

        if kind == 'Request':
            _, named = _parse_java_annotation_args(args or '')
            methods = re.findall(r'RequestMethod\.(\w+)', named.get('method', ''))
            if not methods:
                # method 미지정 @RequestMapping 은 모든 메서드에 매핑되어 스펙으로 표현하지 않는다
                continue
        else:
            methods = [kind]

        paren = method_match.end() - 1
        close = _java_balanced(content, paren)
        param_info = _parse_java_method_params(content[paren + 1:close]) if close != -1 else []

        for expr in _java_mapping_path_exprs(args):
            endpoint_path = _resolve_java_string_expr(expr, index, file_info)
            if endpoint_path is None:
                unresolved.append({'controller': class_name, 'function': function_name,
                                   'expression': expr, 'file': file_info['relative_path']})
                continue
            for base_path in base_paths:
                for method in methods:
                    endpoints.append({
                        'method': method.upper(),
                        'path': endpoint_path,
                        'full_path': _join_java_paths(base_path, endpoint_path),
                        'function': function_name,
                        'parameters': param_info,
                    })

    return endpoints


def _parse_java_method_params(params_str: str) -> List[Dict]:
    """Java 메서드 파라미터 정보 추출 (어노테이션 인자 내 쉼표/괄호 허용)"""
    params = []

    for part in _java_split_top_level(params_str, ','):
        annotations = {}
        rest = part.strip()
        while rest.startswith('@'):
            match = re.match(r'@([\w.]+)\s*', rest)
            name = match.group(1).split('.')[-1]
            rest = rest[match.end():]
            args = ''
            if rest.startswith('('):
                close = _java_balanced(rest, 0)
                args, rest = rest[1:close], rest[close + 1:]
            annotations[name] = args
            rest = rest.strip()
        rest = re.sub(r'^final\s+', '', rest)

        decl = re.match(r'^(.+?)\s+(\w+)$', rest, re.DOTALL)
        if not decl:
            continue
        param_type, param_name = re.sub(r'\s+', '', decl.group(1)), decl.group(2)

        location = next((_JAVA_PARAM_LOCATION[a] for a in annotations if a in _JAVA_PARAM_LOCATION), None)
        if location is None:
            if param_type.split('<')[0].split('.')[-1] in _JAVA_FRAMEWORK_PARAM_TYPES:
                continue
            location = 'query'

        # @RequestParam("file"), @PathVariable(name = "id") 처럼 명시된 이름 우선
        for annotation, args in annotations.items():
            if annotation in _JAVA_PARAM_LOCATION and args:
                positional, named = _parse_java_annotation_args(args)
                explicit = named.get('value') or named.get('name') or positional
                if explicit and explicit.startswith('"') and explicit.endswith('"'):
                    param_name = _unescape_java_string(explicit)

        params.append({
            'name': param_name,
            'type': param_type,
            'in': location,
        })

    return params


# ===== 변환 함수들 =====

def _convert_go_struct_to_schema(struct: Dict, include_examples: bool) -> Dict:
    """Go 구조체를 OpenAPI 스키마로 변환"""
    schema = {
        "type": "object",
        "properties": {},
        "required": []
    }

    for field in struct['fields']:
        prop = {
            "type": _go_type_to_openapi_type(field['type'])
        }

        # 배열 타입 처리
        if field['type'].startswith('[]'):
            prop = {
                "type": "array",
                "items": {
                    "type": _go_type_to_openapi_type(field['type'][2:])
                }
            }

        if include_examples and field['example']:
            prop["example"] = _convert_example_value(field['example'], prop["type"])

        schema["properties"][field['json_name']] = prop

        # 필수 필드 추가
        if field.get('required', True):
            schema["required"].append(field['json_name'])

    if not schema["required"]:
        del schema["required"]

    return schema


def _convert_java_entity_to_schema(entity: Dict, include_examples: bool) -> Dict:
    """Java Entity를 OpenAPI 스키마로 변환"""
    schema = {
        "type": "object",
        "properties": {},
        "required": []
    }

    for field in entity['fields']:
        prop = {
            "type": _java_type_to_openapi_type(field['type'])
        }

        # 제네릭 타입 처리
        if '<' in field['type']:
            if field['type'].startswith('List<') or field['type'].startswith('Set<'):
                inner_type = re.search(r'<([^>]+)>', field['type']).group(1)
                prop = {
                    "type": "array",
                    "items": {
                        "type": _java_type_to_openapi_type(inner_type)
                    }
                }

        schema["properties"][field['json_name']] = prop

        # 필수 필드 추가
        if field.get('required', False):
            schema["required"].append(field['json_name'])

    if not schema["required"]:
        del schema["required"]

    return schema


def _convert_go_handler_to_path(handler: Dict, include_examples: bool) -> Dict:
    """Go 핸들러를 OpenAPI 경로로 변환"""
    path_spec = {
        "summary": f"{handler['method']} {handler['path']}",
        "operationId": handler['handler'],
        "tags": [handler.get('router', 'default')],
        "responses": {
            "200": {
                "description": "Success",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object"
                        }
                    }
                }
            },
            "400": {
                "description": "Bad Request"
            },
            "500": {
                "description": "Internal Server Error"
            }
        }
    }

    # 경로 파라미터 추출
    path_params = re.findall(r':(\w+)', handler['path'])
    if path_params:
        path_spec["parameters"] = []
        for param in path_params:
            path_spec["parameters"].append({
                "name": param,
                "in": "path",
                "required": True,
                "schema": {"type": "string"}
            })

    return path_spec


def _convert_java_endpoint_to_path(endpoint: Dict, include_examples: bool) -> Dict:
    """Java 엔드포인트를 OpenAPI 경로로 변환"""
    path_spec = {
        "summary": f"{endpoint['method']} {endpoint['full_path']}",
        "operationId": endpoint['function'],
        "responses": {
            "200": {
                "description": "Success",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object"
                        }
                    }
                }
            },
            "400": {
                "description": "Bad Request"
            },
            "500": {
                "description": "Internal Server Error"
            }
        }
    }

    # 파라미터 추가
    if endpoint.get('parameters'):
        path_spec["parameters"] = []
        request_body = None

        for param in endpoint['parameters']:
            if param['in'] == 'body':
                request_body = {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object"
                            }
                        }
                    }
                }
            else:
                path_spec["parameters"].append({
                    "name": param['name'],
                    "in": param['in'],
                    "required": param['in'] == 'path',
                    "schema": {
                        "type": _java_type_to_openapi_type(param['type'])
                    }
                })

        if request_body:
            path_spec["requestBody"] = request_body

    return path_spec


# ===== 타입 변환 함수들 =====

def _go_type_to_openapi_type(go_type: str) -> str:
    """Go 타입을 OpenAPI 타입으로 변환"""
    # 포인터 제거
    if go_type.startswith('*'):
        go_type = go_type[1:]

    # 배열 제거 (별도 처리)
    if go_type.startswith('[]'):
        go_type = go_type[2:]

    type_mapping = {
        'string': 'string',
        'int': 'integer',
        'int8': 'integer',
        'int16': 'integer',
        'int32': 'integer',
        'int64': 'integer',
        'uint': 'integer',
        'uint8': 'integer',
        'uint16': 'integer',
        'uint32': 'integer',
        'uint64': 'integer',
        'float32': 'number',
        'float64': 'number',
        'bool': 'boolean',
        'time.Time': 'string',
        'interface{}': 'object',
        'map[string]interface{}': 'object'
    }

    return type_mapping.get(go_type, 'string')


def _java_type_to_openapi_type(java_type: str) -> str:
    """Java 타입을 OpenAPI 타입으로 변환"""
    type_mapping = {
        'String': 'string',
        'Integer': 'integer',
        'int': 'integer',
        'Long': 'integer',
        'long': 'integer',
        'Double': 'number',
        'double': 'number',
        'Float': 'number',
        'float': 'number',
        'Boolean': 'boolean',
        'boolean': 'boolean',
        'Date': 'string',
        'LocalDate': 'string',
        'LocalDateTime': 'string',
        'Instant': 'string',
        'BigDecimal': 'number',
        'Object': 'object'
    }

    return type_mapping.get(java_type, 'string')


def _convert_example_value(example_str: str, openapi_type: str):
    """예시 값을 적절한 타입으로 변환"""
    if openapi_type == 'integer':
        try:
            return int(example_str)
        except ValueError:
            return 0
    elif openapi_type == 'number':
        try:
            return float(example_str)
        except ValueError:
            return 0.0
    elif openapi_type == 'boolean':
        return example_str.lower() in ['true', '1', 'yes']
    else:
        return example_str
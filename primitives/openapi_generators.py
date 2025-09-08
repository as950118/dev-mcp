"""
OpenAPI 문서 생성을 위한 함수들
"""
import os
import re
import json
import yaml
import logging
from typing import Dict, Any, List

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
        dirs[:] = [d for d in dirs if d not in ['vendor', '.git', 'node_modules', '.vscode', '.idea']]

        for file in files:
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
        dirs[:] = [d for d in dirs if d not in ['target', '.git', 'node_modules', '.mvn', '.idea', '.vscode']]

        for file in files:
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


def _parse_java_controllers(java_files: List[Dict]) -> List[Dict]:
    """Java REST 컨트롤러 파싱"""
    controllers = []

    for file_info in java_files:
        content = file_info['content']

        # @RestController 또는 @Controller 체크
        if '@RestController' not in content and '@Controller' not in content:
            continue

        # 클래스명 추출
        class_match = re.search(r'public\s+class\s+(\w+)', content)
        class_name = class_match.group(1) if class_match else "Unknown"

        # @RequestMapping 기본 경로 찾기
        base_path = ""
        request_mapping_matches = re.findall(r'@RequestMapping\("([^"]+)"\)', content)
        if request_mapping_matches:
            base_path = request_mapping_matches[0]

        # 엔드포인트들 찾기
        endpoints = _parse_java_endpoints(content, base_path)

        if endpoints:
            controllers.append({
                'name': class_name,
                'file': file_info['relative_path'],
                'base_path': base_path,
                'endpoints': endpoints
            })

    logger.info(f"Java 컨트롤러 {len(controllers)}개 발견")
    return controllers


def _parse_java_endpoints(content: str, base_path: str) -> List[Dict]:
    """Java 엔드포인트 파싱"""
    endpoints = []

    # HTTP 메서드 매핑 패턴들
    mapping_patterns = [
        # @GetMapping("/path")
        r'@(Get|Post|Put|Delete|Patch)Mapping(?:\("([^"]+)"\))?\s+public\s+[\w<>]+\s+(\w+)\s*\(',
        # @RequestMapping(value="/path", method=RequestMethod.GET)
        r'@RequestMapping\([^)]*value\s*=\s*"([^"]+)"[^)]*method\s*=\s*RequestMethod\.(\w+)[^)]*\)\s+public\s+[\w<>]+\s+(\w+)\s*\('
    ]

    for pattern in mapping_patterns:
        for match in re.finditer(pattern, content):
            if 'RequestMapping' in pattern:
                # @RequestMapping 패턴
                endpoint_path = match.group(1)
                method = match.group(2).upper()
                function_name = match.group(3)
            else:
                # @GetMapping 등 패턴
                method = match.group(1).upper()
                endpoint_path = match.group(2) or ""
                function_name = match.group(3)

            # 전체 경로 구성
            full_path = (base_path + endpoint_path).replace('//', '/').rstrip('/')
            if not full_path:
                full_path = "/"

            # 파라미터 정보 추출
            param_info = _extract_java_method_params(content, function_name)

            endpoints.append({
                'method': method,
                'path': endpoint_path,
                'full_path': full_path,
                'function': function_name,
                'parameters': param_info
            })

    return endpoints


def _extract_java_method_params(content: str, function_name: str) -> List[Dict]:
    """Java 메서드 파라미터 정보 추출"""
    params = []

    # 메서드 시그니처 찾기
    method_pattern = rf'public\s+[\w<>]+\s+{function_name}\s*\(([^)]*)\)'
    match = re.search(method_pattern, content)

    if match:
        params_str = match.group(1).strip()
        if params_str:
            # 파라미터 파싱
            param_parts = [p.strip() for p in params_str.split(',')]
            for part in param_parts:
                # @PathVariable Long id, @RequestBody User user 등
                param_match = re.search(r'(?:@\w+(?:\([^)]*\))?\s+)?(\w+(?:<[^>]+>)?)\s+(\w+)', part)
                if param_match:
                    param_type = param_match.group(1)
                    param_name = param_match.group(2)

                    # 어노테이션 정보
                    annotation_type = "query"
                    if "@PathVariable" in part:
                        annotation_type = "path"
                    elif "@RequestBody" in part:
                        annotation_type = "body"
                    elif "@RequestParam" in part:
                        annotation_type = "query"

                    params.append({
                        'name': param_name,
                        'type': param_type,
                        'in': annotation_type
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
"""
프론트엔드 FSD 구조 생성기
"""
import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

logger = logging.getLogger("FrontendGenerator")

@dataclass
class EntityConfig:
    """엔티티 설정 정보"""
    name: str
    display_name: str
    api_path: str
    api_instance_type: str = "admin"  # admin, aws, ncp, monitoring, vmware, notification, cmp
    list_endpoint: Optional[str] = None
    detail_endpoint: Optional[str] = None
    list_request_params: Optional[Dict[str, Any]] = None
    detail_request_params: Optional[Dict[str, Any]] = None
    list_response_fields: Optional[List[str]] = None 
    detail_response_fields: Optional[List[str]] = None
    list_api: Optional[Dict[str, Any]] = None
    detail_api: Optional[Dict[str, Any]] = None
    list_response_structure: Optional[Dict[str, Any]] = None
    detail_response_structure: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        """초기화 후 기본값 설정"""
        if self.list_request_params is None:
            self.list_request_params = {
                "page": "number",
                "size": "number", 
                "search": "string",
                "status": "string"
            }
        if self.detail_response_fields is None:
            self.detail_response_fields = ["id", "name", "status", "createTime", "updateTime"]
        if self.list_response_structure is None:
            self.list_response_structure = {"data_path": "data", "wrapper_type": "array"}
        if self.detail_response_structure is None:
            self.detail_response_structure = {"data_path": "data", "wrapper_type": "object"}

class FrontendGenerator:
    """프론트엔드 FSD 구조 생성기"""
    
    def __init__(self, base_path: str):
        self.base_path = base_path
        self.relevant_docs = []  # 관련 표준 문서들
    
    def _get_api_instance_name(self, api_instance_type: str) -> str:
        """API 인스턴스 타입에 따른 인스턴스명 반환"""
        api_instance_mapping = {
            "admin": "adminApiInstance",
            "aws": "awsApiInstance", 
            "ncp": "ncpApiInstance",
            "monitoring": "monitoringApiInstance",
            "vmware": "vmwareApiInstance",
            "notification": "notificationApiInstance",
            "cmp": "cmpApiInstance"
        }
        return api_instance_mapping.get(api_instance_type, "adminApiInstance")
    
    def _to_kebab_case(self, name: str) -> str:
        """엔티티 이름을 kebab-case로 변환 (디렉토리/파일명용)"""
        import re
        # PascalCase나 camelCase를 kebab-case로 변환
        # 예: UserProfile -> user-profile, userProfile -> user-profile
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1-\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1-\2', s1).lower()
    
    def _to_camel_case(self, name: str) -> str:
        """엔티티 이름을 camelCase로 변환"""
        import re
        # kebab-case나 snake_case를 camelCase로 변환
        # 예: user-profile -> userProfile, user_profile -> userProfile
        components = re.split(r'[-_]', name)
        return components[0].lower() + ''.join(x.capitalize() for x in components[1:])
    
    def _to_pascal_case(self, name: str) -> str:
        """엔티티 이름을 PascalCase로 변환"""
        import re
        # kebab-case나 snake_case를 PascalCase로 변환
        # 예: user-profile -> UserProfile, user_profile -> UserProfile
        components = re.split(r'[-_]', name)
        return ''.join(x.capitalize() for x in components)
    
    def _extract_fields_from_swagger_schema(self, swagger_spec: Dict[str, Any], entity_name: str) -> List[str]:
        """스웨거 스키마에서 실제 필드들을 동적으로 추출"""
        schemas = swagger_spec.get('components', {}).get('schemas', {})
        
        # 엔티티 관련 스키마 찾기 - 더 포괄적인 패턴
        possible_schemas = [
            f"{entity_name.title()}Type",
            f"{entity_name.title()}Response", 
            f"{entity_name.title()}",
            f"Response{entity_name.title()}",
            f"{entity_name.title()}Item",
            f"{entity_name.title()}Dto",
            f"{entity_name.title()}Model",
            f"{entity_name.title()}Entity",
            f"{entity_name.title()}VO",
            f"{entity_name.title()}Info",
            f"{entity_name.title()}Detail",
            f"{entity_name.title()}List",
            f"{entity_name.title()}ListItem",
            f"{entity_name.title()}ResponseItem",
            f"{entity_name.title()}Data",
            f"{entity_name.title()}Result",
            f"{entity_name.title()}Info",
            f"{entity_name.title()}BasicInfo",
            f"{entity_name.title()}Summary"
        ]
        
        # 모든 스키마 이름을 소문자로 변환하여 검색
        entity_name_lower = entity_name.lower()
        for schema_name, schema in schemas.items():
            schema_name_lower = schema_name.lower()
            if (entity_name_lower in schema_name_lower or 
                schema_name_lower in entity_name_lower or
                schema_name in possible_schemas):
                properties = schema.get('properties', {})
                if properties:
                    logger.info(f"스키마 '{schema_name}'에서 {len(properties)}개 필드 발견")
                    return list(properties.keys())
        
        # 기본 필드들 반환 - 동적 필드 감지
        default_fields = [
            "id", "name", "description", "status", "createTime", "updateTime",
            "createdAt", "updatedAt", "createdBy", "updatedBy", "createUser", "updateUser",
            "createUserName", "updateUserName", "createdDate", "updatedDate",
            "title", "content", "type", "category", "priority", "level",
            "enabled", "active", "visible", "deleted", "archived",
            "version", "revision", "sequence", "order", "sort",
            "code", "value", "label", "text", "message", "note", "remark",
            "startTime", "endTime", "expireTime", "validFrom", "validTo",
            "owner", "ownerName", "manager", "managerName", "assignee", "assigneeName",
            # 동적 필드들 (특정 도메인별)
            "presetId", "resourceId", "itemId", "userId", "projectId", 
            "workspaceId", "clusterId", "nodeId", "serviceId", "templateId",
            "policyId", "ruleId", "configId", "settingId", "optionId"
        ]
        
        logger.warning(f"엔티티 '{entity_name}'에 대한 스키마를 찾지 못함. 기본 필드 사용")
        return default_fields
    
    def _extract_fields_from_api_response(self, swagger_spec: Dict[str, Any], api_info: Dict[str, Any]) -> List[str]:
        """API 응답에서 직접 필드들을 추출"""
        if not api_info:
            return []
        
        # API 경로에서 실제 operation 찾기
        path = api_info.get('path', '')
        method = api_info.get('method', 'GET')
        
        paths = swagger_spec.get('paths', {})
        path_item = paths.get(path, {})
        operation = path_item.get(method.lower(), {})
        
        if not operation:
            return []
        
        # 응답 스키마 찾기
        responses = operation.get('responses', {})
        success_response = responses.get('200', {})
        content = success_response.get('content', {})
        application_json = content.get('application/json', {})
        schema = application_json.get('schema', {})
        
        # 스키마 참조 해결
        if '$ref' in schema:
            ref_path = schema['$ref'].split('/')[-1]
            schemas = swagger_spec.get('components', {}).get('schemas', {})
            schema = schemas.get(ref_path, {})
        
        # 필드 추출
        fields = []
        
        # 직접 properties가 있는 경우
        if 'properties' in schema:
            fields.extend(schema['properties'].keys())
        
        # data 속성이 있는 경우 (일반적인 API 응답 패턴)
        elif 'properties' in schema.get('properties', {}).get('data', {}):
            data_schema = schema['properties']['data']
            if data_schema.get('type') == 'array':
                # 배열의 items 스키마에서 필드 추출
                items_schema = data_schema.get('items', {})
                if '$ref' in items_schema:
                    ref_path = items_schema['$ref'].split('/')[-1]
                    schemas = swagger_spec.get('components', {}).get('schemas', {})
                    items_schema = schemas.get(ref_path, {})
                fields.extend(items_schema.get('properties', {}).keys())
            else:
                # 단일 객체의 properties에서 필드 추출
                fields.extend(data_schema.get('properties', {}).keys())
        
        # items 속성이 있는 경우
        elif 'items' in schema:
            items_schema = schema['items']
            if '$ref' in items_schema:
                ref_path = items_schema['$ref'].split('/')[-1]
                schemas = swagger_spec.get('components', {}).get('schemas', {})
                items_schema = schemas.get(ref_path, {})
            fields.extend(items_schema.get('properties', {}).keys())
        
        # 필터링: 실제 데이터 필드만 유지 (data, total, items 등 제외)
        filtered_fields = []
        exclude_fields = {'data', 'total', 'totalCount', 'items', 'list', 'result', 'response', 'success', 'message', 'code'}
        
        for field in fields:
            if field not in exclude_fields:
                filtered_fields.append(field)
        
        logger.info(f"API 응답에서 {len(filtered_fields)}개 필드 추출: {filtered_fields[:5]}...")
        return filtered_fields
    
    def _get_field_type_from_swagger(self, swagger_spec: Dict[str, Any], field_name: str, entity_name: str) -> str:
        """스웨거 스키마에서 필드 타입을 동적으로 추출"""
        schemas = swagger_spec.get('components', {}).get('schemas', {})
        
        # 엔티티 관련 스키마 찾기
        possible_schemas = [
            f"{entity_name.title()}Type",
            f"{entity_name.title()}Response", 
            f"{entity_name.title()}",
            f"Response{entity_name.title()}",
            f"{entity_name.title()}Item"
        ]
        
        for schema_name in possible_schemas:
            if schema_name in schemas:
                schema = schemas[schema_name]
                properties = schema.get('properties', {})
                if field_name in properties:
                    field_schema = properties[field_name]
                    field_type = field_schema.get('type', 'string')
                    
                    # 타입 변환
                    if field_type == 'integer':
                        return 'number'
                    elif field_type == 'boolean':
                        return 'boolean'
                    elif field_type == 'array':
                        return 'any[]'
                    else:
                        return 'string'
        
        # 기본 타입 매핑 (동적 필드 감지)
        field_mappings = {
            # 기본 필드들
            "id": "string",
            "name": "string", 
            "description": "string",
            "status": "number",
            "createTime": "string",
            "updateTime": "string",
            "createUserId": "string",
            "updateUserId": "string",
            "createUser": "string",
            "updateUser": "string",
            "updateUserName": "string",
            "createdAt": "string",
            "updatedAt": "string",
            "title": "string",
            "content": "string",
            "category": "string",
            "priority": "number",
            "level": "number",
            "enabled": "boolean",
            "active": "boolean",
            "visible": "boolean",
            "deleted": "boolean",
            "archived": "boolean",
            "version": "string",
            "revision": "string",
            "sequence": "number",
            "order": "number",
            "sort": "number",
            "code": "string",
            "value": "string",
            "label": "string",
            "text": "string",
            "message": "string",
            "note": "string",
            "remark": "string",
            # 동적 ID 필드들 (모든 도메인 지원)
            "presetId": "string",
            "resourceId": "string",
            "itemId": "string",
            "userId": "string",
            "projectId": "string",
            "workspaceId": "string",
            "clusterId": "string",
            "nodeId": "string",
            "serviceId": "string",
            "templateId": "string",
            "policyId": "string",
            "ruleId": "string",
            "configId": "string",
            "settingId": "string",
            "optionId": "string",
            # 기타 도메인별 필드들
            "presetResourceTypeCd": "string",
            "regionCode": "string",
            "vpcId": "string",
            "subnetId": "string",
            "routeTableId": "string",
            "destination": "string",
            "target": "string",
            "type": "string",
            "state": "string"
        }
        
        return field_mappings.get(field_name, "string")
    
    def _get_primary_key_field(self, fields: List[str]) -> str:
        """기본 키 필드를 동적으로 감지"""
        if not fields:
            return "id"
        
        # 일반적인 기본 키 필드들 (우선순위 순)
        primary_key_candidates = [
            "id", "presetId", "resourceId", "itemId", "userId", "projectId", 
            "workspaceId", "clusterId", "nodeId", "serviceId", "templateId",
            "policyId", "ruleId", "configId", "settingId", "optionId"
        ]
        
        # 필드 목록에서 첫 번째로 발견되는 기본 키 반환
        for candidate in primary_key_candidates:
            if candidate in fields:
                return candidate
        
        # 기본 키가 없으면 첫 번째 필드 사용
        return fields[0]
    
    def _generate_type_fields(self, fields: List[str], swagger_spec: Dict[str, Any] = None, entity_name: str = "") -> str:
        """타입 필드들을 동적으로 생성"""
        logger.info(f"_generate_type_fields called with fields: {fields}")
        if not fields:
            fields = ["id", "name", "status", "createTime", "updateTime"]
        
        field_lines = []
        for field in fields:
            if swagger_spec and entity_name:
                field_type = self._get_field_type_from_swagger(swagger_spec, field, entity_name)
            else:
                # 기본 타입 매핑 (동적 필드 감지)
                field_mappings = {
                    # 기본 필드들
                    "id": "string",
                    "name": "string", 
                    "description": "string",
                    "status": "number",
                    "createTime": "string",
                    "updateTime": "string",
                    "createUserId": "string",
                    "updateUserId": "string",
                    "createUser": "string",
                    "updateUser": "string",
                    "updateUserName": "string",
                    "createdAt": "string",
                    "updatedAt": "string",
                    "title": "string",
                    "content": "string",
                    "category": "string",
                    "priority": "number",
                    "level": "number",
                    "enabled": "boolean",
                    "active": "boolean",
                    "visible": "boolean",
                    "deleted": "boolean",
                    "archived": "boolean",
                    "version": "string",
                    "revision": "string",
                    "sequence": "number",
                    "order": "number",
                    "sort": "number",
                    "code": "string",
                    "value": "string",
                    "label": "string",
                    "text": "string",
                    "message": "string",
                    "note": "string",
                    "remark": "string",
                    # 동적 ID 필드들 (모든 도메인 지원)
                    "presetId": "string",
                    "resourceId": "string",
                    "itemId": "string",
                    "userId": "string",
                    "projectId": "string",
                    "workspaceId": "string",
                    "clusterId": "string",
                    "nodeId": "string",
                    "serviceId": "string",
                    "templateId": "string",
                    "policyId": "string",
                    "ruleId": "string",
                    "configId": "string",
                    "settingId": "string",
                    "optionId": "string",
                    # 기타 도메인별 필드들
                    "presetResourceTypeCd": "string",
                    "regionCode": "string",
                    "vpcId": "string",
                    "subnetId": "string",
                    "routeTableId": "string",
                    "destination": "string",
                    "target": "string",
                    "type": "string",
                    "state": "string"
                }
                field_type = field_mappings.get(field, "string")
            
            field_lines.append(f"  {field}: {field_type};")
        
        return "\n".join(field_lines)
    
    def _generate_request_params(self, params: Dict[str, str]) -> str:
        """요청 파라미터들을 동적으로 생성"""
        logger.info(f"_generate_request_params called with params: {params}")
        if not params:
            params = {
                "page": "number",
                "size": "number", 
                "search": "string",
                "status": "string"
            }
        
        param_lines = []
        for param_name, param_type in params.items():
            optional = "?" if param_name not in ["page", "size"] else "?"
            param_lines.append(f"  {param_name}{optional}: {param_type};")
        
        return "\n".join(param_lines)
    
    def parse_swagger_for_list_detail(self, swagger_spec: Dict[str, Any]) -> List[EntityConfig]:
        """Swagger 스펙에서 목록/상세 API를 가진 엔티티들을 파싱"""
        entities = []
        paths = swagger_spec.get('paths', {})
        
        for path, path_item in paths.items():
            # 목록 API 찾기: GET /api/resource
            list_api = self._find_list_api(path, path_item)
            if not list_api:
                continue
            
            # 상세 API 찾기: GET /api/resource/{id}
            detail_api = self._find_detail_api(path, path_item)
            
            # 엔티티 이름 추출
            entity_name = self._extract_entity_name(path)
            if not entity_name:
                continue
            
            # 실제 필드들 동적 추출
            list_response_fields = self._extract_fields_from_swagger_schema(swagger_spec, entity_name)
            detail_response_fields = self._extract_fields_from_swagger_schema(swagger_spec, entity_name)
            
            # API 응답에서 직접 필드 추출 시도
            if list_api:
                api_fields = self._extract_fields_from_api_response(swagger_spec, list_api)
                if api_fields:
                    list_response_fields = api_fields
                    logger.info(f"API 응답에서 {len(api_fields)}개 필드 추출: {entity_name}")
            
            if detail_api:
                api_fields = self._extract_fields_from_api_response(swagger_spec, detail_api)
                if api_fields:
                    detail_response_fields = api_fields
                    logger.info(f"상세 API 응답에서 {len(api_fields)}개 필드 추출: {entity_name}")
            
            # API 응답 구조 감지
            list_response_structure = self._detect_api_response_structure(swagger_spec, list_api)
            detail_response_structure = self._detect_api_response_structure(swagger_spec, detail_api)
            
            entity = EntityConfig(
                name=entity_name,
                display_name=self._generate_display_name(entity_name),
                api_path=path,
                list_api=list_api,
                detail_api=detail_api,
                list_response_fields=list_response_fields,
                detail_response_fields=detail_response_fields
            )
            
            # 응답 구조 정보 추가
            entity.list_response_structure = list_response_structure
            entity.detail_response_structure = detail_response_structure
            
            entities.append(entity)
            logger.info(f"엔티티 파싱 완료: {entity_name}")
            logger.info(f"  - 목록 필드: {list_response_fields}")
            logger.info(f"  - 상세 필드: {detail_response_fields}")
            logger.info(f"  - 목록 API: {list_api.get('summary', 'N/A') if list_api else 'N/A'}")
            logger.info(f"  - 상세 API: {detail_api.get('summary', 'N/A') if detail_api else 'N/A'}")
        
        return entities
    
    def _find_list_api(self, path: str, path_item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """목록 조회 API 찾기"""
        get_operation = path_item.get('get')
        if not get_operation:
            return None
        
        # 목록 API 패턴 확인: 파라미터가 없거나 쿼리 파라미터만 있는 경우
        if '{' in path and '}' in path:
            return None  # 경로 파라미터가 있으면 목록 API가 아님
        
        return {
            'path': path,
            'method': 'GET',
            'summary': get_operation.get('summary', ''),
            'parameters': get_operation.get('parameters', [])
        }
    
    def _find_detail_api(self, path: str, path_item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """상세 조회 API 찾기"""
        get_operation = path_item.get('get')
        if not get_operation:
            return None
        
        # 상세 API 패턴 확인: {id} 파라미터가 있는 GET 요청
        if '{id}' not in path and '{resourceId}' not in path:
            return None
        
        return {
            'path': path,
            'method': 'GET',
            'summary': get_operation.get('summary', ''),
            'parameters': get_operation.get('parameters', [])
        }
    
    def _extract_entity_name(self, path: str) -> Optional[str]:
        """경로에서 엔티티 이름 추출"""
        # 패턴: /api/governance/presets -> presets
        # 패턴: /api/governance/policy -> policy
        
        segments = path.strip('/').split('/')
        if len(segments) < 2:
            return None
        
        last_segment = segments[-1]
        
        # {id} 같은 파라미터 제거
        if '{' in last_segment:
            if len(segments) >= 2:
                last_segment = segments[-2]
            else:
                return None
        
        # kebab-case를 camelCase로 변환 (route-tables -> routeTables)
        if '-' in last_segment:
            parts = last_segment.split('-')
            entity_name = parts[0] + ''.join(word.capitalize() for word in parts[1:])
        else:
            entity_name = last_segment
        
        # 복수형을 단수형으로 변환
        entity_name = self._singularize(entity_name)
        
        return entity_name
    
    def _singularize(self, word: str) -> str:
        """복수형을 단수형으로 변환"""
        if word.endswith('ies'):
            return word[:-3] + 'y'
        elif word.endswith('es'):
            return word[:-2]
        elif word.endswith('s'):
            return word[:-1]
        return word
    
    def _generate_display_name(self, entity_name: str) -> str:
        """엔티티 이름에서 표시 이름 생성"""
        import re
        words = re.findall(r'[A-Z][a-z]*|[a-z]+', entity_name)
        return ' '.join(word.capitalize() for word in words)
    
    def _generate_doc_references(self) -> str:
        """관련 문서 참조 정보 생성"""
        if not self.relevant_docs:
            return ""
        
        references = []
        for doc in self.relevant_docs:
            filename = doc.get('filename', '')
            if filename:
                # 파일명에서 문서 ID 추출 (예: MNRP-FE-11. FSD 구조 자동 생성 정책.md -> MNRP-FE-11)
                doc_id = filename.split('.')[0] if '.' in filename else filename
                references.append(f"\n * @reference {doc_id}")
        
        return ''.join(references)
    
    def _detect_api_response_structure(self, swagger_spec: Dict[str, Any], api_info: Dict[str, Any]) -> Dict[str, Any]:
        """API 응답 구조를 동적으로 감지"""
        if not api_info:
            return {"data_path": "data", "wrapper_type": "simple"}
        
        # 응답 스키마 찾기
        responses = api_info.get('responses', {})
        success_response = responses.get('200', {})
        content = success_response.get('content', {})
        application_json = content.get('application/json', {})
        schema = application_json.get('schema', {})
        
        # 스키마 참조 해결
        if '$ref' in schema:
            ref_path = schema['$ref'].split('/')[-1]
            schemas = swagger_spec.get('components', {}).get('schemas', {})
            schema = schemas.get(ref_path, {})
        
        # 응답 구조 분석
        properties = schema.get('properties', {})
        
        # 일반적인 응답 패턴들
        if 'data' in properties:
            data_property = properties['data']
            if data_property.get('type') == 'array':
                return {
                    "data_path": "data",
                    "wrapper_type": "array",
                    "has_pagination": 'total' in properties or 'totalCount' in properties
                }
            else:
                return {
                    "data_path": "data",
                    "wrapper_type": "object"
                }
        elif 'items' in properties:
            return {
                "data_path": "items",
                "wrapper_type": "array",
                "has_pagination": 'total' in properties
            }
        else:
            # 직접 응답
            return {
                "data_path": "root",
                "wrapper_type": "direct"
            }
    
    def _generate_data_access_code(self, response_structure: Dict[str, Any]) -> str:
        """응답 구조에 따른 데이터 접근 코드 생성"""
        if not response_structure:
            return "data?.data ?? []"
            
        data_path = response_structure.get("data_path", "data")
        wrapper_type = response_structure.get("wrapper_type", "array")
        
        if wrapper_type == "array":
            return f"data?.{data_path} ?? []"
        elif wrapper_type == "object":
            return f"data?.{data_path} ?? null"
        elif wrapper_type == "direct":
            return "data ?? null"
        else:
            return "data?.data ?? []"
    
    def generate_fsd_structure(self, entity: EntityConfig, package_path: str):
        """FSD 구조 생성"""
        created_files = []
        try:
            logger.info(f"generate_fsd_structure called with entity: {entity.name}, package_path: {package_path}")
            
            # 엔티티 설정 검증
            self._validate_entity_config(entity)
            
            # 패키지 경로 정규화 및 검증
            full_package_path = self._normalize_package_path(package_path)
            logger.info(f"Normalized package path: {full_package_path}")
            
            # 디렉토리 생성 (kebab-case 사용)
            self._create_directories(full_package_path, self._to_kebab_case(entity.name))
            
            # 파일 생성
            logger.info("Generating entity files...")
            created_files.extend(self._generate_entity_files(full_package_path, entity))
            
            logger.info("Generating feature files...")
            created_files.extend(self._generate_feature_files(full_package_path, entity))
            
            logger.info("Generating page files...")
            created_files.extend(self._generate_page_files(full_package_path, entity))
            
            # 생성된 파일 검증
            self._validate_generated_files(created_files)
            
            logger.info(f"FSD 구조 생성 완료: {entity.name}")
            
        except Exception as e:
            logger.error(f"FSD 구조 생성 실패: {e}")
            logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            
            # 생성된 파일들 롤백
            self._rollback_created_files(created_files)
            raise
    
    def _normalize_package_path(self, package_path: str) -> str:
        """패키지 경로 정규화 및 검증"""
        try:
            # 빈 경로 검증
            if not package_path or not package_path.strip():
                raise ValueError("패키지 경로가 비어있습니다")
            
            # 경로 정리
            package_path = package_path.strip()
            
            # 절대 경로인지 확인
            if os.path.isabs(package_path):
                # 절대 경로인 경우
                if package_path.endswith('/src') or package_path.endswith('\\src'):
                    full_path = package_path
                else:
                    full_path = os.path.join(package_path, 'src')
            else:
                # 상대 경로인 경우 base_path와 결합
                if package_path.endswith('/src') or package_path.endswith('\\src'):
                    full_path = os.path.join(self.base_path, package_path)
                else:
                    full_path = os.path.join(self.base_path, package_path, 'src')
            
            # 경로 정규화 (중복 구분자 제거, 상대 경로 해결)
            normalized_path = os.path.normpath(full_path)
            
            # 경로 검증
            if not normalized_path:
                raise ValueError("정규화된 경로가 비어있습니다")
            
            # 필요한 디렉토리 생성 (src 디렉토리까지)
            os.makedirs(normalized_path, exist_ok=True)
            
            # 상위 디렉토리 접근 방지
            if '..' in normalized_path.split(os.sep):
                raise ValueError("상위 디렉토리 접근은 허용되지 않습니다")
            
            logger.info(f"경로 정규화 완료: {package_path} -> {normalized_path}")
            return normalized_path
            
        except Exception as e:
            logger.error(f"경로 정규화 실패: {e}")
            raise ValueError(f"패키지 경로 처리 중 오류가 발생했습니다: {e}")
    
    def _validate_entity_config(self, entity: EntityConfig):
        """엔티티 설정 검증"""
        if not entity.name:
            raise ValueError("Entity name is required")
        
        if not entity.api_path:
            raise ValueError("API path is required")
        
        if not entity.detail_response_fields:
            logger.warning(f"No detail response fields for entity: {entity.name}")
    
    def _validate_generated_files(self, created_files: List[str]):
        """생성된 파일들 검증"""
        for file_path in created_files:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Generated file not found: {file_path}")
            
            # 파일 크기 검증
            if os.path.getsize(file_path) == 0:
                raise ValueError(f"Generated file is empty: {file_path}")
    
    def _rollback_created_files(self, created_files: List[str]):
        """생성된 파일들 롤백"""
        for file_path in created_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"Rolled back file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to rollback file {file_path}: {e}")
    
    def _create_directories(self, base_path: str, entity_name: str):
        """디렉토리 구조 생성"""
        directories = [
            f"entities/{entity_name}",
            f"entities/{entity_name}/api",
            f"entities/{entity_name}/model",
            f"features/{entity_name}",
            f"features/{entity_name}/ui",
            f"pages/{entity_name}",
            f"pages/{entity_name}/ui"
        ]
        
        for directory in directories:
            dir_path = os.path.join(base_path, directory)
            os.makedirs(dir_path, exist_ok=True)
    
    def _generate_entity_files(self, base_path: str, entity: EntityConfig):
        """엔티티 파일들 생성"""
        entity_name_kebab = self._to_kebab_case(entity.name)  # 디렉토리/파일명용
        entity_name_camel = self._to_camel_case(entity.name)  # 변수명용
        entity_name_pascal = self._to_pascal_case(entity.name)  # 타입명용
        
        # types.ts
        # 동적 필드 생성 (스웨거에서 추출)
        detail_fields = entity.detail_response_fields or ["id", "name", "status", "createTime", "updateTime"]
        
        # 요청 파라미터 타입 생성
        request_params = entity.list_request_params or {
            "page": "number",
            "size": "number", 
            "search": "string",
            "status": "string"
        }
        
        # 응답 구조에 따른 타입 생성
        list_response_structure = entity.list_response_structure or {"data_path": "data", "wrapper_type": "array"}
        detail_response_structure = entity.detail_response_structure or {"data_path": "data", "wrapper_type": "object"}
        
        # API 응답 래퍼 타입 생성 (실제 구현된 패턴 반영)
        list_response_type = f"""export interface {entity_name_pascal}ApiResponse {{
  returnCode: string;
  returnMessage: string;
  timestamp: string;
  data: {entity_name_pascal}Type[];
  totalPage?: number;
  totalCount?: number;
  pageSize?: number;
  currentPage?: number;
}}"""
        
        detail_response_type = f"""export interface {entity_name_pascal}DetailApiResponse {{
  returnCode: string;
  returnMessage: string;
  timestamp: string;
  data: {entity_name_pascal}Type;
}}"""
        
        # 관련 문서 정보 생성
        doc_references = self._generate_doc_references()
        
        types_content = f"""/**
 * {entity.display_name} 엔티티 타입 정의
 * 
 * @description OpenAPI/Swagger 명세 기반 자동 생성
 * @reference MNRP-FE-11: FSD 구조 자동 생성 정책{doc_references}
 */

// 엔티티 기본 타입
export interface {entity_name_pascal}Type {{
{self._generate_type_fields(detail_fields or ["id", "name", "status", "createTime", "updateTime"])}
}}

{list_response_type}

{detail_response_type}

// {entity.display_name} 목록 조회 요청 파라미터
export interface Get{entity_name_pascal}ListReqType {{
{self._generate_request_params(request_params or {"page": "number", "size": "number", "search": "string", "status": "string"})}
}}

// {entity.display_name} 상세 조회 요청 파라미터
export interface Get{entity_name_pascal}DetailReqType {{
  id: string;
}}
"""
        
        # index.ts
        index_content = f"""export {{ use{entity_name_pascal}Store }} from './model/use{entity_name_pascal}Store';
export {{
  useGet{entity_name_pascal}ListQuery,
  useGet{entity_name_pascal}DetailQuery,
}} from './api/useGet{entity_name_pascal}Query';
export {{ get{entity_name_pascal}SelectAll, get{entity_name_pascal}SelectOne }} from './api/index';
export type * from './types';
"""
        
        # api/index.ts
        api_index_content = f"""export * from './queryKeys';
export * from './useGet{entity_name_pascal}Query';
export * from './apiClient';
"""
        
        # api/queryKeys.ts
        query_keys_content = f"""/**
 * {entity.display_name} Query Keys 정의
 * 
 * @description React Query 캐시 키 관리
 * @reference MNRP-FE-11: FSD 구조 자동 생성 정책{doc_references}
 */

export const {entity_name_pascal.upper()}_QUERY_KEYS = {{
  list: (params?: Get{entity_name_pascal}ListReqType) => ['{entity_name_kebab}', 'list', params] as const,
  detail: (id: string) => ['{entity_name_kebab}', 'detail', id] as const,
}} as const;
"""
        
        # api/index.ts
        api_instance_name = self._get_api_instance_name(entity.api_instance_type)
        
        # API 경로 정리 (실제 구현된 패턴 반영)
        clean_api_path = entity.api_path
        if clean_api_path.startswith('/api'):
            clean_api_path = clean_api_path[4:]  # /api 제거
        if clean_api_path.startswith('/'):
            clean_api_path = clean_api_path[1:]  # 앞의 / 제거
        
        # 실제 구현된 엔드포인트 패턴 사용
        list_endpoint = entity.list_endpoint or f"/{clean_api_path}"
        detail_endpoint = entity.detail_endpoint or f"/{clean_api_path}/${{id}}"
        
        api_client_content = f"""/**
 * {entity.display_name} API 클라이언트
 * 
 * @description OpenAPI/Swagger 기반 자동 생성된 API 호출 함수
 * @reference MNRP-FE-11: FSD 구조 자동 생성 정책{doc_references}
 */

import {{ {api_instance_name} }} from '@shared-api';
import type {{ AxiosResponse }} from 'axios';
import type {{ 
  Get{entity_name_pascal}ListReqType,
  Get{entity_name_pascal}DetailReqType,
  {entity_name_pascal}ApiResponse,
  {entity_name_pascal}DetailApiResponse,
  {entity_name_pascal}Type
}} from '../types';

// API 엔드포인트 상수
export const {entity_name_pascal.upper()}_API_ENDPOINTS = {{
  list: '{list_endpoint}',
  detail: (id: string) => `{detail_endpoint}`,
}} as const;

// {entity.display_name} 목록 조회
export async function get{entity_name_pascal}SelectAll(
  params: Get{entity_name_pascal}ListReqType
): Promise<AxiosResponse<{entity_name_pascal}ApiResponse>> {{
  return await {api_instance_name}.get('{list_endpoint}', {{
    params,
  }});
}}

// {entity.display_name} 상세 조회
export async function get{entity_name_pascal}SelectOne(
  params: Get{entity_name_pascal}DetailReqType
): Promise<AxiosResponse<{entity_name_pascal}DetailApiResponse>> {{
  return await {api_instance_name}.get(
    {entity_name_pascal.upper()}_API_ENDPOINTS.detail(params.id)
  );
}};

export * from './queryKeys';
export * from './useGet{entity_name_pascal}Query';
"""
        
        # api/useGet{Entity}Query.ts
        query_hooks_content = f"""import {{ useQuery }} from '@tanstack/vue-query';
import {{ computed }} from 'vue';
import {{ {entity_name_pascal.upper()}_QUERY_KEYS }} from './queryKeys';
import {{ get{entity_name_pascal}SelectAll, get{entity_name_pascal}SelectOne }} from './index';
import type {{ 
  Get{entity_name_pascal}ListReqType, 
  Get{entity_name_pascal}DetailReqType,
  {entity_name_pascal}Type
}} from '../types';
import type {{ Ref }} from 'vue';

// {entity.display_name} 목록 조회
export const useGet{entity_name_pascal}ListQuery = (
  params: Ref<Get{entity_name_pascal}ListReqType>
) => {{
  return useQuery({{
    queryKey: {entity_name_pascal.upper()}_QUERY_KEYS.list(params.value),
    queryFn: async () => {{
      try {{
        const response = await get{entity_name_pascal}SelectAll(params.value);
        return response.data;
      }} catch (error) {{
        console.error('API 호출 실패:', error);
        throw error;
      }}
    }},
    select: (data) => data?.data ?? [],
    enabled: computed(() => true),
  }});
}};

// {entity.display_name} 상세 조회
export const useGet{entity_name_pascal}DetailQuery = (
  params: Ref<Get{entity_name_pascal}DetailReqType>
) => {{
  return useQuery({{
    queryKey: computed(() => {entity_name_pascal.upper()}_QUERY_KEYS.detail(params.value.id)),
    queryFn: async () => {{
      try {{
        const response = await get{entity_name_pascal}SelectOne(params.value);
        console.log('Detail API response:', response.data);
        return response.data;
      }} catch (error) {{
        console.error('Detail API 호출 실패:', error);
        throw error;
      }}
    }},
    select: (data) => {{
      console.log('Detail query select data:', data);
      return data;
    }},
    enabled: computed(() => !!params.value?.id),
  }});
}};
"""
        
        # model/use{Entity}Store.ts
        store_content = f"""/**
 * {entity.display_name} 상태 관리 스토어
 * 
 * @description Pinia를 이용한 엔티티 상태 관리
 * @reference MNRP-FE-11: FSD 구조 자동 생성 정책{doc_references}
 */

import {{ defineStore }} from 'pinia';
import {{ ref }} from 'vue';
import type {{ {entity_name_pascal}Type }} from '../types';

export const use{entity_name_pascal}Store = defineStore('{entity_name_kebab}', () => {{
  const selected{entity_name_pascal}Id = ref<string>('');
  const selected{entity_name_pascal} = ref<{entity_name_pascal}Type | null>(null);
  const isOpenSidePanel = ref(false);
  
  const setSelected{entity_name_pascal}Id = (id: string) => {{
    selected{entity_name_pascal}Id.value = id;
  }};
  
  const setSelected{entity_name_pascal} = ({entity_name_camel}: {entity_name_pascal}Type | null) => {{
    selected{entity_name_pascal}.value = {entity_name_camel};
  }};
  
  const openSidePanel = (id: string, {entity_name_camel}?: {entity_name_pascal}Type) => {{
    selected{entity_name_pascal}Id.value = id;
    if ({entity_name_camel}) {{
      selected{entity_name_pascal}.value = {entity_name_camel};
    }}
    isOpenSidePanel.value = true;
  }};
  
  const closeSidePanel = () => {{
    isOpenSidePanel.value = false;
    selected{entity_name_pascal}Id.value = '';
    selected{entity_name_pascal}.value = null;
  }};
  
  const toggleSidePanel = (open: boolean) => {{
    isOpenSidePanel.value = open;
    if (!open) {{
      selected{entity_name_pascal}Id.value = '';
      selected{entity_name_pascal}.value = null;
    }}
  }};
  
  return {{
    selected{entity_name_pascal}Id,
    selected{entity_name_pascal},
    isOpenSidePanel,
    setSelected{entity_name_pascal}Id,
    setSelected{entity_name_pascal},
    openSidePanel,
    closeSidePanel,
    toggleSidePanel,
  }};
}});
"""
        
        # 파일 쓰기
        files = {
            f"entities/{entity_name_kebab}/types.ts": types_content,
            f"entities/{entity_name_kebab}/index.ts": index_content,
            f"entities/{entity_name_kebab}/api/index.ts": api_client_content,
            f"entities/{entity_name_kebab}/api/queryKeys.ts": query_keys_content,
            f"entities/{entity_name_kebab}/api/useGet{entity_name_pascal}Query.ts": query_hooks_content,
            f"entities/{entity_name_kebab}/model/use{entity_name_pascal}Store.ts": store_content,
        }
        
        created_files = []
        for file_path, content in files.items():
            full_path = os.path.join(base_path, file_path)
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            created_files.append(full_path)
        
        return created_files
    
    def _generate_feature_files(self, base_path: str, entity: EntityConfig):
        """피처 파일들 생성"""
        entity_name = entity.name  # 기본 엔티티 이름
        entity_title = entity.name.title()  # 제목용 (첫 글자 대문자)
        entity_name_kebab = self._to_kebab_case(entity.name)  # 디렉토리/파일명용
        entity_name_camel = self._to_camel_case(entity.name)  # 변수명용
        entity_name_pascal = self._to_pascal_case(entity.name)  # 타입명용
        
        # 관련 문서 정보 생성
        doc_references = self._generate_doc_references()
        
        # index.ts
        index_content = f"""export {{ default as {entity_name_pascal}List }} from './ui/{entity_name_pascal}List.vue';
export {{ default as {entity_name_pascal}ListSidePanel }} from './ui/{entity_name_pascal}ListSidePanel.vue';
"""
        
        # ui/{Entity}List.vue
        list_vue_content = f"""<!--
  {entity.display_name} 목록 컴포넌트
  
  @description 목록 조회 및 필터링 기능을 제공하는 컴포넌트
  @reference MNRP-FE-11: FSD 구조 자동 생성 정책{doc_references}
-->
<template>
  <CmpListLayout>
    <template #leftPanel>
      <CmpTableFilter
        v-model="filtered{entity_name_pascal}List"
        :columns="{entity_name_camel}ListColumns"
        :data="safeData"
      />
    </template>
    <CmpTable
      :columns="{entity_name_camel}ListColumns"
      :data="safeFilteredData"
      :loading="isLoading || isFetching"
      :filter-buttons="filterButtons"
      :is-left-panel="true"
    >
      <template #bodyCell="{{ column, record }}">
        <!-- 목록/상세만 구현하므로 액션 버튼 제거 -->
      </template>
    </CmpTable>
  </CmpListLayout>
</template>

<script setup lang="ts">
import {{ useI18n }} from '@shared-common';
import {{ computed, ref, watchEffect }} from 'vue';
import {{ CmpIcons, CmpListLayout, CmpTable, CmpTableFilter }} from '@shared-ui';
import {{
  useGet{entity_name_pascal}ListQuery,
  use{entity_name_pascal}Store,
}} from '../../../entities/{entity_name_kebab}';
import type {{ Get{entity_name_pascal}ListReqType, {entity_name_pascal}Type }} from '../../../entities/{entity_name_kebab}/types';
import type {{ CmpTableColumnType, TypedFilterButton }} from '@shared-ui';

const {{ t }} = useI18n();

const queryParams = ref<Get{entity_name_pascal}ListReqType>({{}});

const {{
  data: rawData,
  isLoading,
  isFetching,
  refetch,
}} = useGet{entity_name_pascal}ListQuery(queryParams);

const data = computed(() => {{
  try {{
    // rawData가 없거나 undefined인 경우 즉시 빈 배열 반환
    if (!rawData.value || rawData.value === null || rawData.value === undefined) {{
      console.warn('rawData is null or undefined, returning empty array');
      return [];
    }}
    
    // 동적으로 감지된 API 응답 구조 사용
    const responseData = rawData.value;
    
    // 배열인 경우 직접 처리
    if (Array.isArray(responseData)) {{
      const filtered = responseData.filter(item => 
        item != null && 
        item !== undefined && 
        typeof item === 'object' && 
        !Array.isArray(item)
      );
      console.log(`Processed array data: ${{filtered.length}} items`);
      return filtered;
    }} 
    
    // 객체인 경우 data 필드 확인
    if (responseData && typeof responseData === 'object') {{
      // 다양한 응답 구조 지원
      const possibleDataFields = ['data', 'items', 'content', 'list', 'results', 'records'];
      
      for (const field of possibleDataFields) {{
        if (responseData[field] && Array.isArray(responseData[field])) {{
          const filtered = responseData[field].filter(item => 
            item != null && 
            item !== undefined && 
            typeof item === 'object' && 
            !Array.isArray(item)
          );
          console.log(`Processed ${{field}} field: ${{filtered.length}} items`);
          return filtered;
        }}
      }}
      
      // 응답 객체 자체가 데이터인 경우 (단일 객체)
      if (responseData.id || responseData.name || responseData.status) {{
        console.log('Single object response detected');
        return [responseData];
      }}
    }}
    
    console.warn('No valid data structure found, returning empty array');
    return [];
  }} catch (error) {{
    console.error('Error processing {{entity_name}} data:', error);
    console.error('rawData.value:', rawData.value);
    return [];
  }}
}});

// 이벤트 정의
const emit = defineEmits<{{
  selectItem: [item: {entity_name_pascal}Type];
}}>();

const {entity_name_camel}Store = use{entity_name_pascal}Store();
const {{ openSidePanel }} = {entity_name_camel}Store;

const filtered{entity_name_pascal}List = ref<{entity_name_pascal}Type[]>([]);

// 안전한 데이터 computed - CmpTable 호환성 강화
const safeData = computed(() => {{
  try {{
    // data.value가 없거나 유효하지 않은 경우 즉시 빈 배열 반환
    if (!data.value || !Array.isArray(data.value)) {{
      console.warn('data.value is not a valid array, returning empty array');
      return [];
    }}
    
    // 각 항목이 유효한 객체인지 확인하고 안전하게 필터링
    const validItems = data.value.filter(item => {{
      if (!item || item === null || item === undefined) {{
        return false;
      }}
      if (typeof item !== 'object') {{
        return false;
      }}
      if (Array.isArray(item)) {{
        return false;
      }}
      // 기본 필드가 있는지 확인 (id, name 등)
      return item.id !== undefined || item.name !== undefined || item.status !== undefined;
    }});
    
    console.log(`Safe data computed: ${{validItems.length}} valid items from ${{data.value.length}} total`);
    return validItems;
  }} catch (error) {{
    console.error('Error in safeData computed:', error);
    console.error('data.value:', data.value);
    return [];
  }}
}});

// 안전한 필터된 데이터 computed - CmpTable 호환성 강화
const safeFilteredData = computed(() => {{
  try {{
    // filteredList가 없거나 유효하지 않은 경우 원본 데이터 반환
    if (!filtered{entity_name_pascal}List.value || !Array.isArray(filtered{entity_name_pascal}List.value)) {{
      console.warn('filteredList is not valid, using safeData');
      return safeData.value || [];
    }}
    
    // 필터된 데이터도 유효성 검사
    const validFilteredItems = filtered{entity_name_pascal}List.value.filter(item => {{
      if (!item || item === null || item === undefined) {{
        return false;
      }}
      if (typeof item !== 'object') {{
        return false;
      }}
      if (Array.isArray(item)) {{
        return false;
      }}
      return item.id !== undefined || item.name !== undefined || item.status !== undefined;
    }});
    
    console.log(`Safe filtered data computed: ${{validFilteredItems.length}} valid items`);
    return validFilteredItems;
  }} catch (error) {{
    console.error('Error in safeFilteredData computed:', error);
    console.error('filteredList.value:', filtered{entity_name_pascal}List.value);
    return safeData.value || [];
  }}
}});

// 데이터 초기화 - 더 안전한 처리
watchEffect(() => {{
  try {{
    // safeData가 유효한 배열인지 확인
    if (safeData.value && Array.isArray(safeData.value) && safeData.value.length > 0) {{
      // 깊은 복사로 안전하게 복사
      const copiedData = safeData.value.map(item => {{
        try {{
          return {{ ...item }};
        }} catch (copyError) {{
          console.warn('Error copying item:', copyError);
          return item;
        }}
      }});
      
      filtered{entity_name_pascal}List.value = copiedData;
      console.log(`Initialized filtered list with ${{copiedData.length}} items`);
    }} else {{
      filtered{entity_name_pascal}List.value = [];
      console.log('Initialized filtered list as empty array');
    }}
  }} catch (error) {{
    console.error('Error initializing filtered list:', error);
    console.error('safeData.value:', safeData.value);
    filtered{entity_name_pascal}List.value = [];
  }}
}});

const filterButtons = ref<TypedFilterButton[]>([
  {{
    type: 'refresh',
    key: 'refresh',
    label: t('common.refresh'),
    onClick: async () => {{
      await refetch();
    }},
  }},
  {{
    type: 'download',
    key: 'download',
    label: t('common.list') + ' ' + t('common.download'),
  }},
  {{
    type: 'create',
    key: 'create',
    label: t('common.create'),
    onClick: () => {{
      // TODO: 생성 페이지로 이동
    }},
  }},
]);

const {entity_name_camel}ListColumns: CmpTableColumnType[] = [
  {{
    title: t('{entity_name_kebab}.{self._get_primary_key_field(entity.detail_response_fields)}') || '{self._get_primary_key_field(entity.detail_response_fields).title()}',
    dataIndex: '{self._get_primary_key_field(entity.detail_response_fields)}',
    type: 'link',
    typeOption: {{
      accent: true,
      onClick: (record: {entity_name_pascal}Type) => {{
        console.log('Primary key clicked:', record);
        emit('selectItem', record);
      }},
    }},
    sorter: true,
    searchFilter: true,
    width: '200px',
  }},
  {{
    title: t('{entity_name_kebab}.name') || 'Name',
    dataIndex: 'name',
    sorter: true,
    checkboxFilter: true,
    ellipsis: true,
  }},
  {{
    title: t('{entity_name_kebab}.description') || 'Description',
    dataIndex: 'description',
    sorter: true,
    checkboxFilter: true,
    ellipsis: true,
  }},
  {{
    title: t('{entity_name_kebab}.status') || 'Status',
    dataIndex: 'status',
    sorter: true,
    checkboxFilter: true,
    width: '100px',
  }},
  {{
    title: t('{entity_name_kebab}.createTime') || 'Created',
    dataIndex: 'createTime',
    type: 'datetime',
    sorter: true,
    width: '150px',
  }},
];
</script>
"""
        
        # ui/{Entity}Detail.vue
        detail_vue_content = f"""<template>
  <div class="{entity_name_kebab}-detail">
    <div v-if="isLoading" class="loading">로딩 중...</div>
    <div v-else-if="error" class="error">오류가 발생했습니다: {{ error }}</div>
    <div v-else-if="{entity_name_camel}Detail" class="detail-content">
      <div class="detail-header">
        <h2>{{ {entity_name_camel}Detail.name }}</h2>
        <span :class="['status-badge', {entity_name_camel}Detail.status]">
          {{ {entity_name_camel}Detail.status === 'active' ? '활성' : '비활성' }}
        </span>
      </div>
      
      <div class="detail-body">
        <div class="info-section">
          <h3>기본 정보</h3>
          <div class="info-grid">
            <div class="info-item">
              <label>ID:</label>
              <span>{{ {entity_name_camel}Detail?.{self._get_primary_key_field(entity.detail_response_fields)} || {entity_name_camel}Detail?.id }}</span>
            </div>
            <div class="info-item">
              <label>이름:</label>
              <span>{{ {entity_name_camel}Detail?.name }}</span>
            </div>
            <div class="info-item">
              <label>설명:</label>
              <span>{{ {entity_name_camel}Detail?.description }}</span>
            </div>
            <div class="info-item">
              <label>상태:</label>
              <span>{{ {entity_name_camel}Detail?.status }}</span>
            </div>
            <div class="info-item">
              <label>생성일:</label>
              <span>{{ formatDate({entity_name_camel}Detail?.createTime) }}</span>
            </div>
            <div class="info-item">
              <label>수정일:</label>
              <span>{{ formatDate({entity_name_camel}Detail?.updateTime) }}</span>
            </div>
            <div class="info-item">
              <label>수정자:</label>
              <span>{{ {entity_name_camel}Detail?.updateUserName }}</span>
            </div>
          </div>
        </div>
        
        <div class="description-section" v-if="{entity_name_camel}Detail.description">
          <h3>설명</h3>
          <p>{{ {entity_name_camel}Detail.description }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import {{ computed }} from 'vue';
import {{ useGet{entity_name_pascal}DetailQuery }} from '../../../entities/{entity_name_kebab}/api/useGet{entity_name_pascal}Query';
import {{ use{entity_name_pascal}Store }} from '../../../entities/{entity_name_kebab}/model/use{entity_name_pascal}Store';

const {entity_name_camel}Store = use{entity_name_pascal}Store();
const selected{entity_name_pascal}Id = computed(() => {entity_name_camel}Store.selected{entity_name_pascal}Id);

const {{ data: {entity_name_camel}DetailResponse, isLoading, error }} = useGet{entity_name_pascal}DetailQuery(selected{entity_name_pascal}Id);

const {entity_name_camel}Detail = computed(() => {{
  const response = {entity_name_camel}DetailResponse.value;
  if (!response) return null;

  // 다양한 응답 구조에 대응
  if (response && typeof response === 'object' && 'data' in response) {{
    return response.data;
  }}
  return response;
}});

const formatDate = (dateString: string | null | undefined) => {{
  if (!dateString) return '-';
  try {{
    return new Date(dateString).toLocaleDateString('ko-KR');
  }} catch (error) {{
    console.error('Date formatting error:', error);
    return dateString;
  }}
}};
</script>
"""
        
        # ui/{Entity}ListSidePanel.vue
        side_panel_content = f"""<template>
  <div class="{entity_name_kebab}-side-panel">
    <CmpAccordion
      :panels="panels"
      :active-key="['basic-info']"
      :use-native-collapse="false"
    >
      <template #basic-info>
        <section class="section">
          <div v-if="error" class="text-center py-8 text-red-500">
            <p>데이터를 불러오는 중 오류가 발생했습니다.</p>
            <p class="text-sm mt-2">{{ error.message }}</p>
          </div>
          <CmpDetailBasicInfo
            v-else
            :list="basicInfoList"
            :is-loading="isLoading || isFetching"
          />
        </section>
      </template>
      <template #details>
        <div class="p-4">
          <h3 class="text-lg font-semibold mb-4">상세 정보</h3>
          <div v-if="error" class="text-center py-8 text-red-500">
            <p>데이터를 불러오는 중 오류가 발생했습니다.</p>
            <p class="text-sm mt-2">{{ error.message }}</p>
          </div>
          <div v-else-if="isLoading || isFetching" class="text-center py-8">
            상세 정보 로딩 중...
          </div>
          <div v-else-if="!detailData?.data" class="text-center py-8 text-gray-500">
            선택된 아이템이 없습니다.
          </div>
          <div v-else class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="font-medium text-gray-700">ID:</label>
                <p class="text-gray-900">{{ detailData.data.{self._get_primary_key_field(entity.detail_response_fields)} || detailData.data.id || 'N/A' }}</p>
              </div>
              <div>
                <label class="font-medium text-gray-700">Name:</label>
                <p class="text-gray-900">{{ detailData.data.name || 'N/A' }}</p>
              </div>
              <div>
                <label class="font-medium text-gray-700">Status:</label>
                <p class="text-gray-900">
                  <span
                    :class="{{
                      'text-green-600': detailData.data.status === 1,
                      'text-red-600': detailData.data.status === 0,
                      'text-gray-600': detailData.data.status === undefined
                    }}"
                  >
                    {{ detailData.data.status === 1 ? '활성' : detailData.data.status === 0 ? '비활성' : 'N/A' }}
                  </span>
                </p>
              </div>
              <div>
                <label class="font-medium text-gray-700">Created:</label>
                <p class="text-gray-900">{{ detailData.data.createTime || 'N/A' }}</p>
              </div>
            </div>
            <div v-if="detailData.data.description">
              <label class="font-medium text-gray-700">Description:</label>
              <p class="text-gray-900">{{ detailData.data.description }}</p>
            </div>
          </div>
        </div>
      </template>
    </CmpAccordion>
  </div>
</template>

<script lang="ts" setup>
// Vue Core
import {{ useI18n }} from '@shared-common';
import {{ computed }} from 'vue';
import {{
  CmpAccordion,
  CmpDetailBasicInfo,
}} from '@shared-ui';
import {{
  useGet{entity_name_pascal}DetailQuery,
}} from '../../../entities/{entity_name_kebab}';
import type {{ Ref }} from 'vue';

const {{ t }} = useI18n();

// v-model로 {entity_name_kebab}-id를 받음
const {entity_name_camel}Id = defineModel<string>('{entity_name_kebab}Id') as Ref<string>;

// 선택된 아이템의 상세 정보를 가져오는 쿼리
const detailQueryParams = computed(() => ({{
  id: {entity_name_camel}Id.value || '',
}}));

const {{
  data: detailData,
  isLoading,
  isFetching,
  error,
}} = useGet{entity_name_pascal}DetailQuery(detailQueryParams);

// 디버깅을 위한 로그
console.log('SidePanel - {entity_name_camel}Id:', {entity_name_camel}Id.value);
console.log('SidePanel - detailData:', detailData.value);
console.log('SidePanel - isLoading:', isLoading.value);
console.log('SidePanel - error:', error.value);

const panels = computed(() => {{
  try {{
    const panelList = [
      {{
        key: 'basic-info',
        header: t('common.basic-info') || '기본 정보',
      }},
      {{
        key: 'details',
        header: t('{entity_name_kebab}.details') || '상세 정보',
      }},
    ];

    return panelList;
  }} catch (error) {{
    console.error('Error creating panels:', error);
    return [];
  }}
}});

// 기본 정보 리스트 (CmpDetailBasicInfo 컴포넌트 형식에 맞게 수정)
const basicInfoList = computed(() => {{
  const item = detailData.value?.data;
  if (!item) return [];

  return [
    {{
      key: {{
        title: t('{entity_name_kebab}.id') || 'ID',
      }},
      value: [
        {{
          type: 'text',
          text: item.{self._get_primary_key_field(entity.detail_response_fields)} || item.id || 'N/A',
        }},
      ],
    }},
    {{
      key: {{
        title: t('{entity_name_kebab}.name') || 'Name',
      }},
      value: [
        {{
          type: 'text',
          text: item.name || 'N/A',
        }},
      ],
    }},
    {{
      key: {{
        title: t('{entity_name_kebab}.description') || 'Description',
      }},
      value: [
        {{
          type: 'text',
          text: item.description || 'N/A',
        }},
      ],
    }},
    {{
      key: {{
        title: t('{entity_name_kebab}.status') || 'Status',
      }},
      value: [
        {{
          type: 'tag',
          tags: [
            {{
              color: item.status === 1 ? 'green' : item.status === 0 ? 'red' : 'gray',
              text: item.status === 1 ? '활성' : item.status === 0 ? '비활성' : 'N/A',
            }},
          ],
        }},
      ],
    }},
    {{
      key: {{
        title: t('{entity_name_kebab}.createTime') || 'Created',
      }},
      value: [
        {{
          type: 'text',
          text: item.createTime || 'N/A',
        }},
      ],
    }},
    {{
      key: {{
        title: t('{entity_name_kebab}.updateTime') || 'Updated',
      }},
      value: [
        {{
          type: 'text',
          text: item.updateTime || 'N/A',
        }},
      ],
    }},
  ];
}});

</script>

<style scoped lang="scss">
.section {{
  padding: 1rem;
}}
</style>
"""
        
        # 파일 쓰기
        files = {
            f"features/{entity_name_kebab}/index.ts": index_content,
            f"features/{entity_name_kebab}/ui/{entity_name_pascal}List.vue": list_vue_content,
            f"features/{entity_name_kebab}/ui/{entity_name_pascal}ListSidePanel.vue": side_panel_content,
            f"features/{entity_name_kebab}/ui/{entity_name_pascal}Detail.vue": detail_vue_content,
        }
        
        created_files = []
        for file_path, content in files.items():
            full_path = os.path.join(base_path, file_path)
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            created_files.append(full_path)
        
        # 라우터 등록
        self._register_router(base_path, entity)
        
        return created_files
    
    def _register_router(self, base_path: str, entity: EntityConfig):
        """라우터에 엔티티 라우트 등록"""
        try:
            pages_index_path = os.path.join(base_path, 'pages', 'index.ts')
            
            if not os.path.exists(pages_index_path):
                logger.warning(f"pages/index.ts 파일이 없습니다: {pages_index_path}")
                return
            
            # 기존 파일 읽기
            with open(pages_index_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            entity_name_kebab = self._to_kebab_case(entity.name)
            entity_name_pascal = self._to_pascal_case(entity.name)
            
            # import 추가
            import_line = f"import {{ {entity_name_pascal}Routes }} from './{entity_name_kebab}';"
            
            if import_line not in content:
                # import 섹션 찾기
                import_end = content.find('import type { RouteRecordRaw }')
                if import_end != -1:
                    content = content[:import_end] + import_line + '\n' + content[import_end:]
                else:
                    # 첫 번째 import 앞에 추가
                    first_import = content.find('import {')
                    if first_import != -1:
                        content = content[:first_import] + import_line + '\n' + content[first_import:]
            
            # 라우트 배열에 추가
            route_line = f"      ...{entity_name_pascal}Routes,"
            
            if route_line not in content:
                # children 배열 찾기
                children_start = content.find('children: [')
                if children_start != -1:
                    children_start = content.find('[', children_start)
                    # 마지막 라우트 뒤에 추가
                    last_route = content.rfind('Routes,')
                    if last_route != -1:
                        insert_pos = content.find('\n', last_route)
                        content = content[:insert_pos] + '\n' + route_line + content[insert_pos:]
            
            # 파일 쓰기
            with open(pages_index_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"라우터에 {entity_name_pascal}Routes 등록 완료")
            
        except Exception as e:
            logger.error(f"라우터 등록 실패: {e}")
    
    def _generate_page_files(self, base_path: str, entity: EntityConfig):
        """페이지 파일들 생성"""
        entity_name = entity.name  # 기본 엔티티 이름
        entity_title = entity.name.title()  # 제목용 (첫 글자 대문자)
        entity_name_kebab = self._to_kebab_case(entity.name)  # 디렉토리/파일명용
        entity_name_camel = self._to_camel_case(entity.name)  # 변수명용
        entity_name_pascal = self._to_pascal_case(entity.name)  # 타입명용
        
        # 관련 문서 정보 생성
        doc_references = self._generate_doc_references()
        
        # index.ts
        index_content = f"""/**
 * {entity.display_name} 라우트 정의
 * 
 * @description FSD 아키텍처 기반 페이지 라우트 설정
 * @reference MNRP-FE-11: FSD 구조 자동 생성 정책{doc_references}
 */

import type {{ RouteRecordRaw }} from 'vue-router';

/**
 * - 모든 Page Route는 기본적으로 LazyLoading을 사용합니다.
 *  https://router.vuejs.org/guide/advanced/lazy-loading
 * - Pages 내부의 .vue파일들은 반드시 routes 배열 내부에 참조되며, 다른 곳에서 import하지 않습니다.
 */
const {entity_name_pascal}Routes: Array<RouteRecordRaw> = [
  {{
    path: '{entity_name_kebab}',
    name: 'Cmp{entity_name_pascal}ListPage',
    component: () => import('./ui/{entity_name_pascal}ListPage.vue'),
    meta: {{
      title: '{entity_name_pascal} Management',
      requiresAuth: true,
      roles: ['ROOT', 'ADMIN'],
    }},
  }},
];

export {{ {entity_name_pascal}Routes }};
"""
        
        # ui/{Entity}ListPage.vue
        list_page_content = f"""<!--
  {entity.display_name} 목록 페이지
  
  @description 목록 조회와 상세 정보 사이드 패널을 관리하는 페이지
  @reference MNRP-FE-10: FSD 구조 자동 생성 정책
-->
<template>
  <TheTabLayout :tab-list="tabItems">
    <template #default="{{ activeKey }}">
      <{entity_name_pascal}List
        v-if="activeKey === 'list'"
        :columns="{entity_name_camel}Columns"
        @select-item="handleSelectItem"
      />
    </template>
    <template #rightPanel="{{ activeKey }}">
      <CmpPushSidePanel
        v-if="activeKey === 'list'"
        v-model:is-open="isPanelOpen"
        :title="'{entity.display_name} 상세'"
      >
        <{entity_name_pascal}ListSidePanel
          v-model:{entity_name_kebab}-id="selectedId"
        />
      </CmpPushSidePanel>
    </template>
  </TheTabLayout>
</template>

<script setup lang="ts">
import {{ useI18n }} from '@shared-common';
import {{ CmpPushSidePanel, TheTabLayout }} from '@shared-ui';
import {{ ref, watch }} from 'vue';
import {{ {entity_name_pascal}List, {entity_name_pascal}ListSidePanel }} from '../../../features/{entity_name_kebab}';
import type {{ CmpTableColumnType }} from '@shared-ui';

const {{ t }} = useI18n();

const isPanelOpen = ref(false); // 명시적으로 false로 설정
const selectedId = ref('');

// 아이템 선택 핸들러
const handleSelectItem = (item: any) => {{
  console.log('Item selected:', item);
  // 동적으로 기본 키 필드 감지하여 사용
  const primaryKey = '{self._get_primary_key_field(entity.detail_response_fields)}';
  selectedId.value = item[primaryKey] || item.id || item.name; // 기본 키 우선, 없으면 id, 그 다음 name
  isPanelOpen.value = true;
  console.log('Panel opened, isPanelOpen:', isPanelOpen.value);
}};

// 패널 상태 변화 감지
watch(isPanelOpen, (newValue, oldValue) => {{
  console.log('Panel state changed:', {{ oldValue, newValue }});
}}, {{ immediate: true }});

// 탭 아이템 정의
const tabItems = [
  {{
    key: 'list',
    tab: t('{entity_name_kebab}.list') || '{entity.display_name}',
    disabled: false,
  }},
];

// {entity.display_name} 컬럼 정의
const {entity_name_camel}Columns: CmpTableColumnType[] = [
  {{
    title: t('{entity_name_kebab}.{self._get_primary_key_field(entity.detail_response_fields)}') || '{self._get_primary_key_field(entity.detail_response_fields).title()}',
    dataIndex: '{self._get_primary_key_field(entity.detail_response_fields)}',
    type: 'link',
    width: '200px',
    typeOption: {{
      accent: true,
      onClick: (record: any) => {{
        console.log('Primary key clicked:', record);
        handleSelectItem(record);
      }},
    }},
    sorter: true,
    searchFilter: true,
  }},
  {{
    title: t('{entity_name_kebab}.name') || 'Name',
    dataIndex: 'name',
    sorter: true,
    checkboxFilter: true,
    ellipsis: true,
  }},
  {{
    title: t('{entity_name_kebab}.description') || 'Description',
    dataIndex: 'description',
    sorter: true,
    checkboxFilter: true,
    ellipsis: true,
  }},
  {{
    title: t('{entity_name_kebab}.status') || 'Status',
    dataIndex: 'status',
    sorter: true,
    checkboxFilter: true,
    width: '100px',
  }},
  {{
    title: t('{entity_name_kebab}.createTime') || 'Created',
    dataIndex: 'createTime',
    type: 'datetime',
    sorter: true,
    width: '150px',
  }},
];
</script>
<style scoped lang="scss"></style>
"""
        
        # 파일 쓰기
        files = {
            f"pages/{entity_name_kebab}/index.ts": index_content,
            f"pages/{entity_name_kebab}/ui/{entity_name_pascal}ListPage.vue": list_page_content,
        }
        
        created_files = []
        for file_path, content in files.items():
            full_path = os.path.join(base_path, file_path)
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            created_files.append(full_path)
        
        return created_files



def generate_frontend_from_swagger(swagger_spec: Dict[str, Any], package_path: str, base_path: str = "") -> Dict[str, Any]:
    """Swagger 스펙에서 프론트엔드 코드 생성"""
    generator = FrontendGenerator(base_path or os.getcwd())
    entities = generator.parse_swagger_for_list_detail(swagger_spec)
    
    generated_entities = []
    for entity in entities:
        try:
            generator.generate_fsd_structure(entity, package_path)
            generated_entities.append({
                "name": entity.name,
                "display_name": entity.display_name,
                "api_path": entity.api_path,
                "list_api": entity.list_api.summary if entity.list_api else None,
                "detail_api": entity.detail_api.summary if entity.detail_api else None
            })
        except Exception as e:
            logger.error(f"엔티티 {entity.name} 생성 실패: {e}")
            continue
    
    return {
        "status": "success",
        "generated_entities": generated_entities,
        "package_path": package_path
    }

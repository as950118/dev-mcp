"""
프론트엔드 FSD 구조 생성기 - 간소화된 분석 기반 동적 생성
"""
import os
import json
import logging
import glob
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

logger = logging.getLogger("FrontendGenerator")

@dataclass
class ProjectInfo:
    """프로젝트 기본 정보"""
    fsd_pattern: str = "standard-fsd"
    ui_library: str = "cmp-ui"
    src_path: str = "src"
    naming_style: str = "kebab-case"

@dataclass
class EntityConfig:
    """엔티티 설정 정보"""
    name: str
    display_name: str
    api_path: str
    api_instance_type: str = "admin"
    fields: List[str] = None
    
    def __post_init__(self):
        if self.fields is None:
            self.fields = ["id", "name", "status", "createTime", "updateTime"]

class ProjectAnalyzer:
    """간소화된 프로젝트 분석기"""
    
    def __init__(self, project_path: str):
        self.project_path = project_path
    
    def analyze(self) -> ProjectInfo:
        """프로젝트 기본 정보 분석"""
        logger.info(f"프로젝트 분석 시작: {self.project_path}")
        
        fsd_pattern = self._detect_fsd_pattern()
        ui_library = self._detect_ui_library()
        naming_style = self._detect_naming_style()
        
        return ProjectInfo(
            fsd_pattern=fsd_pattern,
            ui_library=ui_library,
            src_path=self._find_src_path(),
            naming_style=naming_style
        )
    
    def _detect_fsd_pattern(self) -> str:
        """FSD 패턴 간단 감지"""
        src_path = os.path.join(self.project_path, "src")
        if not os.path.exists(src_path):
            return "standard-fsd"  # 기본값
        
        # 핵심 디렉토리만 확인
        has_entities = os.path.exists(os.path.join(src_path, "entities"))
        has_features = os.path.exists(os.path.join(src_path, "features"))
        has_pages = os.path.exists(os.path.join(src_path, "pages"))
        
        if has_entities and has_features and has_pages:
            return "standard-fsd"
        elif has_features and has_pages:
            return "simplified-fsd"
        else:
            return "standard-fsd"  # 기본값으로 fallback
    
    def _detect_ui_library(self) -> str:
        """UI 라이브러리 간단 감지"""
        package_json_path = os.path.join(self.project_path, "package.json")
        if os.path.exists(package_json_path):
            try:
                with open(package_json_path, 'r', encoding='utf-8') as f:
                    package_data = json.load(f)
                    dependencies = {**package_data.get("dependencies", {}), **package_data.get("devDependencies", {})}
                    
                    # 주요 UI 라이브러리만 확인
                    if "@shared-ui" in dependencies:
                        return "cmp-ui"
                    elif "ant-design-vue" in dependencies:
                        return "antd"
                    elif "element-plus" in dependencies:
                        return "element-plus"
            except Exception:
                pass
        
        return "cmp-ui"  # 기본값
    
    def _detect_naming_style(self) -> str:
        """네이밍 스타일 간단 감지"""
        src_path = os.path.join(self.project_path, "src")
        if not os.path.exists(src_path):
            return "kebab-case"
        
        # Vue 파일들에서 파일명 패턴 확인
        vue_files = glob.glob(os.path.join(src_path, "**/*.vue"), recursive=True)
        kebab_count = 0
        pascal_count = 0
        
        for file_path in vue_files[:5]:  # 처음 5개 파일만 확인
            filename = os.path.basename(file_path, '.vue')
            if '-' in filename:
                kebab_count += 1
            elif filename[0].isupper():
                pascal_count += 1
        
        return "kebab-case" if kebab_count >= pascal_count else "PascalCase"
    
    def _find_src_path(self) -> str:
        """src 경로 찾기"""
        possible_paths = ["src", "app", "lib"]
        for path in possible_paths:
            if os.path.exists(os.path.join(self.project_path, path)):
                return path
        return "src"  # 기본값

class FrontendGenerator:
    """간소화된 프론트엔드 생성기"""
    
    def __init__(self, project_path: str):
        self.project_path = project_path
        self.project_info = None
    
    def generate_fsd_structure(self, entity: EntityConfig) -> List[str]:
        """FSD 구조 생성"""
        logger.info(f"FSD 구조 생성 시작: {entity.name}")
        
        # 프로젝트 분석
        analyzer = ProjectAnalyzer(self.project_path)
        self.project_info = analyzer.analyze()
        
        # 디렉토리 생성
        created_files = []
        src_path = os.path.join(self.project_path, self.project_info.src_path)
        
        created_files.extend(self._create_fsd_structure(src_path, entity))
        
        logger.info(f"FSD 구조 생성 완료: {len(created_files)}개 파일 생성")
        return created_files
    
    def _create_fsd_structure(self, src_path: str, entity: EntityConfig) -> List[str]:
        """FSD 구조 생성 - 프로젝트 패턴에 따라 동적 생성"""
        created_files = []
        entity_name_kebab = self._to_kebab_case(entity.name)
        
        # 기존 구조 분석하여 디렉토리 생성
        directories = self._analyze_existing_structure(src_path, entity_name_kebab)
        
        for directory in directories:
            dir_path = os.path.join(src_path, directory)
            os.makedirs(dir_path, exist_ok=True)
        
        # 핵심 파일들만 생성
        created_files.extend(self._create_core_files(src_path, entity))
        
        return created_files
    
    def _analyze_existing_structure(self, src_path: str, entity_name_kebab: str) -> List[str]:
        """기존 구조 분석하여 디렉토리 결정"""
        directories = []
        
        # 기존 디렉토리 구조 분석
        existing_dirs = [d for d in os.listdir(src_path) if os.path.isdir(os.path.join(src_path, d))]
        
        # 기존 패턴에 맞춰 디렉토리 생성
        for existing_dir in existing_dirs:
            if existing_dir in ["entities", "features", "pages", "components", "views"]:
                if existing_dir == "entities":
                    directories.extend([
                        f"entities/{entity_name_kebab}",
                        f"entities/{entity_name_kebab}/api"
                    ])
                elif existing_dir == "features":
                    directories.append(f"features/{entity_name_kebab}/ui")
                elif existing_dir == "pages":
                    directories.append(f"pages/{entity_name_kebab}/ui")
                elif existing_dir == "components":
                    directories.append(f"components/{entity_name_kebab}")
                elif existing_dir == "views":
                    directories.append(f"views/{entity_name_kebab}")
        
        # 기본 구조가 없으면 features와 pages만 생성
        if not directories:
            directories = [
                f"features/{entity_name_kebab}/ui",
                f"pages/{entity_name_kebab}/ui"
            ]
        
        return directories
    
    def _create_core_files(self, src_path: str, entity: EntityConfig) -> List[str]:
        """핵심 파일들만 생성 - 기존 구조 분석 기반"""
        created_files = []
        entity_name_kebab = self._to_kebab_case(entity.name)
        entity_name_pascal = self._to_pascal_case(entity.name)
        
        # 기존 파일 패턴 분석
        file_patterns = self._analyze_file_patterns(src_path)
        
        # 분석된 패턴에 따라 파일 생성
        for pattern in file_patterns:
            if pattern["type"] == "entity":
                if pattern["has_types"]:
                    types_content = self._generate_types_content(entity)
                    types_path = os.path.join(src_path, f"entities/{entity_name_kebab}/types.ts")
                    with open(types_path, 'w', encoding='utf-8') as f:
                        f.write(types_content)
                    created_files.append(types_path)
                
                if pattern["has_api"]:
                    api_content = self._generate_api_content(entity)
                    api_path = os.path.join(src_path, f"entities/{entity_name_kebab}/api/index.ts")
                    with open(api_path, 'w', encoding='utf-8') as f:
                        f.write(api_content)
                    created_files.append(api_path)
            
            elif pattern["type"] == "component":
                # 기존 컴포넌트 패턴 분석하여 생성
                component_files = self._generate_component_files(src_path, entity, pattern)
                created_files.extend(component_files)
        
        return created_files
    
    def _analyze_file_patterns(self, src_path: str) -> List[Dict[str, Any]]:
        """기존 파일 패턴 분석"""
        patterns = []
        
        # entities 디렉토리 분석
        entities_path = os.path.join(src_path, "entities")
        if os.path.exists(entities_path):
            has_types = any(f.endswith('.ts') for f in os.listdir(entities_path) if os.path.isfile(os.path.join(entities_path, f)))
            has_api = os.path.exists(os.path.join(entities_path, "api"))
            patterns.append({
                "type": "entity",
                "has_types": has_types,
                "has_api": has_api
            })
        
        # features 디렉토리 분석
        features_path = os.path.join(src_path, "features")
        if os.path.exists(features_path):
            patterns.append({
                "type": "component",
                "location": "features",
                "has_ui": os.path.exists(os.path.join(features_path, "ui"))
            })
        
        # pages 디렉토리 분석
        pages_path = os.path.join(src_path, "pages")
        if os.path.exists(pages_path):
            patterns.append({
                "type": "component",
                "location": "pages",
                "has_ui": os.path.exists(os.path.join(pages_path, "ui"))
            })
        
        # components 디렉토리 분석
        components_path = os.path.join(src_path, "components")
        if os.path.exists(components_path):
            patterns.append({
                "type": "component",
                "location": "components",
                "has_ui": False
            })
        
        return patterns
    
    def _generate_component_files(self, src_path: str, entity: EntityConfig, pattern: Dict[str, Any]) -> List[str]:
        """컴포넌트 파일들 생성 - 패턴 기반"""
        created_files = []
        entity_name_kebab = self._to_kebab_case(entity.name)
        entity_name_pascal = self._to_pascal_case(entity.name)
        
        location = pattern["location"]
        has_ui = pattern.get("has_ui", False)
        
        if location == "features":
            if has_ui:
                # List.vue
                list_content = self._generate_list_component(entity)
                list_path = os.path.join(src_path, f"features/{entity_name_kebab}/ui/{entity_name_pascal}List.vue")
                with open(list_path, 'w', encoding='utf-8') as f:
                    f.write(list_content)
                created_files.append(list_path)
                
                # Detail.vue
                detail_content = self._generate_detail_component(entity)
                detail_path = os.path.join(src_path, f"features/{entity_name_kebab}/ui/{entity_name_pascal}Detail.vue")
                with open(detail_path, 'w', encoding='utf-8') as f:
                    f.write(detail_content)
                created_files.append(detail_path)
        
        elif location == "pages":
            if has_ui:
                # Page.vue
                page_content = self._generate_page_component(entity)
                page_path = os.path.join(src_path, f"pages/{entity_name_kebab}/ui/{entity_name_pascal}ListPage.vue")
                with open(page_path, 'w', encoding='utf-8') as f:
                    f.write(page_content)
                created_files.append(page_path)
        
        elif location == "components":
            # 단순 컴포넌트
            component_content = self._generate_simple_component(entity)
            component_path = os.path.join(src_path, f"components/{entity_name_kebab}/{entity_name_pascal}.vue")
            with open(component_path, 'w', encoding='utf-8') as f:
                f.write(component_content)
            created_files.append(component_path)
        
        return created_files
    
    def _generate_simple_component(self, entity: EntityConfig) -> str:
        """간단한 컴포넌트 생성"""
        entity_name_pascal = self._to_pascal_case(entity.name)
        
        return f"""<template>
  <div class="{self._to_kebab_case(entity.name)}">
    <h2>{{ entity.display_name }}</h2>
    <p>ID: {{ data?.id }}</p>
    <p>Name: {{ data?.name }}</p>
    <p>Status: {{ data?.status }}</p>
  </div>
</template>

<script setup lang="ts">
import {{ ref }} from 'vue';

const data = ref(null);
// TODO: 데이터 로딩 구현
</script>
"""
    
    def _to_kebab_case(self, name: str) -> str:
        """PascalCase를 kebab-case로 변환"""
        import re
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1-\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1-\2', s1).lower()
    
    def _get_ui_component_config(self) -> Dict[str, str]:
        """UI 라이브러리별 컴포넌트 설정"""
        if not self.project_info:
            return {"table": "CmpTable", "import_path": "@shared-ui"}
        
        ui_library = self.project_info.ui_library
        
        configs = {
            "cmp-ui": {"table": "CmpTable", "import_path": "@shared-ui"},
            "antd": {"table": "a-table", "import_path": "ant-design-vue"},
            "element-plus": {"table": "el-table", "import_path": "element-plus"},
            "vuetify": {"table": "v-data-table", "import_path": "vuetify"},
            "quasar": {"table": "q-table", "import_path": "quasar"}
        }
        
        return configs.get(ui_library, configs["cmp-ui"])
    
    def _get_side_panel_component(self) -> Dict[str, str]:
        """사이드 패널 컴포넌트 설정"""
        if not self.project_info:
            return {"component": "CmpPushSidePanel", "import_path": "@shared-ui"}
        
        ui_library = self.project_info.ui_library
        
        configs = {
            "cmp-ui": {"component": "CmpPushSidePanel", "import_path": "@shared-ui"},
            "antd": {"component": "a-drawer", "import_path": "ant-design-vue"},
            "element-plus": {"component": "el-drawer", "import_path": "element-plus"},
            "vuetify": {"component": "v-navigation-drawer", "import_path": "vuetify"},
            "quasar": {"component": "q-drawer", "import_path": "quasar"}
        }
        
        return configs.get(ui_library, configs["cmp-ui"])
    
    def _to_pascal_case(self, name: str) -> str:
        """kebab-case를 PascalCase로 변환"""
        import re
        components = re.split(r'[-_]', name)
        return ''.join(x.capitalize() for x in components)
    
    def _generate_types_content(self, entity: EntityConfig) -> str:
        """타입 정의 생성"""
        entity_name_pascal = self._to_pascal_case(entity.name)
        fields_content = "\n".join([f"  {field}: string;" for field in entity.fields])
        
        return f"""/**
 * {entity.display_name} 타입 정의
 */

export interface {entity_name_pascal}Type {{
{fields_content}
}}

export interface {entity_name_pascal}ListResponse {{
  data: {entity_name_pascal}Type[];
  total: number;
}}

export interface {entity_name_pascal}DetailResponse {{
  data: {entity_name_pascal}Type;
}}
"""
    
    def _generate_api_content(self, entity: EntityConfig) -> str:
        """API 클라이언트 생성"""
        entity_name_pascal = self._to_pascal_case(entity.name)
        api_instance_name = self._get_api_instance_name(entity.api_instance_type)
        
        return f"""/**
 * {entity.display_name} API 클라이언트
 */

import {{ {api_instance_name} }} from '@shared-api';
import type {{ 
  {entity_name_pascal}Type,
  {entity_name_pascal}ListResponse,
  {entity_name_pascal}DetailResponse
}} from '../types';

export async function get{entity_name_pascal}List(): Promise<{entity_name_pascal}ListResponse> {{
  const response = await {api_instance_name}.get('{entity.api_path}');
  return response.data;
}}

export async function get{entity_name_pascal}Detail(id: string): Promise<{entity_name_pascal}DetailResponse> {{
  const response = await {api_instance_name}.get('{entity.api_path}/${{id}}');
  return response.data;
}}
"""
    
    
    def _generate_list_component(self, entity: EntityConfig) -> str:
        """목록 컴포넌트 생성 - UI 라이브러리 분석 기반"""
        entity_name_pascal = self._to_pascal_case(entity.name)
        entity_name_kebab = self._to_kebab_case(entity.name)
        
        # UI 라이브러리별 컴포넌트 선택
        ui_config = self._get_ui_component_config()
        
        return f"""<template>
  <{ui_config['table']} :columns="columns" :data="data" :loading="loading">
    <template #bodyCell="{{ column, record }}">
      <a v-if="column.dataIndex === 'id'" @click="emit('itemClick', record)">{{ record.id }}</a>
    </template>
  </{ui_config['table']}>
</template>

<script setup lang="ts">
import {{ ref, onMounted }} from 'vue';
import {{ {ui_config['table']} }} from '{ui_config['import_path']}';

const emit = defineEmits<{{ itemClick: [item: any] }}>();
const data = ref([]);
const loading = ref(false);

const columns = [
  {{ title: 'ID', dataIndex: 'id' }},
  {{ title: 'Name', dataIndex: 'name' }},
  {{ title: 'Status', dataIndex: 'status' }},
];

onMounted(() => {{
  // TODO: API 호출 구현
}});
</script>
"""
    
    def _generate_detail_component(self, entity: EntityConfig) -> str:
        """상세 컴포넌트 생성"""
        return f"""<template>
  <div v-if="loading">로딩 중...</div>
  <div v-else-if="error">오류: {{ error }}</div>
  <div v-else-if="data">
    <h2>{{ data.name }}</h2>
    <p>ID: {{ data.id }}</p>
    <p>Status: {{ data.status }}</p>
  </div>
</template>

<script setup lang="ts">
import {{ ref, watch }} from 'vue';

const props = defineProps<{{ itemId: string }}>();
const data = ref(null);
const loading = ref(false);
const error = ref(null);

watch(() => props.itemId, () => {{
  // TODO: API 호출 구현
}}, {{ immediate: true }});
</script>
"""
    
    def _generate_page_component(self, entity: EntityConfig) -> str:
        """페이지 컴포넌트 생성 - UI 라이브러리 분석 기반"""
        entity_name_pascal = self._to_pascal_case(entity.name)
        ui_config = self._get_ui_component_config()
        
        # 사이드 패널 컴포넌트 선택
        side_panel = self._get_side_panel_component()
        
        return f"""<template>
  <{side_panel['component']} v-model:is-open="isOpen" :title="'{entity.display_name} 상세'">
    <{entity_name_pascal}Detail :item-id="selectedId" />
  </{side_panel['component']}>
  <{entity_name_pascal}List @item-click="handleItemClick" />
</template>

<script setup lang="ts">
import {{ ref }} from 'vue';
import {{ {side_panel['component']} }} from '{side_panel['import_path']}';
import {{ {entity_name_pascal}List }} from '../../../features/{self._to_kebab_case(entity.name)}/ui/{entity_name_pascal}List.vue';
import {{ {entity_name_pascal}Detail }} from '../../../features/{self._to_kebab_case(entity.name)}/ui/{entity_name_pascal}Detail.vue';

const isOpen = ref(false);
const selectedId = ref('');

const handleItemClick = (item: any) => {{
  selectedId.value = item.id;
  isOpen.value = true;
}};
</script>
"""
    
    def _get_api_instance_name(self, api_instance_type: str) -> str:
        """API 인스턴스명 반환"""
        mapping = {{
            "admin": "adminApiInstance",
            "aws": "awsApiInstance", 
            "ncp": "ncpApiInstance",
            "monitoring": "monitoringApiInstance",
            "vmware": "vmwareApiInstance",
            "notification": "notificationApiInstance",
            "cmp": "cmpApiInstance"
        }}
        return mapping.get(api_instance_type, "adminApiInstance")

def generate_frontend_from_swagger(swagger_spec: Dict[str, Any], package_path: str, base_path: str = "") -> Dict[str, Any]:
    """Swagger 스펙에서 프론트엔드 코드 생성 - 향상된 분석"""
    generator = FrontendGenerator(base_path or os.getcwd())
    
    # Swagger 스펙에서 엔티티 정보 추출
    entities = _extract_entities_from_swagger(swagger_spec)
    
    generated_entities = []
    for entity in entities[:10]:  # 최대 10개까지 생성
        try:
            created_files = generator.generate_fsd_structure(entity)
            generated_entities.append({{
                "name": entity.name,
                "display_name": entity.display_name,
                "api_path": entity.api_path,
                "api_instance_type": entity.api_instance_type,
                "fields": entity.fields,
                "created_files": created_files
            }})
        except Exception as e:
            logger.error(f"엔티티 {{entity.name}} 생성 실패: {{e}}")
            continue
    
    return {{
        "status": "success",
        "generated_entities": generated_entities,
        "package_path": package_path,
        "total_entities": len(entities),
        "generated_count": len(generated_entities)
    }}

def _extract_entities_from_swagger(swagger_spec: Dict[str, Any]) -> List[EntityConfig]:
    """Swagger 스펙에서 엔티티 정보 추출"""
    entities = []
    paths = swagger_spec.get('paths', {{}})
    schemas = swagger_spec.get('components', {{}}).get('schemas', {{}})
    
    # API 경로 분석
    for path, path_item in paths.items():
        # 목록 API 찾기 (GET 요청, 경로 파라미터 없음)
        list_api = _find_list_api(path, path_item)
        if not list_api:
            continue
            
        # 엔티티 이름 추출
        entity_name = _extract_entity_name_from_path(path)
        if not entity_name:
            continue
            
        # 상세 API 찾기
        detail_api = _find_detail_api(path, path_item)
        
        # 스키마에서 필드 정보 추출
        fields = _extract_fields_from_schema(schemas, entity_name, list_api, detail_api)
        
        # API 인스턴스 타입 추정
        api_instance_type = _detect_api_instance_type(path)
        
        entity = EntityConfig(
            name=entity_name,
            display_name=_generate_display_name(entity_name),
            api_path=path,
            api_instance_type=api_instance_type,
            fields=fields
        )
        
        entities.append(entity)
        logger.info(f"엔티티 추출: {{entity_name}} - {{len(fields)}}개 필드")
    
    return entities

def _find_list_api(path: str, path_item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """목록 조회 API 찾기"""
    get_operation = path_item.get('get')
    if not get_operation:
        return None
    
    # 경로 파라미터가 없고 GET 요청인 경우
    if '{{' not in path:
        return {{
            'path': path,
            'method': 'GET',
            'summary': get_operation.get('summary', ''),
            'operationId': get_operation.get('operationId', ''),
            'responses': get_operation.get('responses', {{}})
        }}
    
    return None

def _find_detail_api(path: str, path_item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """상세 조회 API 찾기"""
    get_operation = path_item.get('get')
    if not get_operation:
        return None
    
    # 경로에 {{id}} 파라미터가 있는 GET 요청
    if '{{id}}' in path or '{{resourceId}}' in path:
        return {{
            'path': path,
            'method': 'GET',
            'summary': get_operation.get('summary', ''),
            'operationId': get_operation.get('operationId', ''),
            'responses': get_operation.get('responses', {{}})
        }}
    
    return None

def _extract_entity_name_from_path(path: str) -> Optional[str]:
    """API 경로에서 엔티티 이름 추출"""
    # 경로 정리: /api/v1/users -> users
    segments = path.strip('/').split('/')
    
    # api, v1, v2 등 제거
    filtered_segments = [s for s in segments if s not in ['api', 'v1', 'v2', 'v3']]
    
    if not filtered_segments:
        return None
        
    last_segment = filtered_segments[-1]
    
    # 복수형을 단수형으로 변환
    entity_name = _singularize(last_segment)
    
    # kebab-case를 camelCase로 변환
    if '-' in entity_name:
        parts = entity_name.split('-')
        entity_name = parts[0] + ''.join(word.capitalize() for word in parts[1:])
    
    return entity_name

def _singularize(word: str) -> str:
    """복수형을 단수형으로 변환"""
    if word.endswith('ies'):
        return word[:-3] + 'y'
    elif word.endswith('es'):
        return word[:-2]
    elif word.endswith('s'):
        return word[:-1]
    return word

def _extract_fields_from_schema(schemas: Dict[str, Any], entity_name: str, list_api: Dict[str, Any], detail_api: Dict[str, Any]) -> List[str]:
    """스키마에서 필드 정보 추출"""
    fields = []
    
    # 엔티티 관련 스키마 찾기
    possible_schemas = [
        f"{{entity_name.title()}}Type",
        f"{{entity_name.title()}}Response", 
        f"{{entity_name.title()}}",
        f"Response{{entity_name.title()}}",
        f"{{entity_name.title()}}Item",
        f"{{entity_name.title()}}Dto",
        f"{{entity_name.title()}}Model"
    ]
    
    for schema_name, schema in schemas.items():
        if schema_name in possible_schemas or entity_name.lower() in schema_name.lower():
            properties = schema.get('properties', {{}})
            if properties:
                fields.extend(list(properties.keys()))
                break
    
    # API 응답에서 직접 필드 추출
    if not fields and list_api:
        fields = _extract_fields_from_api_response(list_api)
    
    # 기본 필드가 없으면 기본값 사용
    if not fields:
        fields = ["id", "name", "status", "createTime", "updateTime"]
    
    return list(set(fields))  # 중복 제거

def _extract_fields_from_api_response(api_info: Dict[str, Any]) -> List[str]:
    """API 응답에서 필드 추출"""
    responses = api_info.get('responses', {{}})
    success_response = responses.get('200', {{}})
    content = success_response.get('content', {{}})
    application_json = content.get('application/json', {{}})
    schema = application_json.get('schema', {{}})
    
    fields = []
    
    # 스키마 참조 해결
    if '$ref' in schema:
        ref_path = schema['$ref'].split('/')[-1]
        # 실제 스키마에서 필드 추출 (간단한 구현)
        fields = ["id", "name", "status", "createTime", "updateTime"]
    
    return fields

def _detect_api_instance_type(path: str) -> str:
    """API 경로에서 인스턴스 타입 추정"""
    path_lower = path.lower()
    
    if 'admin' in path_lower:
        return "admin"
    elif 'aws' in path_lower:
        return "aws"
    elif 'ncp' in path_lower:
        return "ncp"
    elif 'monitoring' in path_lower:
        return "monitoring"
    elif 'vmware' in path_lower:
        return "vmware"
    elif 'notification' in path_lower:
        return "notification"
    elif 'cmp' in path_lower:
        return "cmp"
    else:
        return "admin"  # 기본값

def _generate_display_name(entity_name: str) -> str:
    """엔티티 이름에서 표시 이름 생성"""
    import re
    words = re.findall(r'[A-Z][a-z]*|[a-z]+', entity_name)
    return ' '.join(word.capitalize() for word in words)

def analyze_project_and_generate_adaptive_fsd(
    project_path: str,
    entity_name: str,
    display_name: str,
    api_path: str,
    package_path: str = "src",
    api_instance_type: str = "admin"
) -> Dict[str, Any]:
    """프로젝트 분석 및 적응형 FSD 생성"""
    try:
        logger.info(f"프로젝트 분석 및 FSD 생성 시작: {{project_path}}")
        
        # 엔티티 설정
        entity = EntityConfig(
            name=entity_name,
            display_name=display_name,
            api_path=api_path,
            api_instance_type=api_instance_type
        )
        
        # 생성기로 구조 생성
        generator = FrontendGenerator(project_path)
        created_files = generator.generate_fsd_structure(entity)
        
        return {{
            "status": "success",
            "message": f"{{entity_name}} 엔티티 생성 완료",
            "created_files": created_files,
            "file_count": len(created_files)
        }}
        
    except Exception as e:
        logger.error(f"FSD 생성 실패: {{e}}")
        return {{
            "status": "error",
            "message": f"FSD 생성 중 오류 발생: {{str(e)}}",
            "error_type": type(e).__name__
        }}
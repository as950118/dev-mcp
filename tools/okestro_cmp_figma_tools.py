"""
Okestro CMP App 프로젝트 전용 Figma 컴포넌트 생성 도구
"""

import os
import logging
from typing import Dict, Any, Optional
from clients.figma_client import figma_client

logger = logging.getLogger("OkestroCmpFigmaTools")

# Okestro CMP 프로젝트 기본 설정
OKESTRO_CMP_APP_PATH = "/Users/jogihyeon1/Desktop/khjo/workspace/maestro/okestro-cmp-app"
FIGMA_DESIGNS_PATH = os.path.join(OKESTRO_CMP_APP_PATH, "figma-designs")
STORYBOOK_PATH = os.path.join(OKESTRO_CMP_APP_PATH, "packages/ui/.storybook")
SHARED_UI_COMPONENTS_PATH = os.path.join(OKESTRO_CMP_APP_PATH, "packages")


def setup_okestro_cmp_figma_tools(mcp):
    """Okestro CMP App 전용 Figma 도구들을 등록"""
    
    @mcp.tool()
    def generate_okestro_cmp_component_from_figma(
        figma_url: str,
        component_description: str,
        component_type: str = "page",  # page, feature, modal, shared
        domain: str = "workspaces",
        component_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Figma 디자인을 기반으로 Okestro CMP App 프로젝트 구조에 맞는 Vue 컴포넌트 생성
        
        Args:
            figma_url: Figma 디자인 URL (node-id 포함)
            component_description: 컴포넌트 설명 (예: "워크스페이스 수정 페이지")
            component_type: 컴포넌트 타입 (page, feature, modal, shared)
            domain: 도메인 이름 (예: workspaces, service-template 등)
            component_name: 컴포넌트 이름 (PascalCase, 예: WorkspaceUpdate)
            
        Returns:
            생성 결과 및 가이드 정보
        """
        try:
            logger.info(f"Okestro CMP 컴포넌트 생성 시작: {figma_url}")
            
            # 1. Figma 디자인 분석 및 이미지 다운로드
            file_key = figma_client.extract_file_key_from_url(figma_url)
            node_id = figma_client.extract_node_id_from_url(figma_url)
            
            if not file_key:
                return {
                    "status": "error",
                    "message": "Figma URL에서 파일 키를 추출할 수 없습니다"
                }
            
            # 2. 디자인 정보 가져오기
            if node_id:
                # 특정 노드 분석
                design_data = figma_client.get_specific_node_design_info(file_key, node_id)
            else:
                # 전체 파일 분석
                design_data = figma_client.get_comprehensive_design_info(file_key)
            
            if not design_data or design_data.get("error"):
                return {
                    "status": "error",
                    "message": f"Figma 데이터 조회 실패: {design_data.get('error', 'Unknown error')}"
                }
            
            # 3. 이미지 다운로드
            os.makedirs(FIGMA_DESIGNS_PATH, exist_ok=True)
            downloaded_images = []
            
            if node_id:
                image_url = figma_client.get_node_image(file_key, node_id)
                if image_url:
                    filename = f"figma_node_{node_id.replace(':', '_')}.png"
                    filepath = os.path.join(FIGMA_DESIGNS_PATH, filename)
                    
                    import requests
                    response = requests.get(image_url)
                    if response.status_code == 200:
                        with open(filepath, 'wb') as f:
                            f.write(response.content)
                        downloaded_images.append({
                            "node_id": node_id,
                            "saved_path": filepath,
                            "filename": filename
                        })
            
            # 4. 프로젝트 구조 정보 생성
            project_structure = _generate_okestro_cmp_structure_guide(
                component_type=component_type,
                domain=domain,
                component_name=component_name or "ComponentName"
            )
            
            # 5. 스토리북 컴포넌트 목록 조회
            storybook_components = _get_available_storybook_components()
            
            # 6. 컴포넌트 생성 가이드
            component_guide = _generate_component_creation_guide(
                design_data=design_data,
                component_description=component_description,
                component_type=component_type,
                domain=domain,
                component_name=component_name or "ComponentName",
                downloaded_images=downloaded_images,
                storybook_components=storybook_components
            )
            
            logger.info("Okestro CMP 컴포넌트 생성 가이드 완료")
            
            return {
                "status": "success",
                "message": "Figma 디자인 분석 및 이미지 다운로드 완료",
                "figma_url": figma_url,
                "component_description": component_description,
                "component_type": component_type,
                "domain": domain,
                "component_name": component_name,
                "design_analysis": {
                    "file_info": design_data.get("file_info", {}),
                    "node_info": design_data.get("node_info", {}),
                    "design_analysis": design_data.get("design_analysis", {})
                },
                "downloaded_images": downloaded_images,
                "project_structure": project_structure,
                "component_guide": component_guide,
                "storybook_components": storybook_components,
                "styling_rules": {
                    "no_style_tag": "❌ <style> 태그 사용 절대 금지",
                    "no_inline_styles": "❌ :style 또는 style 속성 사용 절대 금지",
                    "use_component_props": "✅ 컴포넌트의 props/class 속성만 사용",
                    "refer_to_storybook": "✅ 스토리북의 컴포넌트 사용법 참고 필수",
                    "use_design_tokens": "✅ 디자인 토큰 기반 스타일링 (컴포넌트 내장)"
                },
                "next_steps": [
                    "1. 다운로드된 이미지를 확인하여 디자인 구조 파악",
                    "2. storybook_components에서 사용 가능한 공통 컴포넌트 확인",
                    "3. project_structure 정보를 참고하여 파일 생성 위치 결정",
                    "4. component_guide를 참고하여 Vue 컴포넌트 작성",
                    "5. ⚠️ 스타일 태그나 인라인 스타일 절대 사용 금지",
                    "6. 스토리북 컴포넌트의 props와 class 속성으로만 스타일링",
                    "7. 라우터 및 Export 설정 추가",
                    "8. Validation 및 Linter 확인"
                ]
            }
            
        except Exception as e:
            logger.error(f"Okestro CMP 컴포넌트 생성 실패: {e}", exc_info=True)
            return {
                "status": "error",
                "message": str(e)
            }


def _get_available_storybook_components() -> Dict[str, Any]:
    """스토리북에서 사용 가능한 공통 컴포넌트 목록 조회"""
    
    try:
        # 스토리북 컴포넌트 경로에서 컴포넌트 목록 조회
        available_components = {
            "layout": [
                "TheLayout - 기본 레이아웃",
                "CmpCreateLayout - 생성/수정 페이지 레이아웃 (스텝 포함)"
            ],
            "form": [
                "CmpForm - 폼 래퍼",
                "CmpFormItemGroup - 폼 아이템 그룹",
                "CmpFormItem - 폼 아이템 (라벨 포함)",
                "NameDuplicateCheckInput - 이름 중복 체크 입력"
            ],
            "input": [
                "CmpInput - 기본 입력",
                "CmpTextarea - 텍스트 영역",
                "CmpSelect - 셀렉트",
                "CmpCheckbox - 체크박스",
                "CmpRadio - 라디오",
                "CmpSwitch - 스위치"
            ],
            "display": [
                "CmpBasicTitle - 타이틀 (level: h1, h2, h3, label)",
                "CmpText - 텍스트",
                "CmpBadge - 배지",
                "CmpTag - 태그"
            ],
            "button": [
                "CmpButton - 기본 버튼",
                "CmpIconButton - 아이콘 버튼"
            ],
            "feedback": [
                "CmpAlert - 알림",
                "CmpTooltip - 툴팁",
                "CmpModal - 모달"
            ],
            "data": [
                "CmpTable - 테이블",
                "CmpList - 리스트",
                "CmpCard - 카드"
            ]
        }
        
        return {
            "available": True,
            "components": available_components,
            "storybook_url": "http://localhost:6006",
            "component_docs_path": SHARED_UI_COMPONENTS_PATH,
            "usage_instruction": "각 컴포넌트는 props와 slots을 통해 커스터마이징하세요. 스타일은 절대 직접 작성하지 마세요."
        }
    except Exception as e:
        logger.warning(f"스토리북 컴포넌트 목록 조회 실패: {e}")
        return {
            "available": False,
            "message": "스토리북 컴포넌트 목록을 자동으로 가져올 수 없습니다.",
            "instruction": "수동으로 packages/ui/src/components 경로를 참고하세요."
        }


def _generate_okestro_cmp_structure_guide(
    component_type: str,
    domain: str,
    component_name: str
) -> Dict[str, Any]:
    """Okestro CMP 프로젝트 구조 가이드 생성"""
    
    base_path = f"packages/governance/src"
    
    if component_type == "page":
        return {
            "main_component": {
                "path": f"{base_path}/features/{domain}/ui/{component_name}.vue",
                "description": "메인 컴포넌트 (비즈니스 로직 포함)"
            },
            "page_wrapper": {
                "path": f"{base_path}/pages/{domain}/ui/{component_name}Page.vue",
                "description": "페이지 래퍼 (라우터 연결용)"
            },
            "router": {
                "path": f"{base_path}/pages/{domain}/types.ts",
                "description": "라우터 설정 추가"
            },
            "exports": [
                {
                    "path": f"{base_path}/features/{domain}/index.ts",
                    "add": f"export {{ default as {component_name} }} from './ui/{component_name}.vue';"
                },
                {
                    "path": f"{base_path}/pages/{domain}/index.ts",
                    "add": f"export {{ default as {component_name}Page }} from './ui/{component_name}Page.vue';"
                }
            ]
        }
    elif component_type == "modal":
        return {
            "main_component": {
                "path": f"{base_path}/features/{domain}/ui/modal/{component_name}ModalContent.vue",
                "description": "모달 컨텐츠 컴포넌트"
            },
            "exports": [
                {
                    "path": f"{base_path}/features/{domain}/index.ts",
                    "add": f"export {{ default as {component_name}ModalContent }} from './ui/modal/{component_name}ModalContent.vue';"
                }
            ]
        }
    elif component_type == "feature":
        return {
            "main_component": {
                "path": f"{base_path}/features/{domain}/ui/{component_name}.vue",
                "description": "Feature 컴포넌트"
            },
            "exports": [
                {
                    "path": f"{base_path}/features/{domain}/index.ts",
                    "add": f"export {{ default as {component_name} }} from './ui/{component_name}.vue';"
                }
            ]
        }
    else:  # shared
        return {
            "main_component": {
                "path": f"{base_path}/shared/ui/{domain}/{component_name}.vue",
                "description": "공유 컴포넌트"
            }
        }


def _generate_component_creation_guide(
    design_data: Dict[str, Any],
    component_description: str,
    component_type: str,
    domain: str,
    component_name: str,
    downloaded_images: list,
    storybook_components: Dict[str, Any]
) -> Dict[str, Any]:
    """컴포넌트 생성 가이드 생성"""
    
    # 디자인 분석에서 정보 추출
    design_analysis = design_data.get("design_analysis", {})
    dimensions = design_analysis.get("dimensions", {})
    colors = design_analysis.get("colors", [])
    
    # 컴포넌트 타입별 권장사항
    recommendations = []
    required_components = []
    
    # 공통 스타일 제약사항 (모든 타입에 적용)
    style_constraints = [
        "⚠️ CRITICAL: <style> 태그 절대 사용 금지",
        "⚠️ CRITICAL: :style 또는 style 속성 절대 사용 금지",
        "✅ 스토리북 컴포넌트의 props로만 스타일 제어",
        "✅ 필요한 경우 class 속성만 사용 (Tailwind CSS)",
        "✅ 레이아웃은 공통 Layout 컴포넌트 사용"
    ]
    
    if component_type == "page":
        recommendations.extend([
            "TheLayout 또는 CmpCreateLayout 사용 (레이아웃 구조 제공)",
            "useCmpStepForm 또는 useCmpForm으로 폼 관리",
            "validateOnMount: false 설정하여 초기 validation 방지",
            "라우터 연결 및 페이지 래퍼 생성",
            "스토리북에서 CmpCreateLayout 사용 예제 확인 필수"
        ])
        recommendations.extend(style_constraints)
        required_components.extend([
            "TheLayout",
            "CmpCreateLayout",
            "CmpFormItemGroup",
            "CmpFormItem"
        ])
    elif component_type == "modal":
        recommendations.extend([
            "props에 onReady 함수 포함하여 submitFn 전달",
            "CmpForm으로 폼 래핑",
            "모달 내부에서는 버튼 없이 컨텐츠만",
            "스토리북에서 CmpForm 사용 예제 확인 필수"
        ])
        recommendations.extend(style_constraints)
        required_components.extend([
            "CmpForm",
            "CmpFormItem"
        ])
    else:
        recommendations.extend(style_constraints)
    
    # 이미지 정보
    image_info = {}
    if downloaded_images:
        image_info = {
            "count": len(downloaded_images),
            "paths": [img["saved_path"] for img in downloaded_images],
            "instruction": "이미지를 확인하여 디자인 구조 파악"
        }
    
    return {
        "component_info": {
            "name": component_name,
            "type": component_type,
            "domain": domain,
            "description": component_description
        },
        "design_info": {
            "dimensions": dimensions,
            "colors_count": len(colors),
            "has_image": len(downloaded_images) > 0
        },
        "image_info": image_info,
        "storybook_reference": {
            "components": storybook_components,
            "instruction": "스토리북에서 각 컴포넌트의 사용법과 props를 확인하세요",
            "url": storybook_components.get("storybook_url", "http://localhost:6006")
        },
        "style_guide": {
            "forbidden": [
                "<style> 태그",
                ":style 속성",
                "style 속성",
                "인라인 스타일",
                "직접적인 CSS 작성"
            ],
            "allowed": [
                "컴포넌트 props (size, variant, color 등)",
                "class 속성 (Tailwind CSS 유틸리티)",
                "공통 Layout 컴포넌트",
                "스토리북 컴포넌트 조합"
            ],
            "example": """
<!-- ❌ 금지 -->
<div style="margin: 10px;">...</div>
<div :style="{ color: 'red' }">...</div>
<style scoped>.custom { ... }</style>

<!-- ✅ 권장 -->
<CmpButton size="large" variant="primary">...</CmpButton>
<div class="mt-4 mb-2">...</div>
<CmpCreateLayout>...</CmpCreateLayout>
            """.strip()
        },
        "recommendations": recommendations,
        "required_components": required_components,
        "template_structure": _get_template_structure(component_type),
        "script_structure": _get_script_structure(component_type),
        "validation_guide": {
            "use_vee_validate": True,
            "use_yup": True,
            "validate_on_mount": False,
            "example": """
const schema = yup.object().shape({
  name: yup
    .string()
    .required('필수 항목입니다')
    .min(2, '최소 2자')
    .label('이름'),
});
            """.strip()
        }
    }


def _get_template_structure(component_type: str) -> str:
    """컴포넌트 타입별 템플릿 구조 반환"""
    if component_type == "page":
        return """
<template>
  <TheLayout>
    <CmpCreateLayout
      :current="currentStep"
      :total="stepInfo.length"
      :step-info="stepInfo"
      @prev="handlePrev"
      @next="handleNext"
      @submit="handleSubmit"
    >
      <template #form>
        <CmpFormItemGroup>
          <!-- Form items -->
        </CmpFormItemGroup>
      </template>
    </CmpCreateLayout>
  </TheLayout>
</template>
        """.strip()
    elif component_type == "modal":
        return """
<template>
  <CmpForm>
    <CmpFormItemGroup>
      <CmpFormItem
        include-label
        :is-required="true"
        :form-item-props="fieldProps"
      >
        <template #title>
          <CmpBasicTitle level="label" title="라벨" />
        </template>
        <template #formItem>
          <!-- Form input -->
        </template>
      </CmpFormItem>
    </CmpFormItemGroup>
  </CmpForm>
</template>
        """.strip()
    else:
        return """
<template>
  <div class="component-container">
    <!-- Component content -->
  </div>
</template>
        """.strip()


def _get_script_structure(component_type: str) -> str:
    """컴포넌트 타입별 스크립트 구조 반환"""
    if component_type == "page":
        return """
<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import * as yup from 'yup';
import { useCmpStepForm, openNotificationMessage } from '@shared-common';
import {
  CmpCreateLayout,
  CmpFormItemGroup,
  CmpFormItem,
  TheLayout,
} from '@shared-ui';

const router = useRouter();

// Validation Schema
const schema = yup.object().shape({
  // Define fields
});

// useCmpStepForm
const { currentStep, forms, nextStep, previousStep, submitForm } = useCmpStepForm({
  options: [{
    validationSchema: schema,
    initialValues: {},
    validateOnMount: false,
  }],
  onLastStepSubmit: async (values) => {
    // Submit logic
  },
});

// Form fields
const [form] = forms;
const [field, fieldProps] = form.formFields.field;
</script>
        """.strip()
    elif component_type == "modal":
        return """
<script setup lang="ts">
import { ref, onMounted } from 'vue';
import * as yup from 'yup';
import { useCmpForm } from '@shared-common';
import {
  CmpForm,
  CmpFormItem,
  CmpBasicTitle,
} from '@shared-ui';

interface Props {
  id?: string;
  onReady?: (submitFn: () => Promise<boolean>) => void;
}

const props = defineProps<Props>();

// Validation Schema
const schema = yup.object().shape({
  // Define fields
});

// useCmpForm
const { formFields, submitForm } = useCmpForm<typeof schema>(
  { validationSchema: schema },
  async (values) => {
    // Submit logic
  }
);

// Register submit function
onMounted(() => {
  props.onReady?.(submitForm);
});
</script>
        """.strip()
    else:
        return """
<script setup lang="ts">
import { ref, computed } from 'vue';

interface Props {
  // Define props
}

const props = defineProps<Props>();

const emit = defineEmits<{
  eventName: [payload: any];
}>();
</script>
        """.strip()


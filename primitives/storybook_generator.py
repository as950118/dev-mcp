"""
Figma 디자인에서 스토리북 자동 생성기
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from clients.figma_client import FigmaClient

logger = logging.getLogger("StorybookGenerator")


@dataclass
class ComponentInfo:
    """컴포넌트 정보"""
    id: str
    name: str
    description: str
    component_type: str
    properties: Dict[str, Any]
    variants: List[Dict[str, Any]]
    design_tokens: Dict[str, Any]


@dataclass
class StorybookConfig:
    """스토리북 설정"""
    framework: str  # 'react', 'vue', 'angular'
    ui_library: str  # 'antd', 'element-plus', 'vuetify', 'quasar'
    output_path: str
    component_prefix: str = ""


class FigmaStorybookGenerator:
    """Figma 디자인에서 스토리북 자동 생성기"""
    
    def __init__(self, figma_client: FigmaClient):
        """
        스토리북 생성기 초기화
        
        Args:
            figma_client: Figma 클라이언트 인스턴스
        """
        self.figma_client = figma_client
    
    def generate_storybook_from_figma(self, figma_url: str, config: StorybookConfig) -> Dict[str, Any]:
        """
        Figma URL에서 스토리북 생성
        
        Args:
            figma_url: Figma 파일 URL
            config: 스토리북 설정
            
        Returns:
            생성 결과 딕셔너리
        """
        try:
            logger.info(f"스토리북 생성 시작: {figma_url}")
            
            # 1. Figma에서 디자인 데이터 추출
            design_data = self._extract_figma_design_data(figma_url)
            if not design_data or design_data.get("error"):
                return {
                    "status": "error",
                    "message": f"Figma 데이터 추출 실패: {design_data.get('error', 'Unknown error')}"
                }
            
            # 2. 컴포넌트 분석
            components = self._analyze_components(design_data, config)
            if not components:
                return {
                    "status": "error",
                    "message": "분석 가능한 컴포넌트가 없습니다"
                }
            
            # 3. 스토리북 파일 생성
            created_files = self._generate_storybook_files(components, config)
            
            # 4. 컴포넌트 템플릿 생성
            component_files = self._generate_component_templates(components, config)
            created_files.extend(component_files)
            
            logger.info(f"스토리북 생성 완료: {len(created_files)}개 파일 생성")
            
            return {
                "status": "success",
                "created_files": created_files,
                "components_count": len(components),
                "components": [{"name": comp.name, "type": comp.component_type} for comp in components],
                "config": {
                    "framework": config.framework,
                    "ui_library": config.ui_library,
                    "output_path": config.output_path
                }
            }
            
        except Exception as e:
            logger.error(f"스토리북 생성 실패: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def _extract_figma_design_data(self, figma_url: str) -> Optional[Dict[str, Any]]:
        """Figma에서 디자인 데이터 추출"""
        try:
            file_key = self.figma_client.extract_file_key_from_url(figma_url)
            if not file_key:
                return {"error": "Figma URL에서 파일 키를 추출할 수 없습니다"}
            
            # 종합적인 디자인 정보 조회
            design_data = self.figma_client.get_comprehensive_design_info(file_key)
            return design_data
            
        except Exception as e:
            logger.error(f"Figma 데이터 추출 실패: {e}")
            return {"error": str(e)}
    
    def _analyze_components(self, design_data: Dict[str, Any], config: StorybookConfig) -> List[ComponentInfo]:
        """컴포넌트 분석"""
        components = []
        
        try:
            # 디자인 토큰에서 컴포넌트 추출
            design_tokens = design_data.get("design_tokens", {})
            figma_components = design_tokens.get("components", [])
            
            for comp_data in figma_components:
                component = ComponentInfo(
                    id=comp_data.get("id", ""),
                    name=self._normalize_component_name(comp_data.get("name", "")),
                    description=comp_data.get("description", ""),
                    component_type=self._detect_component_type(comp_data.get("name", "")),
                    properties=self._extract_component_properties(comp_data),
                    variants=self._extract_component_variants(comp_data),
                    design_tokens=self._extract_component_design_tokens(comp_data, design_tokens)
                )
                components.append(component)
            
            # 페이지에서 추가 컴포넌트 추출
            pages = design_data.get("pages", [])
            for page in pages:
                page_components = self._extract_components_from_page(page)
                components.extend(page_components)
            
            logger.info(f"컴포넌트 분석 완료: {len(components)}개 발견")
            return components
            
        except Exception as e:
            logger.error(f"컴포넌트 분석 실패: {e}")
            return []
    
    def _normalize_component_name(self, name: str) -> str:
        """컴포넌트 이름 정규화"""
        # Figma 컴포넌트 이름을 스토리북 컴포넌트 이름으로 변환
        normalized = name.replace(" ", "").replace("-", "").replace("_", "")
        return normalized[0].upper() + normalized[1:] if normalized else "Component"
    
    def _detect_component_type(self, name: str) -> str:
        """컴포넌트 타입 감지"""
        name_lower = name.lower()
        
        if "button" in name_lower:
            return "button"
        elif "input" in name_lower or "field" in name_lower:
            return "input"
        elif "card" in name_lower:
            return "card"
        elif "modal" in name_lower or "dialog" in name_lower:
            return "modal"
        elif "table" in name_lower:
            return "table"
        elif "form" in name_lower:
            return "form"
        elif "nav" in name_lower or "menu" in name_lower:
            return "navigation"
        else:
            return "generic"
    
    def _extract_component_properties(self, comp_data: Dict[str, Any]) -> Dict[str, Any]:
        """컴포넌트 속성 추출"""
        return {
            "id": comp_data.get("id", ""),
            "componentSetId": comp_data.get("componentSetId"),
            "description": comp_data.get("description", "")
        }
    
    def _extract_component_variants(self, comp_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """컴포넌트 변형 추출"""
        # 기본 변형 생성
        return [
            {
                "name": "Default",
                "description": "기본 상태",
                "props": {}
            },
            {
                "name": "Hover",
                "description": "호버 상태",
                "props": {"hover": True}
            },
            {
                "name": "Disabled",
                "description": "비활성화 상태",
                "props": {"disabled": True}
            }
        ]
    
    def _extract_component_design_tokens(self, comp_data: Dict[str, Any], design_tokens: Dict[str, Any]) -> Dict[str, Any]:
        """컴포넌트 디자인 토큰 추출"""
        return {
            "colors": design_tokens.get("colors", {}),
            "typography": design_tokens.get("typography", {}),
            "spacing": design_tokens.get("spacing", {})
        }
    
    def _extract_components_from_page(self, page: Dict[str, Any]) -> List[ComponentInfo]:
        """페이지에서 컴포넌트 추출"""
        components = []
        
        try:
            children = page.get("children", [])
            for child in children:
                if child.get("type") in ["COMPONENT", "INSTANCE"]:
                    component = ComponentInfo(
                        id=child.get("id", ""),
                        name=self._normalize_component_name(child.get("name", "")),
                        description="",
                        component_type=self._detect_component_type(child.get("name", "")),
                        properties={"id": child.get("id", "")},
                        variants=[],
                        design_tokens={}
                    )
                    components.append(component)
        except Exception as e:
            logger.error(f"페이지 컴포넌트 추출 실패: {e}")
        
        return components
    
    def _generate_storybook_files(self, components: List[ComponentInfo], config: StorybookConfig) -> List[str]:
        """스토리북 파일들 생성 - 기존 프로젝트 구조에 맞게 수정"""
        created_files = []
        
        try:
            # output_path를 직접 사용 (이미 정확한 경로가 전달됨)
            # 예: /path/to/okestro-cmp-app/libs/shared/ui/src
            base_path = config.output_path
            
            # CMP UI의 경우 이미 libs/shared/ui/src 경로를 받음
            if config.ui_library == "cmp-ui":
                src_path = base_path  # 이미 src 경로
                # Storybook 설정은 프로젝트 루트에 있어야 하므로 건너뜀
                storybook_path = None
            else:
                # 일반 구조
                src_path = os.path.join(base_path, "src")
                storybook_path = os.path.join(base_path, ".storybook")
                os.makedirs(storybook_path, exist_ok=True)
            
            # Storybook 설정 파일 생성 (CMP UI가 아닌 경우만)
            if storybook_path:
                # 1. .storybook/main.js 생성
                main_config = self._generate_storybook_main_config(config)
                main_path = os.path.join(storybook_path, "main.js")
                with open(main_path, 'w', encoding='utf-8') as f:
                    f.write(main_config)
                created_files.append(main_path)
                
                # 2. .storybook/preview.js 생성
                preview_config = self._generate_storybook_preview_config(config)
                preview_path = os.path.join(storybook_path, "preview.js")
                with open(preview_path, 'w', encoding='utf-8') as f:
                    f.write(preview_config)
                created_files.append(preview_path)
            
            # 3. 각 컴포넌트별 스토리 파일 생성 (기존 구조에 맞게)
            for component in components:
                story_content = self._generate_component_story(component, config)
                
                # 컴포넌트 타입에 따라 디렉토리 결정
                component_dir = self._get_component_directory(component, config)
                component_path = os.path.join(src_path, component_dir, component.name.lower())
                os.makedirs(component_path, exist_ok=True)
                
                story_filename = f"{component.name}.stories.{self._get_story_extension(config.framework)}"
                story_path = os.path.join(component_path, story_filename)
                with open(story_path, 'w', encoding='utf-8') as f:
                    f.write(story_content)
                created_files.append(story_path)
            
            logger.info(f"스토리북 파일 생성 완료: {len(created_files)}개 파일")
            return created_files
            
        except Exception as e:
            logger.error(f"스토리북 파일 생성 실패: {e}")
            return created_files
    
    def _get_component_directory(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """컴포넌트 타입에 따라 디렉토리 결정"""
        if config.ui_library == "cmp-ui":
            # CMP UI 라이브러리 구조에 맞게 분류
            component_type = component.component_type
            
            if component_type == "button":
                return "form-elements/input-components"
            elif component_type == "input":
                return "form-elements/input-components"
            elif component_type == "card":
                return "display/card"
            elif component_type == "table":
                return "display/container"
            elif component_type == "modal":
                return "display/overlays"
            elif component_type == "form":
                return "form-elements/structures"
            elif component_type == "navigation":
                return "navigation/navigator"
            else:
                return "display/container"
        else:
            return "components"
    
    def _generate_storybook_main_config(self, config: StorybookConfig) -> str:
        """스토리북 main.js 설정 생성 - 기존 프로젝트 구조에 맞게 수정"""
        if config.framework == "vue" and config.ui_library == "cmp-ui":
            return f"""module.exports = {{
  "stories": [
    "../src/**/*.stories.@(js|jsx|ts|tsx|mdx)"
  ],
  "addons": [
    "@storybook/addon-links",
    "@storybook/addon-essentials",
    "@storybook/addon-interactions"
  ],
  "framework": {{
    "name": "@storybook/vue3-vite",
    "options": {{}}
  }},
  "docs": {{
    "autodocs": "tag"
  }},
  "typescript": {{
    "check": false,
    "reactDocgen": "react-docgen-typescript",
    "reactDocgenTypescriptOptions": {{
      "shouldExtractLiteralValuesFromEnum": true,
      "propFilter": (prop) => (prop.parent ? !/node_modules/.test(prop.parent.fileName) : true)
    }}
  }}
}};"""
        elif config.framework == "react":
            return f"""module.exports = {{
  "stories": [
    "../**/*.stories.@(js|jsx|ts|tsx|mdx)"
  ],
  "addons": [
    "@storybook/addon-links",
    "@storybook/addon-essentials",
    "@storybook/addon-interactions"
  ],
  "framework": {{
    "name": "@storybook/react-vite",
    "options": {{}}
  }},
  "docs": {{
    "autodocs": "tag"
  }}
}};"""
        else:
            return f"""module.exports = {{
  "stories": [
    "../src/**/*.stories.@(js|jsx|ts|tsx|mdx)"
  ],
  "addons": [
    "@storybook/addon-links",
    "@storybook/addon-essentials",
    "@storybook/addon-interactions"
  ],
  "framework": {{
    "name": "@storybook/vue3-vite",
    "options": {{}}
  }},
  "docs": {{
    "autodocs": "tag"
  }}
}};"""
    
    def _generate_storybook_preview_config(self, config: StorybookConfig) -> str:
        """스토리북 preview.js 설정 생성"""
        ui_library_imports = self._get_ui_library_imports(config.ui_library)
        
        return f"""import {{ configure }} from '@storybook/react';

// UI 라이브러리 스타일 임포트
{ui_library_imports}

// 글로벌 파라미터 설정
export const parameters = {{
  actions: {{ argTypesRegex: "^on[A-Z].*" }},
  controls: {{
    matchers: {{
      color: /(background|color)$/i,
      date: /Date$/,
    }},
  }},
  docs: {{
    autodocs: 'tag',
  }},
}};

// 글로벌 데코레이터 설정
export const decorators = [
  (Story) => (
    <div style={{{
      padding: '20px',
      fontFamily: 'system-ui, -apple-system, sans-serif'
    }}>
      <Story />
    </div>
  ),
];
"""
    
    def _get_ui_library_imports(self, ui_library: str) -> str:
        """UI 라이브러리 임포트 구문 생성"""
        imports = {
            "antd": "import 'antd/dist/reset.css';",
            "element-plus": "import 'element-plus/dist/index.css';",
            "vuetify": "import 'vuetify/styles';",
            "quasar": "import 'quasar/dist/quasar.css';",
            "cmp-ui": "import '@cmp-ui/core/dist/index.css';"
        }
        return imports.get(ui_library, "// UI 라이브러리 스타일 없음")
    
    def _get_story_extension(self, framework: str) -> str:
        """프레임워크별 스토리 파일 확장자"""
        return "js" if framework == "react" else "js"
    
    def _generate_component_story(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """컴포넌트 스토리 생성"""
        if config.framework == "react":
            return self._generate_react_story(component, config)
        elif config.framework == "vue":
            return self._generate_vue_story(component, config)
        else:
            return self._generate_react_story(component, config)
    
    def _generate_react_story(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """React 컴포넌트 스토리 생성"""
        ui_library_import = self._get_ui_library_component_import(component, config.ui_library)
        
        return f"""import React from 'react';
import {{ Meta, StoryObj }} from '@storybook/react';
{ui_library_import}

const meta = {{
  title: 'Components/{component.name}',
  component: {component.name},
  parameters: {{
    layout: 'centered',
    docs: {{
      description: {{
        component: '{component.description or "Figma에서 생성된 컴포넌트"}'
      }}
    }}
  }},
  tags: ['autodocs'],
  argTypes: {{
    // 컴포넌트 속성 정의
  }},
}};

export default meta;
type Story = StoryObj<typeof meta>;

// 기본 스토리
export const Default: Story = {{
  args: {{
    // 기본 속성
  }},
}};

// 호버 상태
export const Hover: Story = {{
  args: {{
    hover: true,
  }},
}};

// 비활성화 상태
export const Disabled: Story = {{
  args: {{
    disabled: true,
  }},
}};

// 다양한 크기
export const Sizes: Story = {{
  render: () => (
    <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
      <{component.name} size="small">Small</{component.name}>
      <{component.name} size="medium">Medium</{component.name}>
      <{component.name} size="large">Large</{component.name}>
    </div>
  ),
}};

// 다양한 색상
export const Colors: Story = {{
  render: () => (
    <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
      <{component.name} type="primary">Primary</{component.name}>
      <{component.name} type="secondary">Secondary</{component.name}>
      <{component.name} type="success">Success</{component.name}>
      <{component.name} type="warning">Warning</{component.name}>
      <{component.name} type="error">Error</{component.name}>
    </div>
  ),
}};
"""
    
    def _generate_vue_story(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """Vue 컴포넌트 스토리 생성 - 기존 프로젝트 구조에 맞게 수정"""
        if config.ui_library == "cmp-ui":
            return self._generate_cmp_ui_story(component, config)
        else:
            return self._generate_generic_vue_story(component, config)
    
    def _generate_cmp_ui_story(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """CMP UI 라이브러리용 스토리 생성"""
        component_name = component.name
        component_type = component.component_type
        
        # CMP UI 컴포넌트별 특화된 스토리 생성
        if component_type == "button":
            return f"""import {component_name} from './{component_name}.vue';
import type {{ Meta, StoryObj }} from '@storybook/vue3-vite';

const meta = {{
  component: {component_name},
  tags: ['autodocs'],
  parameters: {{
    componentSubtitle: 'CMP 디자인 시스템의 {component_name} 컴포넌트입니다.',
    docs: {{
      description: {{
        component: `
## 기본
- CMP 디자인 시스템의 {component_name} 컴포넌트
- 다양한 상태와 크기를 지원합니다

## 사용법
- Primary: 주요 액션에 사용
- Secondary: 보조 액션에 사용
- Ghost: 텍스트 버튼에 사용

## 관련 링크
- <a href="https://okestro.atlassian.net/wiki/x/KoSTdw" target="_blank" rel="noopener noreferrer">디자인 가이드라인</a>
- <a href="#" target="_blank" rel="noopener noreferrer">피그마</a>
        `,
      }},
    }},
  }},
  args: {{
    type: 'primary',
    size: 'default',
    disabled: false,
    loading: false,
  }},
}} as Meta<typeof {component_name}>;

export default meta;
type Story = StoryObj<typeof {component_name}>;

// 기본 버튼
export const Default: Story = {{
  args: {{
    type: 'primary',
    size: 'default',
  }},
  render: (args) => ({{
    components: {{ {component_name} }},
    setup() {{
      return {{ args }};
    }},
    template: `
      <{component_name} v-bind="args">
        Button Text
      </{component_name}>
    `
  }}),
}};

// 다양한 타입
export const Types: Story = {{
  render: () => ({{
    components: {{ {component_name} }},
    template: `
      <div style="display: flex; gap: 16px; align-items: center;">
        <{component_name} type="primary">Primary</{component_name}>
        <{component_name} type="secondary">Secondary</{component_name}>
        <{component_name} type="ghost">Ghost</{component_name}>
        <{component_name} type="link">Link</{component_name}>
      </div>
    `
  }}),
}};

// 다양한 크기
export const Sizes: Story = {{
  render: () => ({{
    components: {{ {component_name} }},
    template: `
      <div style="display: flex; gap: 16px; align-items: center;">
        <{component_name} size="small">Small</{component_name}>
        <{component_name} size="default">Default</{component_name}>
        <{component_name} size="large">Large</{component_name}>
      </div>
    `
  }}),
}};

// 비활성화 상태
export const Disabled: Story = {{
  args: {{
    disabled: true,
  }},
  render: (args) => ({{
    components: {{ {component_name} }},
    setup() {{
      return {{ args }};
    }},
    template: `
      <{component_name} v-bind="args">
        Disabled Button
      </{component_name}>
    `
  }}),
}};

// 로딩 상태
export const Loading: Story = {{
  args: {{
    loading: true,
  }},
  render: (args) => ({{
    components: {{ {component_name} }},
    setup() {{
      return {{ args }};
    }},
    template: `
      <{component_name} v-bind="args">
        Loading Button
      </{component_name}>
    `
  }}),
}};
"""
        else:
            return f"""import {component_name} from './{component_name}.vue';
import type {{ Meta, StoryObj }} from '@storybook/vue3-vite';

const meta = {{
  component: {component_name},
  tags: ['autodocs'],
  parameters: {{
    componentSubtitle: 'CMP 디자인 시스템의 {component_name} 컴포넌트입니다.',
    docs: {{
      description: {{
        component: `
## 기본
- CMP 디자인 시스템의 {component_name} 컴포넌트
- Figma에서 자동 생성된 컴포넌트

## 관련 링크
- <a href="https://okestro.atlassian.net/wiki/x/KoSTdw" target="_blank" rel="noopener noreferrer">디자인 가이드라인</a>
- <a href="#" target="_blank" rel="noopener noreferrer">피그마</a>
        `,
      }},
    }},
  }},
  args: {{
    // 기본 속성
  }},
}} as Meta<typeof {component_name}>;

export default meta;
type Story = StoryObj<typeof {component_name}>;

// 기본 스토리
export const Default: Story = {{
  args: {{
    // 기본 속성
  }},
  render: (args) => ({{
    components: {{ {component_name} }},
    setup() {{
      return {{ args }};
    }},
    template: `
      <{component_name} v-bind="args">
        <slot />
      </{component_name}>
    `
  }}),
}};
"""
    
    def _generate_generic_vue_story(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """일반 Vue 컴포넌트 스토리 생성"""
        ui_library_import = self._get_ui_library_component_import(component, config.ui_library)
        
        return f"""{ui_library_import}
import type {{ Meta, StoryObj }} from '@storybook/vue3';

const meta = {{
  title: 'Components/{component.name}',
  component: {component.name},
  parameters: {{
    layout: 'centered',
    docs: {{
      description: {{
        component: '{component.description or "Figma에서 생성된 컴포넌트"}'
      }}
    }}
  }},
  tags: ['autodocs'],
  argTypes: {{
    // 컴포넌트 속성 정의
  }},
}};

export default meta;
type Story = StoryObj<typeof meta>;

// 기본 스토리
export const Default: Story = {{
  args: {{
    // 기본 속성
  }},
}};

// 호버 상태
export const Hover: Story = {{
  args: {{
    hover: true,
  }},
}};

// 비활성화 상태
export const Disabled: Story = {{
  args: {{
    disabled: true,
  }},
}};

// 다양한 크기
export const Sizes: Story = {{
  render: () => ({{
    components: {{ {component.name} }},
    template: `
      <div style="display: flex; gap: 16px; align-items: center;">
        <{component.name} size="small">Small</{component.name}>
        <{component.name} size="medium">Medium</{component.name}>
        <{component.name} size="large">Large</{component.name}>
      </div>
    `
  }}),
}};

// 다양한 색상
export const Colors: Story = {{
  render: () => ({{
    components: {{ {component.name} }},
    template: `
      <div style="display: flex; gap: 16px; align-items: center;">
        <{component.name} type="primary">Primary</{component.name}>
        <{component.name} type="secondary">Secondary</{component.name}>
        <{component.name} type="success">Success</{component.name}>
        <{component.name} type="warning">Warning</{component.name}>
        <{component.name} type="error">Error</{component.name}>
      </div>
    `
  }}),
}};
"""
    
    def _get_ui_library_component_import(self, component: ComponentInfo, ui_library: str) -> str:
        """UI 라이브러리 컴포넌트 임포트 구문 생성"""
        component_name = component.name
        
        imports = {
            "antd": f"import {{ {component_name} }} from 'antd';",
            "element-plus": f"import {{ {component_name} }} from 'element-plus';",
            "vuetify": f"import {{ {component_name} }} from 'vuetify/components';",
            "quasar": f"import {{ {component_name} }} from 'quasar';",
            "cmp-ui": f"import {{ {component_name} }} from '@cmp-ui/core';"
        }
        
        return imports.get(ui_library, f"// {component_name} 컴포넌트 임포트 필요")
    
    def _generate_component_templates(self, components: List[ComponentInfo], config: StorybookConfig) -> List[str]:
        """컴포넌트 템플릿 파일 생성 - 기존 프로젝트 구조에 맞게 수정"""
        created_files = []
        
        try:
            # output_path를 직접 사용 (이미 정확한 경로가 전달됨)
            src_path = config.output_path
            
            # CMP UI의 경우 이미 libs/shared/ui/src 경로를 받음
            if config.ui_library != "cmp-ui":
                # 일반 구조의 경우 src 하위에 생성
                src_path = os.path.join(config.output_path, "src")
            
            for component in components:
                # 컴포넌트 타입에 따라 디렉토리 결정
                component_dir = self._get_component_directory(component, config)
                component_path = os.path.join(src_path, component_dir, component.name.lower())
                os.makedirs(component_path, exist_ok=True)
                
                if config.framework == "react":
                    template_content = self._generate_react_component_template(component, config)
                    template_filename = f"{component.name}.{self._get_component_extension(config.framework)}"
                elif config.framework == "vue":
                    template_content = self._generate_vue_component_template(component, config)
                    template_filename = f"{component.name}.{self._get_component_extension(config.framework)}"
                else:
                    template_content = self._generate_vue_component_template(component, config)
                    template_filename = f"{component.name}.{self._get_component_extension(config.framework)}"
                
                template_path = os.path.join(component_path, template_filename)
                with open(template_path, 'w', encoding='utf-8') as f:
                    f.write(template_content)
                created_files.append(template_path)
                
                # CMP UI의 경우 SCSS 파일도 생성
                if config.ui_library == "cmp-ui":
                    scss_content = self._generate_component_scss(component)
                    scss_filename = f"{component.name.lower()}.scss"
                    scss_path = os.path.join(component_path, scss_filename)
                    with open(scss_path, 'w', encoding='utf-8') as f:
                        f.write(scss_content)
                    created_files.append(scss_path)
            
            logger.info(f"컴포넌트 템플릿 생성 완료: {len(created_files)}개 파일")
            return created_files
            
        except Exception as e:
            logger.error(f"컴포넌트 템플릿 생성 실패: {e}")
            return created_files
    
    def _generate_component_scss(self, component: ComponentInfo) -> str:
        """컴포넌트 SCSS 파일 생성 - okestro-cmp 프로젝트 규칙에 맞게"""
        component_name = component.name.lower()
        class_name = f"cmp-{component_name}"
        
        return f"""@use '@shared-style/src/scss/abstracts' as *;

#okestro-cmp {{
  .{class_name} {{
    &.ant-card {{
      position: relative;
      display: flex;
      flex-direction: column;
      width: 100%;
      background-color: var(--layer-01);
      border: 1px solid var(--border-subtle-01);
      border-radius: var(--radius-8);
      box-shadow: none;
      
      .ant-card-body {{
        @include typography(body2, var(--text-default));
        padding: var(--spacing-16);
      }}
    }}
    
    // 크기 변형
    &--small {{
      .ant-card-body {{
        padding: var(--spacing-12);
      }}
    }}
    
    &--large {{
      .ant-card-body {{
        padding: var(--spacing-24);
      }}
    }}
    
    // 상태 변형
    &--disabled {{
      opacity: 0.6;
      cursor: not-allowed;
      pointer-events: none;
    }}
    
    &--loading {{
      position: relative;
      
      &::after {{
        position: absolute;
        inset: 0;
        content: '';
        background-color: var(--layer-content-dim);
        border-radius: inherit;
      }}
    }}
  }}
}}
"""
    
    def _get_component_extension(self, framework: str) -> str:
        """프레임워크별 컴포넌트 파일 확장자"""
        return "tsx" if framework == "react" else "vue"
    
    def _generate_react_component_template(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """React 컴포넌트 템플릿 생성"""
        ui_library_import = self._get_ui_library_component_import(component, config.ui_library)
        
        return f"""import React from 'react';
import {{ {component.name}Props }} from './types';
{ui_library_import}

/**
 * {component.name} 컴포넌트
 * Figma에서 자동 생성된 컴포넌트
 * 
 * @param props - 컴포넌트 속성
 */
export const {component.name}: React.FC<{component.name}Props> = ({{
  children,
  className = '',
  ...props
}}) => {{
  return (
    <div className={`{component.name.lower()}-component ${{className}}`}}>
      {{children}}
    </div>
  );
}};

export default {component.name};
"""
    
    def _generate_vue_component_template(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """Vue 컴포넌트 템플릿 생성 - 기존 프로젝트 구조에 맞게 수정"""
        if config.ui_library == "cmp-ui":
            return self._generate_cmp_ui_vue_template(component, config)
        else:
            return self._generate_generic_vue_template(component, config)
    
    def _generate_cmp_ui_vue_template(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """CMP UI 라이브러리용 Vue 컴포넌트 템플릿 생성"""
        component_name = component.name
        component_type = component.component_type
        
        if component_type == "button":
            return f"""<template>
  <a-button
    :class="buttonClass"
    :type="type"
    :size="size"
    :disabled="disabled"
    :loading="loading"
    @click="handleClick"
  >
    <slot />
  </a-button>
</template>

<script setup lang="ts">
import {{ computed }} from 'vue';

/**
 * {component_name} 컴포넌트
 * CMP 디자인 시스템의 버튼 컴포넌트
 * Figma에서 자동 생성된 컴포넌트
 */

interface Props {{
  type?: 'primary' | 'secondary' | 'ghost' | 'link';
  size?: 'small' | 'default' | 'large';
  disabled?: boolean;
  loading?: boolean;
  className?: string;
}}

const props = withDefaults(defineProps<Props>(), {{
  type: 'primary',
  size: 'default',
  disabled: false,
  loading: false,
  className: ''
}});

const emit = defineEmits<{{
  click: [event: MouseEvent];
}}>();

const buttonClass = computed(() => {{
  const classes = ['cmp-button'];
  
  if (props.className) {{
    classes.push(props.className);
  }}
  
  return classes.join(' ');
}});

const handleClick = (event: MouseEvent) => {{
  if (!props.disabled && !props.loading) {{
    emit('click', event);
  }}
}};
</script>

<style lang="scss">
@use './{component_name.lower()}.scss';
</style>
"""
        else:
            return f"""<template>
  <a-card :class="['cmp-{component_name.lower()}', {{ disabled: disabled }}]">
    <slot />
  </a-card>
</template>

<script setup lang="ts">
import {{ withDefaults }} from 'vue';

/**
 * {component_name} 컴포넌트
 * CMP 디자인 시스템의 {component_name} 컴포넌트
 * Figma에서 자동 생성된 컴포넌트
 */

interface Props {{
  className?: string;
  size?: 'small' | 'default' | 'large';
  disabled?: boolean;
}}

withDefaults(defineProps<Props>(), {{
  className: '',
  size: 'default',
  disabled: false
}});
</script>

<style lang="scss">
@use './{component_name.lower()}.scss';
</style>
"""
    
    def _generate_generic_vue_template(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """일반 Vue 컴포넌트 템플릿 생성"""
        return f"""<template>
  <div class="{component.name.lower()}-component" :class="className">
    <slot />
  </div>
</template>

<script setup lang="ts">
import {{ {component.name}Props }} from './types';

/**
 * {component.name} 컴포넌트
 * Figma에서 자동 생성된 컴포넌트
 */

defineProps<{component.name}Props>();
</script>

<style scoped>
.{component.name.lower()}-component {{
  /* 컴포넌트 스타일 */
}}
</style>
"""
    
    def _generate_package_json(self, framework: str, ui_library: str) -> str:
        """package.json 생성"""
        dependencies = self._get_framework_dependencies(framework, ui_library)
        
        return f"""{{
  "name": "figma-generated-storybook",
  "version": "1.0.0",
  "description": "Figma에서 자동 생성된 스토리북",
  "scripts": {{
    "storybook": "storybook dev -p 6006",
    "build-storybook": "storybook build",
    "test": "echo \\"Error: no test specified\\" && exit 1"
  }},
  "dependencies": {{
{dependencies}
  }},
  "devDependencies": {{
    "@storybook/addon-essentials": "^7.6.0",
    "@storybook/addon-interactions": "^7.6.0",
    "@storybook/addon-links": "^7.6.0",
    "@storybook/blocks": "^7.6.0",
    "@storybook/react": "^7.6.0",
    "@storybook/react-vite": "^7.6.0",
    "@storybook/vue3": "^7.6.0",
    "@storybook/vue3-vite": "^7.6.0",
    "storybook": "^7.6.0",
    "vite": "^5.0.0"
  }},
  "keywords": [
    "storybook",
    "figma",
    "components",
    "design-system"
  ],
  "author": "Figma Storybook Generator",
  "license": "MIT"
}}"""
    
    def _get_framework_dependencies(self, framework: str, ui_library: str) -> str:
        """프레임워크별 의존성 생성"""
        base_deps = {
            "react": [
                "react": "^18.2.0",
                "react-dom": "^18.2.0"
            ],
            "vue": [
                "vue": "^3.3.0"
            ]
        }
        
        ui_library_deps = {
            "antd": [
                "antd": "^5.12.0"
            ],
            "element-plus": [
                "element-plus": "^2.4.0"
            ],
            "vuetify": [
                "vuetify": "^3.4.0"
            ],
            "quasar": [
                "quasar": "^2.14.0"
            ],
            "cmp-ui": [
                "@cmp-ui/core": "^1.0.0"
            ]
        }
        
        # 기본 의존성
        deps = base_deps.get(framework, {})
        
        # UI 라이브러리 의존성 추가
        if ui_library in ui_library_deps:
            deps.update(ui_library_deps[ui_library])
        
        # JSON 문자열로 변환
        deps_str = ",\n".join([f'    "{k}": "{v}"' for k, v in deps.items()])
        return deps_str
    
    def _generate_type_definitions(self, components: List[ComponentInfo], config: StorybookConfig) -> List[str]:
        """타입 정의 파일 생성"""
        created_files = []
        
        try:
            types_dir = os.path.join(config.output_path, "types")
            os.makedirs(types_dir, exist_ok=True)
            
            # 공통 타입 정의 파일 생성
            common_types = self._generate_common_types(config)
            common_types_path = os.path.join(types_dir, "common.ts")
            with open(common_types_path, 'w', encoding='utf-8') as f:
                f.write(common_types)
            created_files.append(common_types_path)
            
            # 각 컴포넌트별 타입 정의 파일 생성
            for component in components:
                type_content = self._generate_component_types(component, config)
                type_filename = f"{component.name}.types.ts"
                type_path = os.path.join(types_dir, type_filename)
                with open(type_path, 'w', encoding='utf-8') as f:
                    f.write(type_content)
                created_files.append(type_path)
            
            logger.info(f"타입 정의 파일 생성 완료: {len(created_files)}개 파일")
            return created_files
            
        except Exception as e:
            logger.error(f"타입 정의 파일 생성 실패: {e}")
            return created_files
    
    def _generate_common_types(self, config: StorybookConfig) -> str:
        """공통 타입 정의 생성"""
        return f"""/**
 * 공통 타입 정의
 * Figma에서 자동 생성된 타입들
 */

export interface BaseComponentProps {{
  className?: string;
  children?: React.ReactNode;
  id?: string;
  'data-testid'?: string;
}}

export interface SizeProps {{
  size?: 'small' | 'medium' | 'large';
}}

export interface ColorProps {{
  color?: 'primary' | 'secondary' | 'success' | 'warning' | 'error';
}}

export interface StateProps {{
  disabled?: boolean;
  loading?: boolean;
  hover?: boolean;
  active?: boolean;
}}

export interface VariantProps {{
  variant?: 'default' | 'outlined' | 'filled' | 'text';
}}

export type ComponentSize = 'small' | 'medium' | 'large';
export type ComponentColor = 'primary' | 'secondary' | 'success' | 'warning' | 'error';
export type ComponentVariant = 'default' | 'outlined' | 'filled' | 'text';
export type ComponentState = 'default' | 'hover' | 'active' | 'disabled' | 'loading';

// 디자인 토큰 타입
export interface DesignTokens {{
  colors: Record<string, string>;
  typography: Record<string, TypographyToken>;
  spacing: Record<string, string>;
  borderRadius: Record<string, string>;
}}

export interface TypographyToken {{
  fontFamily: string;
  fontSize: string;
  fontWeight: string | number;
  lineHeight: string | number;
  letterSpacing?: string;
}}

// 스토리북 관련 타입
export interface StoryMeta {{
  title: string;
  component: React.ComponentType<any>;
  parameters?: Record<string, any>;
  argTypes?: Record<string, any>;
}}

export interface StoryArgs {{
  [key: string]: any;
}}
"""
    
    def _generate_component_types(self, component: ComponentInfo, config: StorybookConfig) -> str:
        """컴포넌트별 타입 정의 생성"""
        component_name = component.name
        
        return f"""/**
 * {component_name} 컴포넌트 타입 정의
 * Figma에서 자동 생성된 타입들
 */

import {{ BaseComponentProps, SizeProps, ColorProps, StateProps, VariantProps }} from './common';

export interface {component_name}Props extends BaseComponentProps, SizeProps, ColorProps, StateProps, VariantProps {{
  // {component_name} 특화 속성들
  text?: string;
  icon?: React.ReactNode;
  onClick?: (event: React.MouseEvent<HTMLButtonElement>) => void;
  onChange?: (value: any) => void;
  value?: any;
  placeholder?: string;
  label?: string;
  required?: boolean;
  error?: boolean;
  errorMessage?: string;
  helperText?: string;
}}

export interface {component_name}Ref {{
  focus: () => void;
  blur: () => void;
  getValue: () => any;
  setValue: (value: any) => void;
}}

// {component_name} 스토리북 스토리 타입
export interface {component_name}StoryArgs extends {component_name}Props {{
  // 스토리북 전용 속성들
  story?: string;
}}

export type {component_name}Story = {{
  args: {component_name}StoryArgs;
  render?: (args: {component_name}StoryArgs) => React.ReactElement;
}};
"""
    
    def generate_storybook_from_components(self, components: List[ComponentInfo], config: StorybookConfig) -> Dict[str, Any]:
        """
        컴포넌트 리스트에서 직접 스토리북 생성
        
        Args:
            components: 컴포넌트 정보 리스트
            config: 스토리북 설정
            
        Returns:
            생성 결과 딕셔너리
        """
        try:
            logger.info(f"컴포넌트에서 스토리북 생성 시작: {len(components)}개 컴포넌트")
            
            # 스토리북 파일 생성
            created_files = self._generate_storybook_files(components, config)
            
            # 컴포넌트 템플릿 생성
            component_files = self._generate_component_templates(components, config)
            created_files.extend(component_files)
            
            # 타입 정의 파일 생성
            type_files = self._generate_type_definitions(components, config)
            created_files.extend(type_files)
            
            logger.info(f"스토리북 생성 완료: {len(created_files)}개 파일 생성")
            
            return {
                "status": "success",
                "created_files": created_files,
                "components_count": len(components),
                "components": [{"name": comp.name, "type": comp.component_type} for comp in components],
                "config": {
                    "framework": config.framework,
                    "ui_library": config.ui_library,
                    "output_path": config.output_path
                }
            }
            
        except Exception as e:
            logger.error(f"스토리북 생성 실패: {e}")
            return {
                "status": "error",
                "message": str(e)
            }


# 전역 스토리북 생성기 인스턴스
storybook_generator = FigmaStorybookGenerator(figma_client)

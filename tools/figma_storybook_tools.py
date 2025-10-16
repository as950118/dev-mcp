"""
Figma 스토리북 생성 MCP 도구들
"""

import os
import logging
from typing import Dict, Any, List, Optional
from primitives.storybook_generator import FigmaStorybookGenerator, StorybookConfig, ComponentInfo
from clients.figma_client import figma_client

logger = logging.getLogger("FigmaStorybookTools")


def generate_storybook_from_figma_url(
    figma_url: str,
    output_path: str,
    framework: str = "react",
    ui_library: str = "antd"
) -> Dict[str, Any]:
    """
    Figma URL에서 스토리북 생성
    
    Args:
        figma_url: Figma 파일 URL
        output_path: 스토리북 출력 경로
        framework: 프레임워크 ('react', 'vue', 'angular')
        ui_library: UI 라이브러리 ('antd', 'element-plus', 'vuetify', 'quasar', 'cmp-ui')
        
    Returns:
        생성 결과 딕셔너리
    """
    try:
        logger.info(f"Figma 스토리북 생성 시작: {figma_url}")
        
        # 스토리북 설정 생성
        config = StorybookConfig(
            framework=framework,
            ui_library=ui_library,
            output_path=output_path
        )
        
        # 스토리북 생성기 인스턴스 생성
        generator = FigmaStorybookGenerator(figma_client)
        
        # 스토리북 생성
        result = generator.generate_storybook_from_figma(figma_url, config)
        
        logger.info(f"Figma 스토리북 생성 완료: {result.get('status', 'unknown')}")
        return result
        
    except Exception as e:
        logger.error(f"Figma 스토리북 생성 실패: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def extract_figma_components(figma_url: str) -> Dict[str, Any]:
    """
    Figma에서 컴포넌트 정보 추출
    
    Args:
        figma_url: Figma 파일 URL
        
    Returns:
        컴포넌트 정보 딕셔너리
    """
    try:
        logger.info(f"Figma 컴포넌트 추출 시작: {figma_url}")
        
        # 파일 키 추출
        file_key = figma_client.extract_file_key_from_url(figma_url)
        if not file_key:
            return {
                "status": "error",
                "message": "Figma URL에서 파일 키를 추출할 수 없습니다"
            }
        
        # 종합적인 디자인 정보 조회
        design_data = figma_client.get_comprehensive_design_info(file_key)
        if not design_data or design_data.get("error"):
            return {
                "status": "error",
                "message": f"Figma 데이터 조회 실패: {design_data.get('error', 'Unknown error')}"
            }
        
        # 컴포넌트 정보 추출
        components = []
        design_tokens = design_data.get("design_tokens", {})
        figma_components = design_tokens.get("components", [])
        
        for comp_data in figma_components:
            component_info = {
                "id": comp_data.get("id", ""),
                "name": comp_data.get("name", ""),
                "description": comp_data.get("description", ""),
                "componentSetId": comp_data.get("componentSetId")
            }
            components.append(component_info)
        
        # 페이지에서 추가 컴포넌트 추출
        pages = design_data.get("pages", [])
        page_components = []
        for page in pages:
            children = page.get("children", [])
            for child in children:
                if child.get("type") in ["COMPONENT", "INSTANCE"]:
                    page_components.append({
                        "id": child.get("id", ""),
                        "name": child.get("name", ""),
                        "type": child.get("type", ""),
                        "page": page.get("name", "")
                    })
        
        logger.info(f"Figma 컴포넌트 추출 완료: {len(components)}개 컴포넌트, {len(page_components)}개 페이지 컴포넌트")
        
        return {
            "status": "success",
            "file_info": design_data.get("file_info", {}),
            "components": components,
            "page_components": page_components,
            "design_tokens": {
                "colors": design_tokens.get("colors", {}),
                "typography": design_tokens.get("typography", {}),
                "components_count": len(components)
            },
            "total_components": len(components) + len(page_components)
        }
        
    except Exception as e:
        logger.error(f"Figma 컴포넌트 추출 실패: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def generate_storybook_from_components_list(
    components_data: List[Dict[str, Any]],
    output_path: str,
    framework: str = "react",
    ui_library: str = "antd"
) -> Dict[str, Any]:
    """
    컴포넌트 데이터 리스트에서 스토리북 생성
    
    Args:
        components_data: 컴포넌트 데이터 리스트
        output_path: 스토리북 출력 경로
        framework: 프레임워크 ('react', 'vue', 'angular')
        ui_library: UI 라이브러리 ('antd', 'element-plus', 'vuetify', 'quasar', 'cmp-ui')
        
    Returns:
        생성 결과 딕셔너리
    """
    try:
        logger.info(f"컴포넌트 리스트에서 스토리북 생성 시작: {len(components_data)}개 컴포넌트")
        
        # 컴포넌트 정보 객체 생성
        components = []
        for comp_data in components_data:
            component = ComponentInfo(
                id=comp_data.get("id", ""),
                name=comp_data.get("name", "Component"),
                description=comp_data.get("description", ""),
                component_type=comp_data.get("type", "generic"),
                properties=comp_data.get("properties", {}),
                variants=comp_data.get("variants", []),
                design_tokens=comp_data.get("design_tokens", {})
            )
            components.append(component)
        
        # 스토리북 설정 생성
        config = StorybookConfig(
            framework=framework,
            ui_library=ui_library,
            output_path=output_path
        )
        
        # 스토리북 생성기 인스턴스 생성
        generator = FigmaStorybookGenerator(figma_client)
        
        # 스토리북 생성
        result = generator.generate_storybook_from_components(components, config)
        
        logger.info(f"컴포넌트 리스트 스토리북 생성 완료: {result.get('status', 'unknown')}")
        return result
        
    except Exception as e:
        logger.error(f"컴포넌트 리스트 스토리북 생성 실패: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def create_storybook_config(
    output_path: str,
    framework: str = "react",
    ui_library: str = "antd",
    component_prefix: str = ""
) -> Dict[str, Any]:
    """
    스토리북 설정 파일 생성
    
    Args:
        output_path: 스토리북 출력 경로
        framework: 프레임워크 ('react', 'vue', 'angular')
        ui_library: UI 라이브러리 ('antd', 'element-plus', 'vuetify', 'quasar', 'cmp-ui')
        component_prefix: 컴포넌트 접두사
        
    Returns:
        생성 결과 딕셔너리
    """
    try:
        logger.info(f"스토리북 설정 생성 시작: {output_path}")
        
        # 출력 디렉토리 생성
        os.makedirs(output_path, exist_ok=True)
        os.makedirs(os.path.join(output_path, ".storybook"), exist_ok=True)
        
        # 스토리북 설정 생성기 인스턴스 생성
        generator = FigmaStorybookGenerator(figma_client)
        
        # 설정 파일들 생성
        created_files = []
        
        # main.js 생성
        main_config = generator._generate_storybook_main_config(
            StorybookConfig(framework=framework, ui_library=ui_library, output_path=output_path)
        )
        main_path = os.path.join(output_path, ".storybook", "main.js")
        with open(main_path, 'w', encoding='utf-8') as f:
            f.write(main_config)
        created_files.append(main_path)
        
        # preview.js 생성
        preview_config = generator._generate_storybook_preview_config(
            StorybookConfig(framework=framework, ui_library=ui_library, output_path=output_path)
        )
        preview_path = os.path.join(output_path, ".storybook", "preview.js")
        with open(preview_path, 'w', encoding='utf-8') as f:
            f.write(preview_config)
        created_files.append(preview_path)
        
        # package.json 생성
        package_json = generator._generate_package_json(framework, ui_library)
        package_path = os.path.join(output_path, "package.json")
        with open(package_path, 'w', encoding='utf-8') as f:
            f.write(package_json)
        created_files.append(package_path)
        
        logger.info(f"스토리북 설정 생성 완료: {len(created_files)}개 파일")
        
        return {
            "status": "success",
            "created_files": created_files,
            "config": {
                "framework": framework,
                "ui_library": ui_library,
                "output_path": output_path,
                "component_prefix": component_prefix
            }
        }
        
    except Exception as e:
        logger.error(f"스토리북 설정 생성 실패: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def analyze_figma_design_system(figma_url: str) -> Dict[str, Any]:
    """
    Figma 디자인 시스템 분석
    
    Args:
        figma_url: Figma 파일 URL
        
    Returns:
        디자인 시스템 분석 결과
    """
    try:
        logger.info(f"Figma 디자인 시스템 분석 시작: {figma_url}")
        
        # 파일 키 추출
        file_key = figma_client.extract_file_key_from_url(figma_url)
        if not file_key:
            return {
                "status": "error",
                "message": "Figma URL에서 파일 키를 추출할 수 없습니다"
            }
        
        # 종합적인 디자인 정보 조회
        design_data = figma_client.get_comprehensive_design_info(file_key)
        if not design_data or design_data.get("error"):
            return {
                "status": "error",
                "message": f"Figma 데이터 조회 실패: {design_data.get('error', 'Unknown error')}"
            }
        
        # 디자인 시스템 분석
        design_tokens = design_data.get("design_tokens", {})
        pages = design_data.get("pages", [])
        
        # 컴포넌트 카테고리 분석
        component_categories = {}
        for comp in design_tokens.get("components", []):
            comp_name = comp.get("name", "")
            category = _categorize_component(comp_name)
            if category not in component_categories:
                component_categories[category] = []
            component_categories[category].append(comp)
        
        # 색상 팔레트 분석
        color_palette = _analyze_color_palette(design_tokens.get("colors", {}))
        
        # 타이포그래피 분석
        typography_system = _analyze_typography_system(design_tokens.get("typography", {}))
        
        logger.info(f"Figma 디자인 시스템 분석 완료")
        
        return {
            "status": "success",
            "file_info": design_data.get("file_info", {}),
            "design_system": {
                "component_categories": component_categories,
                "color_palette": color_palette,
                "typography_system": typography_system,
                "total_components": len(design_tokens.get("components", [])),
                "total_colors": len(design_tokens.get("colors", {})),
                "total_typography": len(design_tokens.get("typography", {}))
            },
            "pages": pages,
            "recommendations": _generate_storybook_recommendations(component_categories, color_palette)
        }
        
    except Exception as e:
        logger.error(f"Figma 디자인 시스템 분석 실패: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def _categorize_component(component_name: str) -> str:
    """컴포넌트 카테고리 분류"""
    name_lower = component_name.lower()
    
    if any(keyword in name_lower for keyword in ["button", "btn"]):
        return "buttons"
    elif any(keyword in name_lower for keyword in ["input", "field", "form"]):
        return "forms"
    elif any(keyword in name_lower for keyword in ["card", "panel"]):
        return "cards"
    elif any(keyword in name_lower for keyword in ["modal", "dialog", "popup"]):
        return "modals"
    elif any(keyword in name_lower for keyword in ["nav", "menu", "sidebar"]):
        return "navigation"
    elif any(keyword in name_lower for keyword in ["table", "grid", "list"]):
        return "data-display"
    elif any(keyword in name_lower for keyword in ["icon", "image", "avatar"]):
        return "media"
    else:
        return "general"


def _analyze_color_palette(colors: Dict[str, Any]) -> Dict[str, Any]:
    """색상 팔레트 분석"""
    palette = {
        "primary": [],
        "secondary": [],
        "neutral": [],
        "semantic": []
    }
    
    for color_name, color_data in colors.items():
        name_lower = color_name.lower()
        
        if any(keyword in name_lower for keyword in ["primary", "main", "brand"]):
            palette["primary"].append({"name": color_name, "data": color_data})
        elif any(keyword in name_lower for keyword in ["secondary", "accent"]):
            palette["secondary"].append({"name": color_name, "data": color_data})
        elif any(keyword in name_lower for keyword in ["gray", "grey", "neutral", "text"]):
            palette["neutral"].append({"name": color_name, "data": color_data})
        elif any(keyword in name_lower for keyword in ["success", "error", "warning", "info"]):
            palette["semantic"].append({"name": color_name, "data": color_data})
        else:
            palette["neutral"].append({"name": color_name, "data": color_data})
    
    return palette


def _analyze_typography_system(typography: Dict[str, Any]) -> Dict[str, Any]:
    """타이포그래피 시스템 분석"""
    typography_system = {
        "headings": [],
        "body": [],
        "captions": []
    }
    
    for font_name, font_data in typography.items():
        name_lower = font_name.lower()
        
        if any(keyword in name_lower for keyword in ["heading", "title", "h1", "h2", "h3", "h4", "h5", "h6"]):
            typography_system["headings"].append({"name": font_name, "data": font_data})
        elif any(keyword in name_lower for keyword in ["body", "text", "paragraph"]):
            typography_system["body"].append({"name": font_name, "data": font_data})
        elif any(keyword in name_lower for keyword in ["caption", "small", "label"]):
            typography_system["captions"].append({"name": font_name, "data": font_data})
        else:
            typography_system["body"].append({"name": font_name, "data": font_data})
    
    return typography_system


def _generate_storybook_recommendations(component_categories: Dict[str, Any], color_palette: Dict[str, Any]) -> List[str]:
    """스토리북 생성 권장사항 생성"""
    recommendations = []
    
    # 컴포넌트 카테고리별 권장사항
    if "buttons" in component_categories:
        recommendations.append("버튼 컴포넌트들을 하나의 스토리로 그룹화하여 다양한 상태를 보여주세요")
    
    if "forms" in component_categories:
        recommendations.append("폼 컴포넌트들을 폼 스토리로 그룹화하여 유효성 검사 상태를 포함하세요")
    
    if "cards" in component_categories:
        recommendations.append("카드 컴포넌트들을 카드 스토리로 그룹화하여 다양한 콘텐츠 타입을 보여주세요")
    
    # 색상 팔레트 권장사항
    if color_palette.get("primary"):
        recommendations.append("Primary 색상들을 색상 팔레트 스토리로 생성하여 디자인 토큰을 문서화하세요")
    
    if color_palette.get("semantic"):
        recommendations.append("Semantic 색상들(성공, 오류, 경고)을 상태별 스토리로 생성하세요")
    
    # 일반 권장사항
    recommendations.extend([
        "각 컴포넌트에 대해 Default, Hover, Disabled 상태의 스토리를 생성하세요",
        "컴포넌트의 다양한 크기와 변형을 보여주는 스토리를 추가하세요",
        "디자인 토큰을 별도의 스토리로 문서화하여 디자인 시스템을 체계적으로 관리하세요"
    ])
    
    return recommendations

"""
Figma API 클라이언트
"""

import logging
import os
from typing import Dict, Any, Optional, List

import requests
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

logger = logging.getLogger("FigmaClient")


def _record_figma_access(
    operation: str,
    resource: str,
    *,
    extra_args: Optional[Dict[str, Any]] = None,
    status: str = "success",
    error_message: Optional[str] = None,
) -> None:
    try:
        from clients.api_audit import record_figma_api_access

        record_figma_api_access(
            operation=operation,
            resource=resource,
            extra_args=extra_args,
            status=status,
            error_message=error_message,
        )
    except Exception as e:
        logger.debug(f"Figma API audit log skip/fail: {e}")


class FigmaClient:
    """Figma API와 상호작용하는 클라이언트"""
    
    def __init__(self, api_token: Optional[str] = None):
        """
        Figma 클라이언트 초기화
        
        Args:
            api_token: Figma API 토큰 (환경변수에서 자동 로드 가능)
        """
        self.api_token = api_token or os.getenv("FIGMA_API_TOKEN")
        if not self.api_token:
            logger.warning("Figma API 토큰이 설정되지 않았습니다. FIGMA_API_TOKEN 환경변수를 설정해주세요.")
        
        self.base_url = "https://api.figma.com/v1"
        self.headers = {
            "X-Figma-Token": self.api_token,
            "Content-Type": "application/json"
        }
    
    def get_file_styles(self, file_key: str) -> Optional[Dict[str, Any]]:
        """
        피그마 파일의 스타일 정보 조회
        
        Args:
            file_key: Figma 파일 키
            
        Returns:
            스타일 정보 딕셔너리 또는 None
        """
        if not self.api_token:
            logger.error("Figma API 토큰이 설정되지 않았습니다")
            return None
            
        try:
            url = f"{self.base_url}/files/{file_key}/styles"
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            styles_data = response.json()
            logger.info(f"Figma 스타일 정보 조회 성공: {file_key}")
            return styles_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma 스타일 정보 조회 실패: {e}")
            return None
        except Exception as e:
            logger.error(f"예상치 못한 오류: {e}")
            return None

    def get_file_components(self, file_key: str) -> Optional[Dict[str, Any]]:
        """
        피그마 파일의 컴포넌트 정보 조회
        
        Args:
            file_key: Figma 파일 키
            
        Returns:
            컴포넌트 정보 딕셔너리 또는 None
        """
        if not self.api_token:
            logger.error("Figma API 토큰이 설정되지 않았습니다")
            return None
            
        try:
            url = f"{self.base_url}/files/{file_key}/components"
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            components_data = response.json()
            logger.info(f"Figma 컴포넌트 정보 조회 성공: {file_key}")
            return components_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma 컴포넌트 정보 조회 실패: {e}")
            return None
        except Exception as e:
            logger.error(f"예상치 못한 오류: {e}")
            return None

    def get_file_info(self, file_key: str, depth: int = None, record_audit: bool = True) -> Optional[Dict[str, Any]]:
        """
        Figma 파일 정보 조회 (큰 파일 대응)
        
        Args:
            file_key: Figma 파일 키 (URL에서 추출)
            depth: 깊이 제한 (큰 파일의 경우 1 권장)
            
        Returns:
            파일 정보 딕셔너리 또는 None
        """
        if not self.api_token:
            logger.error("Figma API 토큰이 설정되지 않았습니다")
            return None
            
        try:
            url = f"{self.base_url}/files/{file_key}"
            params = {}
            if depth is not None:
                params['depth'] = depth
            
            # 타임아웃 설정 (60초로 증가)
            response = requests.get(url, headers=self.headers, params=params, timeout=60)
            
            # 400 오류 시 깊이 제한으로 재시도
            if response.status_code == 400 and depth is None:
                logger.warning(f"파일이 너무 큽니다. 깊이 제한으로 재시도: {file_key}")
                params['depth'] = 1
                response = requests.get(url, headers=self.headers, params=params, timeout=60)
            
            response.raise_for_status()
            
            file_data = response.json()
            logger.info(f"Figma 파일 정보 조회 성공: {file_key}")
            if record_audit:
                _record_figma_access(
                    "get_file_info",
                    file_key,
                    extra_args={"depth": depth, "title": file_data.get("name")},
                )
            return file_data
            
        except requests.exceptions.Timeout as e:
            logger.error(f"Figma 파일 정보 조회 타임아웃: {e}")
            if record_audit:
                _record_figma_access(
                    "get_file_info",
                    file_key,
                    extra_args={"depth": depth},
                    status="error",
                    error_message=str(e),
                )
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma 파일 정보 조회 실패: {e}")
            if record_audit:
                _record_figma_access(
                    "get_file_info",
                    file_key,
                    extra_args={"depth": depth},
                    status="error",
                    error_message=str(e),
                )
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"응답 상태 코드: {e.response.status_code}")
                logger.error(f"응답 내용: {e.response.text}")
            return None
        except Exception as e:
            logger.error(f"예상치 못한 오류: {e}")
            return None
    
    def get_file_nodes(
        self,
        file_key: str,
        node_ids: List[str],
        record_audit: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """
        특정 노드들의 정보 조회
        
        Args:
            file_key: Figma 파일 키
            node_ids: 조회할 노드 ID 리스트
            
        Returns:
            노드 정보 딕셔너리 또는 None
        """
        if not self.api_token:
            return None
            
        try:
            nodes_param = ",".join(node_ids)
            url = f"{self.base_url}/files/{file_key}/nodes"
            params = {"ids": nodes_param}

            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            nodes_data = response.json()
            logger.info(f"Figma 노드 정보 조회 성공: {len(node_ids)}개 노드")
            if record_audit:
                _record_figma_access(
                    "get_file_nodes",
                    file_key,
                    extra_args={"node_ids": node_ids, "title": nodes_data.get("name")},
                )
            return nodes_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma 노드 정보 조회 실패: {e}")
            if record_audit:
                _record_figma_access(
                    "get_file_nodes",
                    file_key,
                    extra_args={"node_ids": node_ids},
                    status="error",
                    error_message=str(e),
                )
            return None
    
    def get_file_images(self, file_key: str, node_ids: List[str], 
                       image_format: str = "png", scale: float = 1.0) -> Optional[Dict[str, Any]]:
        """
        노드들의 이미지 URL 조회
        
        Args:
            file_key: Figma 파일 키
            node_ids: 이미지로 내보낼 노드 ID 리스트
            image_format: 이미지 포맷 (png, jpg, svg, pdf)
            scale: 이미지 스케일 (0.01 ~ 4.0)
            
        Returns:
            이미지 URL 딕셔너리 또는 None
        """
        if not self.api_token:
            return None
            
        try:
            nodes_param = ",".join(node_ids)
            url = f"{self.base_url}/images/{file_key}"
            params = {
                "ids": nodes_param,
                "format": image_format,
                "scale": scale
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            images_data = response.json()
            logger.info(f"Figma 이미지 URL 조회 성공: {len(node_ids)}개 이미지")
            return images_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma 이미지 URL 조회 실패: {e}")
            return None
    
    def extract_design_tokens(self, file_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Figma 파일에서 디자인 토큰 추출
        
        Args:
            file_data: get_file_info()로 조회한 파일 데이터
            
        Returns:
            추출된 디자인 토큰 정보
        """
        design_tokens = {
            "colors": {},
            "typography": {},
            "spacing": {},
            "components": []
        }
        
        try:
            # 색상 추출 (스타일에서)
            if "styles" in file_data:
                for style_id, style in file_data["styles"].items():
                    if style.get("styleType") == "FILL":
                        design_tokens["colors"][style.get("name", style_id)] = {
                            "id": style_id,
                            "description": style.get("description", "")
                        }
                    elif style.get("styleType") == "TEXT":
                        design_tokens["typography"][style.get("name", style_id)] = {
                            "id": style_id,
                            "description": style.get("description", "")
                        }
            
            # 컴포넌트 추출
            if "components" in file_data:
                for comp_id, component in file_data["components"].items():
                    design_tokens["components"].append({
                        "id": comp_id,
                        "name": component.get("name", ""),
                        "description": component.get("description", ""),
                        "componentSetId": component.get("componentSetId")
                    })
            
            logger.info("디자인 토큰 추출 완료")
            return design_tokens
            
        except Exception as e:
            logger.error(f"디자인 토큰 추출 실패: {e}")
            return design_tokens
    
    def get_comprehensive_design_info(self, file_key: str, 
                                    node_ids: Optional[List[str]] = None,
                                    force_full_structure: bool = False) -> Dict[str, Any]:
        """
        종합적인 디자인 정보 조회 (큰 파일 대응)
        
        Args:
            file_key: Figma 파일 키
            node_ids: 특정 노드들 (없으면 전체 파일 분석)
            force_full_structure: 전체 구조 강제 조회 (타임아웃 위험)
            
        Returns:
            종합 디자인 정보
        """
        result = {
            "file_info": None,
            "design_tokens": {},
            "components": [],
            "pages": [],
            "images": None,
            "error": None
        }
        
        try:
            # 1. 파일 기본 정보 조회 (depth=1로 제한)
            logger.info(f"파일 정보 조회 시작: {file_key}")
            file_info = self.get_file_info(file_key, depth=1, record_audit=False)
            
            if not file_info:
                result["error"] = "파일 정보를 가져올 수 없습니다. 파일이 존재하지 않거나 접근 권한이 없습니다."
                _record_figma_access(
                    "get_comprehensive_design_info",
                    file_key,
                    extra_args={"force_full_structure": force_full_structure},
                    status="error",
                    error_message=result["error"],
                )
                return result
            
            result["file_info"] = {
                "name": file_info.get("name", ""),
                "lastModified": file_info.get("lastModified", ""),
                "version": file_info.get("version", ""),
                "role": file_info.get("role", "")
            }
            
            # 2. 스타일 정보 별도 조회
            logger.info("스타일 정보 별도 조회")
            styles_data = self.get_file_styles(file_key)
            if styles_data and "meta" in styles_data and "styles" in styles_data["meta"]:
                styles = styles_data["meta"]["styles"]
                logger.info(f"스타일 {len(styles)}개 발견")
            else:
                styles = {}
                logger.info("스타일 정보 없음")
            
            # 3. 컴포넌트 정보 별도 조회
            logger.info("컴포넌트 정보 별도 조회")
            components_data = self.get_file_components(file_key)
            if components_data and "meta" in components_data and "components" in components_data["meta"]:
                components = components_data["meta"]["components"]
                logger.info(f"컴포넌트 {len(components)}개 발견")
            else:
                components = {}
                logger.info("컴포넌트 정보 없음")
            
            # 4. 디자인 토큰 추출 (별도 조회한 정보 사용)
            result["design_tokens"] = self.extract_design_tokens_from_separate_sources(
                styles, components
            )
            
            # 5. 페이지 정보 추출 (상세 정보 포함)
            if "document" in file_info and "children" in file_info["document"]:
                for page in file_info["document"]["children"]:
                    page_info = {
                        "id": page.get("id", ""),
                        "name": page.get("name", ""),
                        "type": page.get("type", ""),
                        "children_count": len(page.get("children", [])) if "children" in page else 0
                    }
                    
                    # 전체 구조 모드에서는 하위 요소 정보도 포함
                    if force_full_structure and "children" in page:
                        page_info["children"] = []
                        for child in page["children"][:10]:  # 처음 10개만 (너무 많으면 제한)
                            page_info["children"].append({
                                "id": child.get("id", ""),
                                "name": child.get("name", ""),
                                "type": child.get("type", "")
                            })
                    
                    result["pages"].append(page_info)
            
            # 6. 특정 노드가 지정된 경우 이미지 URL 생성
            if node_ids:
                images = self.get_file_images(file_key, node_ids)
                result["images"] = images
            
            logger.info(f"종합 디자인 정보 조회 완료: {file_key}")
            _record_figma_access(
                "get_comprehensive_design_info",
                file_key,
                extra_args={
                    "force_full_structure": force_full_structure,
                    "node_ids": node_ids,
                },
            )
            return result
            
        except Exception as e:
            logger.error(f"종합 디자인 정보 조회 실패: {e}")
            result["error"] = str(e)
            _record_figma_access(
                "get_comprehensive_design_info",
                file_key,
                extra_args={"force_full_structure": force_full_structure},
                status="error",
                error_message=str(e),
            )
            return result

    def extract_design_tokens_from_separate_sources(self, styles: List[Dict[str, Any]], 
                                                  components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        별도 조회한 스타일과 컴포넌트 정보에서 디자인 토큰 추출
        
        Args:
            styles: 스타일 메타데이터 리스트
            components: 컴포넌트 메타데이터 리스트
            
        Returns:
            디자인 토큰 딕셔너리
        """
        design_tokens = {
            "colors": {},
            "typography": {},
            "components": []
        }
        
        try:
            # 스타일에서 색상과 타이포그래피 추출
            for style in styles:
                style_name = style.get("name", "")
                style_type = style.get("styleType", "")
                
                if style_type == "FILL":
                    design_tokens["colors"][style_name] = {
                        "id": style.get("key", ""),
                        "description": style.get("description", ""),
                        "styleType": style_type
                    }
                elif style_type == "TEXT":
                    design_tokens["typography"][style_name] = {
                        "id": style.get("key", ""),
                        "description": style.get("description", ""),
                        "styleType": style_type
                    }
            
            # 컴포넌트 추출
            for component in components:
                design_tokens["components"].append({
                    "id": component.get("key", ""),
                    "name": component.get("name", ""),
                    "description": component.get("description", ""),
                    "componentSetId": component.get("componentSetId")
                })
            
            logger.info(f"디자인 토큰 추출 완료 - 색상: {len(design_tokens['colors'])}, "
                       f"타이포그래피: {len(design_tokens['typography'])}, "
                       f"컴포넌트: {len(design_tokens['components'])}")
            return design_tokens
            
        except Exception as e:
            logger.error(f"디자인 토큰 추출 실패: {e}")
            return design_tokens
    
    @staticmethod
    def extract_file_key_from_url(figma_url: str) -> Optional[str]:
        """
        Figma URL에서 파일 키 추출
        
        Args:
            figma_url: Figma 파일 URL
            
        Returns:
            파일 키 또는 None
        """
        try:
            # figma.com/file/ 또는 figma.com/design/ 패턴 처리
            if "figma.com/file/" in figma_url:
                # 구형 URL: https://www.figma.com/file/FILE_KEY/File-Name
                parts = figma_url.split("figma.com/file/")[1]
                file_key = parts.split("/")[0]
                return file_key
            elif "figma.com/design/" in figma_url:
                # 신형 URL: https://www.figma.com/design/FILE_KEY/File-Name
                parts = figma_url.split("figma.com/design/")[1]
                file_key = parts.split("/")[0]
                return file_key
            else:
                logger.warning(f"지원되지 않는 Figma URL 형식: {figma_url}")
                return None
                
        except Exception as e:
            logger.error(f"URL에서 파일 키 추출 실패: {e}")
            return None

    @staticmethod
    def extract_node_id_from_url(figma_url: str) -> Optional[str]:
        """
        Figma URL에서 노드 ID 추출
        
        Args:
            figma_url: Figma 파일 URL (node-id 파라미터 포함)
            
        Returns:
            노드 ID 또는 None
        """
        try:
            import urllib.parse
            
            # URL 파싱
            parsed_url = urllib.parse.urlparse(figma_url)
            query_params = urllib.parse.parse_qs(parsed_url.query)
            
            # node-id 파라미터 추출
            if 'node-id' in query_params:
                node_id = query_params['node-id'][0]
                # 하이픈을 콜론으로 변환 (Figma API 형식)
                node_id = node_id.replace('-', ':')
                logger.info(f"노드 ID 추출 성공: {node_id}")
                return node_id
            else:
                logger.info("URL에 node-id 파라미터가 없습니다")
                return None
                
        except Exception as e:
            logger.error(f"노드 ID 추출 실패: {e}")
            return None

    def get_specific_design_from_url(self, figma_url: str) -> Dict[str, Any]:
        """
        피그마 URL에서 특정 디자인 요소 정보 조회
        
        Args:
            figma_url: 피그마 파일 URL (node-id 포함)
            
        Returns:
            디자인 정보 딕셔너리
        """
        result = {
            "file_info": None,
            "node_info": None,
            "design_analysis": {},
            "error": None
        }
        
        try:
            # 1. 파일 키와 노드 ID 추출
            file_key = self.extract_file_key_from_url(figma_url)
            node_id = self.extract_node_id_from_url(figma_url)
            
            if not file_key:
                result["error"] = "피그마 URL에서 파일 키를 추출할 수 없습니다"
                _record_figma_access(
                    "get_design_from_url",
                    figma_url,
                    status="error",
                    error_message=result["error"],
                )
                return result
            
            if not node_id:
                result["error"] = "피그마 URL에서 노드 ID를 추출할 수 없습니다"
                _record_figma_access(
                    "get_design_from_url",
                    file_key,
                    extra_args={"figma_url": figma_url},
                    status="error",
                    error_message=result["error"],
                )
                return result
            
            logger.info(f"특정 디자인 조회 시작 - 파일: {file_key}, 노드: {node_id}")
            
            # 2. 파일 기본 정보 조회
            file_info = self.get_file_info(file_key, depth=1, record_audit=False)
            if file_info:
                result["file_info"] = {
                    "name": file_info.get("name", ""),
                    "lastModified": file_info.get("lastModified", ""),
                    "version": file_info.get("version", "")
                }
            
            # 3. 특정 노드 정보 조회
            node_data = self.get_file_nodes(file_key, [node_id], record_audit=False)
            if node_data and "nodes" in node_data:
                node_info = node_data["nodes"].get(node_id)
                if node_info:
                    result["node_info"] = {
                        "id": node_id,
                        "name": node_info.get("document", {}).get("name", ""),
                        "type": node_info.get("document", {}).get("type", ""),
                        "visible": node_info.get("document", {}).get("visible", True),
                        "absoluteBoundingBox": node_info.get("document", {}).get("absoluteBoundingBox"),
                        "fills": node_info.get("document", {}).get("fills", []),
                        "strokes": node_info.get("document", {}).get("strokes", []),
                        "effects": node_info.get("document", {}).get("effects", [])
                    }
                    
                    # 4. 디자인 분석
                    result["design_analysis"] = self._analyze_node_design(node_info.get("document", {}))
            
            logger.info(f"특정 디자인 조회 완료: {node_id}")
            _record_figma_access(
                "get_design_from_url",
                file_key,
                extra_args={"node_id": node_id, "figma_url": figma_url},
                status="success" if not result.get("error") else "error",
                error_message=result.get("error"),
            )
            return result
            
        except Exception as e:
            logger.error(f"특정 디자인 조회 실패: {e}")
            result["error"] = str(e)
            resource = figma_url
            try:
                resource = self.extract_file_key_from_url(figma_url) or figma_url
            except Exception:
                pass
            _record_figma_access(
                "get_design_from_url",
                resource,
                extra_args={"figma_url": figma_url},
                status="error",
                error_message=str(e),
            )
            return result

    def _analyze_node_design(self, node_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        노드 데이터에서 디자인 요소 분석
        
        Args:
            node_data: 노드 데이터
            
        Returns:
            디자인 분석 결과
        """
        analysis = {
            "colors": [],
            "typography": {},
            "dimensions": {},
            "effects": [],
            "component_type": "unknown"
        }
        
        try:
            # 색상 분석
            fills = node_data.get("fills", [])
            for fill in fills:
                if fill.get("type") == "SOLID":
                    color = fill.get("color", {})
                    if color:
                        analysis["colors"].append({
                            "r": color.get("r", 0),
                            "g": color.get("g", 0), 
                            "b": color.get("b", 0),
                            "a": color.get("a", 1)
                        })
            
            # 크기 분석
            bbox = node_data.get("absoluteBoundingBox")
            if bbox:
                analysis["dimensions"] = {
                    "width": bbox.get("width", 0),
                    "height": bbox.get("height", 0),
                    "x": bbox.get("x", 0),
                    "y": bbox.get("y", 0)
                }
            
            # 컴포넌트 타입 추정
            node_type = node_data.get("type", "")
            if node_type == "TEXT":
                analysis["component_type"] = "text"
            elif node_type == "RECTANGLE":
                analysis["component_type"] = "container"
            elif node_type == "FRAME":
                analysis["component_type"] = "frame"
            else:
                analysis["component_type"] = node_type.lower()
            
            # 효과 분석
            effects = node_data.get("effects", [])
            for effect in effects:
                analysis["effects"].append({
                    "type": effect.get("type", ""),
                    "visible": effect.get("visible", True)
                })
            
            return analysis
            
        except Exception as e:
            logger.error(f"디자인 분석 실패: {e}")
            return analysis
    
    def download_image_from_url(self, image_url: str, save_path: str, 
                               filename: Optional[str] = None) -> Optional[str]:
        """
        피그마 이미지 URL에서 이미지 파일 다운로드
        
        Args:
            image_url: 피그마에서 받은 이미지 URL
            save_path: 저장할 디렉토리 경로
            filename: 저장할 파일명 (없으면 자동 생성)
            
        Returns:
            저장된 파일 경로 또는 None
        """
        try:
            import os
            from urllib.parse import urlparse
            
            # 디렉토리 생성
            os.makedirs(save_path, exist_ok=True)
            
            # 파일명 생성
            if not filename:
                parsed_url = urlparse(image_url)
                filename = os.path.basename(parsed_url.path)
                if not filename or '.' not in filename:
                    filename = f"figma_image_{hash(image_url) % 10000}.png"
            
            # 파일 경로 생성
            file_path = os.path.join(save_path, filename)
            
            # 이미지 다운로드
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            # 파일 저장
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"이미지 다운로드 완료: {file_path}")
            return file_path
            
        except requests.exceptions.RequestException as e:
            logger.error(f"이미지 다운로드 실패: {e}")
            return None
        except Exception as e:
            logger.error(f"이미지 저장 실패: {e}")
            return None
    
    def download_figma_images(self, file_key: str, node_ids: List[str], 
                             save_directory: str, image_format: str = "png", 
                             scale: float = 1.0) -> Dict[str, Any]:
        """
        피그마 노드들의 이미지를 다운로드하여 작업공간에 저장
        
        Args:
            file_key: 피그마 파일 키
            node_ids: 이미지로 내보낼 노드 ID 리스트
            save_directory: 저장할 디렉토리 경로
            image_format: 이미지 포맷 (png, jpg, svg, pdf)
            scale: 이미지 스케일 (0.01 ~ 4.0)
            
        Returns:
            다운로드 결과 딕셔너리
        """
        result = {
            "success": [],
            "failed": [],
            "total_count": len(node_ids),
            "save_directory": save_directory
        }
        
        try:
            # 1. 이미지 URL 조회
            images_data = self.get_file_images(file_key, node_ids, image_format, scale)
            if not images_data or "images" not in images_data:
                result["error"] = "이미지 URL 조회 실패"
                return result
            
            # 2. 각 이미지 다운로드
            for node_id in node_ids:
                image_url = images_data["images"].get(node_id)
                if not image_url:
                    result["failed"].append({
                        "node_id": node_id,
                        "error": "이미지 URL 없음"
                    })
                    continue
                
                # 파일명 생성 (노드 ID 기반)
                filename = f"figma_node_{node_id.replace(':', '_')}.{image_format}"
                
                # 이미지 다운로드
                saved_path = self.download_image_from_url(image_url, save_directory, filename)
                
                if saved_path:
                    result["success"].append({
                        "node_id": node_id,
                        "image_url": image_url,
                        "saved_path": saved_path,
                        "filename": filename
                    })
                else:
                    result["failed"].append({
                        "node_id": node_id,
                        "error": "다운로드 실패"
                    })
            
            logger.info(f"피그마 이미지 다운로드 완료: {len(result['success'])}개 성공, {len(result['failed'])}개 실패")
            return result
            
        except Exception as e:
            logger.error(f"피그마 이미지 다운로드 실패: {e}")
            result["error"] = str(e)
            return result

    def test_connection(self) -> bool:
        """
        Figma API 연결 테스트
        
        Returns:
            연결 성공 여부
        """
        if not self.api_token:
            logger.error("API 토큰이 설정되지 않았습니다.")
            return False
        
        try:
            url = f"{self.base_url}/me"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            user_info = response.json()
            logger.info(f"Figma API 연결 성공: {user_info.get('email', 'Unknown')}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma API 연결 실패: {e}")
            return False


# 전역 Figma 클라이언트 인스턴스
figma_client = FigmaClient()

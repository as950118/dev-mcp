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
    
    def get_file_info(self, file_key: str) -> Optional[Dict[str, Any]]:
        """
        Figma 파일 정보 조회
        
        Args:
            file_key: Figma 파일 키 (URL에서 추출)
            
        Returns:
            파일 정보 딕셔너리 또는 None
        """
        if not self.api_token:
            return None
            
        try:
            url = f"{self.base_url}/files/{file_key}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            file_data = response.json()
            logger.info(f"Figma 파일 정보 조회 성공: {file_key}")
            return file_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma 파일 정보 조회 실패: {e}")
            return None
    
    def get_file_nodes(self, file_key: str, node_ids: List[str]) -> Optional[Dict[str, Any]]:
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
            return nodes_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Figma 노드 정보 조회 실패: {e}")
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
                                    node_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        종합적인 디자인 정보 조회
        
        Args:
            file_key: Figma 파일 키
            node_ids: 특정 노드들 (없으면 전체 파일 분석)
            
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
            # 1. 파일 기본 정보 조회
            file_info = self.get_file_info(file_key)
            if not file_info:
                result["error"] = "파일 정보를 가져올 수 없습니다."
                return result
            
            result["file_info"] = {
                "name": file_info.get("name", ""),
                "lastModified": file_info.get("lastModified", ""),
                "version": file_info.get("version", ""),
                "role": file_info.get("role", "")
            }
            
            # 2. 디자인 토큰 추출
            result["design_tokens"] = self.extract_design_tokens(file_info)
            
            # 3. 페이지 정보 추출
            if "document" in file_info and "children" in file_info["document"]:
                for page in file_info["document"]["children"]:
                    result["pages"].append({
                        "id": page.get("id", ""),
                        "name": page.get("name", ""),
                        "type": page.get("type", "")
                    })
            
            # 4. 특정 노드가 지정된 경우 이미지 URL 생성
            if node_ids:
                images = self.get_file_images(file_key, node_ids)
                result["images"] = images
            
            logger.info(f"종합 디자인 정보 조회 완료: {file_key}")
            return result
            
        except Exception as e:
            logger.error(f"종합 디자인 정보 조회 실패: {e}")
            result["error"] = str(e)
            return result
    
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
            if "/design/" in figma_url:
                parts = figma_url.split("/design/")[1].split("/")
                return parts[0]
            return None
            
        except Exception as e:
            logger.error(f"URL에서 파일 키 추출 실패: {e}")
            return None
    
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

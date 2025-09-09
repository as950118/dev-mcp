"""
Bitbucket API 클라이언트
PR 생성, 브랜치 관리 등의 기능 제공
"""

import json
import logging
import requests
import base64
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger("BitbucketClient")


class BitbucketClient:
    """Bitbucket API 클라이언트 클래스"""

    def __init__(self, username: str, app_password: str, workspace: str):
        """
        Bitbucket 클라이언트 초기화
        
        Args:
            username: Bitbucket 사용자명
            app_password: Bitbucket App Password
            workspace: Bitbucket 워크스페이스명
        """
        self.username = username
        self.app_password = app_password
        self.workspace = workspace
        self.base_url = "https://api.bitbucket.org/2.0"

        # Basic Authentication 헤더 설정
        auth_string = f"{username}:{app_password}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        self.headers = {
            "Authorization": f"Basic {encoded_auth}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def test_connection(self) -> bool:
        """
        Bitbucket API 연결 테스트
        
        Returns:
            bool: 연결 성공 여부
        """
        try:
            response = requests.get(
                f"{self.base_url}/user",
                headers=self.headers,
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Bitbucket 연결 테스트 실패: {e}")
            return False

    def get_repository_info(self, repo_name: str) -> Optional[Dict[str, Any]]:
        """
        Repository 정보 조회
        
        Args:
            repo_name: Repository 이름
            
        Returns:
            Repository 정보 딕셔너리 또는 None
        """
        try:
            response = requests.get(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}",
                headers=self.headers,
                timeout=10
            )

            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Repository 정보 조회 실패: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"Repository 정보 조회 중 오류: {e}")
            return None

    def get_branches(self, repo_name: str) -> List[Dict[str, Any]]:
        """
        Repository의 브랜치 목록 조회
        
        Args:
            repo_name: Repository 이름
            
        Returns:
            브랜치 정보 리스트
        """
        try:
            response = requests.get(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}/refs/branches",
                headers=self.headers,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                return data.get("values", [])
            else:
                logger.error(f"브랜치 목록 조회 실패: {response.status_code} - {response.text}")
                return []

        except Exception as e:
            logger.error(f"브랜치 목록 조회 중 오류: {e}")
            return []

    def create_branch(self, repo_name: str, branch_name: str, source_branch: str = "dev") -> bool:
        """
        새 브랜치 생성
        
        Args:
            repo_name: Repository 이름
            branch_name: 생성할 브랜치 이름
            source_branch: 소스 브랜치 이름 (기본값: dev)
            
        Returns:
            bool: 브랜치 생성 성공 여부
        """
        try:
            # 소스 브랜치 정보 조회
            source_response = requests.get(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}/refs/branches/{source_branch}",
                headers=self.headers,
                timeout=10
            )

            if source_response.status_code != 200:
                logger.error(f"소스 브랜치 '{source_branch}' 조회 실패")
                return False

            source_data = source_response.json()
            target_hash = source_data["target"]["hash"]

            # 새 브랜치 생성
            branch_data = {
                "name": branch_name,
                "target": {
                    "hash": target_hash
                }
            }

            response = requests.post(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}/refs/branches",
                headers=self.headers,
                data=json.dumps(branch_data),
                timeout=10
            )

            if response.status_code == 201:
                logger.info(f"브랜치 '{branch_name}' 생성 성공")
                return True
            else:
                logger.error(f"브랜치 생성 실패: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"브랜치 생성 중 오류: {e}")
            return False

    def create_pull_request(
            self,
            repo_name: str,
            title: str,
            description: str,
            source_branch: str,
            target_branch: str = "dev",
            reviewers: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Pull Request 생성
        
        Args:
            repo_name: Repository 이름
            title: PR 제목
            description: PR 설명
            source_branch: 소스 브랜치
            target_branch: 타겟 브랜치 (기본값: dev)
            reviewers: 리뷰어 목록 (선택사항)
            
        Returns:
            생성된 PR 정보 딕셔너리 또는 None
        """
        try:
            pr_data = {
                "title": title,
                "description": description,
                "source": {
                    "branch": {
                        "name": source_branch
                    }
                },
                "destination": {
                    "branch": {
                        "name": target_branch
                    }
                },
                "close_source_branch": True  # PR 머지 후 소스 브랜치 삭제
            }

            # 리뷰어 추가
            if reviewers:
                pr_data["reviewers"] = [{"uuid": reviewer} for reviewer in reviewers]

            response = requests.post(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}/pullrequests",
                headers=self.headers,
                data=json.dumps(pr_data),
                timeout=10
            )

            if response.status_code == 201:
                pr_info = response.json()
                logger.info(f"PR 생성 성공: {pr_info.get('links', {}).get('html', {}).get('href', 'N/A')}")
                return pr_info
            else:
                logger.error(f"PR 생성 실패: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"PR 생성 중 오류: {e}")
            return None

    def get_pull_requests(self, repo_name: str, state: str = "OPEN") -> List[Dict[str, Any]]:
        """
        Repository의 Pull Request 목록 조회
        
        Args:
            repo_name: Repository 이름
            state: PR 상태 (OPEN, MERGED, DECLINED, SUPERSEDED)
            
        Returns:
            PR 정보 리스트
        """
        try:
            response = requests.get(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}/pullrequests",
                headers=self.headers,
                params={"state": state},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                return data.get("values", [])
            else:
                logger.error(f"PR 목록 조회 실패: {response.status_code} - {response.text}")
                return []

        except Exception as e:
            logger.error(f"PR 목록 조회 중 오류: {e}")
            return []

    def commit_changes(
            self,
            repo_name: str,
            branch_name: str,
            commit_message: str,
            files_to_commit: Optional[List[str]] = None,
            working_directory: Optional[str] = None
    ) -> bool:
        """
        Git 커밋 실행 (로컬에서 git 명령어 사용)
        
        Args:
            repo_name: Repository 이름
            branch_name: 브랜치 이름
            commit_message: 커밋 메시지
            files_to_commit: 커밋할 파일 목록 (None이면 모든 변경사항)
            working_directory: 작업 디렉토리 경로 (None이면 현재 디렉토리)
            
        Returns:
            bool: 커밋 성공 여부
        """
        try:
            import subprocess
            import os
            
            # 작업 디렉토리 설정
            work_dir = working_directory if working_directory else os.getcwd()
            logger.info(f"작업 디렉토리: {work_dir}")
            
            # 작업 디렉토리가 존재하는지 확인
            if not os.path.exists(work_dir):
                logger.error(f"작업 디렉토리가 존재하지 않습니다: {work_dir}")
                return False
            
            # 작업 디렉토리가 git repository인지 확인
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            if result.returncode != 0:
                logger.error(f"디렉토리 '{work_dir}'가 Git repository가 아닙니다")
                logger.info("테스트용 파일을 생성하여 커밋합니다")
                
                # 테스트용 파일 생성
                test_file_path = os.path.join(work_dir, "test_commit.txt")
                with open(test_file_path, "w", encoding="utf-8") as f:
                    f.write(f"Test commit for PR creation - {branch_name}\n")
                    f.write(f"Created at: {datetime.now().isoformat()}\n")
                
                logger.info(f"테스트 파일 생성됨: {test_file_path}")
                
                # Git 초기화
                init_result = subprocess.run(
                    ["git", "init"],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if init_result.returncode != 0:
                    logger.error(f"Git 초기화 실패: {init_result.stderr}")
                    return False
            
            # 변경사항이 있는지 다시 확인
            status_check = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            if not status_check.stdout.strip():
                logger.info("커밋할 변경사항이 없습니다. 테스트용 파일을 생성합니다")
                
                # 테스트용 파일 생성
                test_file_path = os.path.join(work_dir, f"auto_generated_{branch_name}.txt")
                with open(test_file_path, "w", encoding="utf-8") as f:
                    f.write(f"Auto-generated file for branch: {branch_name}\n")
                    f.write(f"Created at: {datetime.now().isoformat()}\n")
                    f.write(f"Repository: {repo_name}\n")
                
                logger.info(f"테스트 파일 생성됨: {test_file_path}")
            
            # 브랜치 체크아웃 (없으면 생성)
            checkout_result = subprocess.run(
                ["git", "checkout", "-B", branch_name],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            if checkout_result.returncode != 0:
                logger.error(f"브랜치 체크아웃 실패: {checkout_result.stderr}")
                return False
            
            # 파일 추가
            if files_to_commit:
                for file_path in files_to_commit:
                    add_result = subprocess.run(
                        ["git", "add", file_path],
                        capture_output=True,
                        text=True,
                        cwd=work_dir
                    )
                    if add_result.returncode != 0:
                        logger.error(f"파일 추가 실패 ({file_path}): {add_result.stderr}")
                        return False
            else:
                # 모든 변경사항 추가
                add_result = subprocess.run(
                    ["git", "add", "."],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                if add_result.returncode != 0:
                    logger.error(f"파일 추가 실패: {add_result.stderr}")
                    return False
            
            # 커밋
            commit_result = subprocess.run(
                ["git", "commit", "-m", commit_message],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            if commit_result.returncode != 0:
                logger.error(f"커밋 실패: {commit_result.stderr}")
                return False
            
            # 푸시 전 현재 상태 확인
            status_result = subprocess.run(
                ["git", "status", "--porcelain", "-b"],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            logger.info(f"푸시 전 Git 상태: {status_result.stdout}")
            
            # 원격 저장소 URL 확인
            remote_result = subprocess.run(
                ["git", "remote", "-v"],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            logger.info(f"원격 저장소 설정: {remote_result.stdout}")
            
            # Bitbucket 인증을 위한 원격 URL 설정
            auth_url = f"https://{self.username}:{self.app_password}@bitbucket.org/{self.workspace}/{repo_name}.git"
            
            # 원격 저장소가 설정되어 있지 않으면 추가
            if not remote_result.stdout.strip():
                add_remote_result = subprocess.run(
                    ["git", "remote", "add", "origin", auth_url],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if add_remote_result.returncode != 0:
                    logger.error(f"원격 저장소 추가 실패: {add_remote_result.stderr}")
                    return False
                    
                logger.info("원격 저장소 추가됨")
            else:
                # 임시로 원격 저장소 URL을 인증 정보 포함 URL로 설정
                set_url_result = subprocess.run(
                    ["git", "remote", "set-url", "origin", auth_url],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if set_url_result.returncode != 0:
                    logger.warning(f"원격 URL 설정 실패: {set_url_result.stderr}")
                else:
                    logger.info("원격 URL 임시 설정됨")
            
            # 푸시 (-u 옵션으로 upstream 설정)
            push_result = subprocess.run(
                ["git", "push", "-u", "origin", branch_name],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            logger.info(f"푸시 명령 실행 결과 - 반환코드: {push_result.returncode}")
            logger.info(f"푸시 stdout: {push_result.stdout}")
            
            # 보안을 위해 원격 URL을 원래대로 복원 (기존 원격이 있었던 경우만)
            if remote_result.stdout.strip():
                original_url = f"https://bitbucket.org/{self.workspace}/{repo_name}.git"
                restore_url_result = subprocess.run(
                    ["git", "remote", "set-url", "origin", original_url],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if restore_url_result.returncode != 0:
                    logger.warning(f"원격 URL 복원 실패: {restore_url_result.stderr}")
            
            if push_result.returncode != 0:
                logger.error(f"푸시 실패 - stderr: {push_result.stderr}")
                logger.error(f"푸시 실패 - stdout: {push_result.stdout}")
                return False
            
            # 푸시 후 원격 브랜치 확인 (인증 정보 포함 URL 사용)
            remote_branch_result = subprocess.run(
                ["git", "ls-remote", "--heads", auth_url, branch_name],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            if remote_branch_result.returncode == 0 and remote_branch_result.stdout.strip():
                logger.info(f"원격 브랜치 생성 확인됨: {branch_name}")
                logger.info(f"커밋 및 푸시 성공: {branch_name}")
                return True
            else:
                logger.error(f"원격 브랜치 생성 확인 실패: {branch_name}")
                logger.error(f"ls-remote 결과: {remote_branch_result.stdout}")
                return False
            
        except Exception as e:
            logger.error(f"커밋 과정 중 오류: {e}")
            return False

    def create_automated_pr(
            self,
            repo_name: str,
            pr_template: str,
            development_summary: str,
            test_results: str,
            source_branch: Optional[str] = None,
            target_branch: str = "dev",
            files_to_commit: Optional[List[str]] = None,
            working_directory: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        자동화된 PR 생성 (커밋 + 브랜치 생성 + PR 생성)
        
        Args:
            repo_name: Repository 이름
            pr_template: PR 템플릿 내용
            development_summary: 개발 내용 요약
            test_results: 테스트 결과
            source_branch: 소스 브랜치 이름 (None이면 자동 생성)
            target_branch: 타겟 브랜치 이름
            files_to_commit: 커밋할 파일 목록 (None이면 모든 변경사항)
            working_directory: 작업 디렉토리 경로 (None이면 현재 디렉토리)
            
        Returns:
            생성된 PR 정보 딕셔너리 또는 None
        """
        try:
            # 소스 브랜치 이름 자동 생성
            if not source_branch:
                timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
                source_branch = f"feature/auto-generated-{timestamp}"

            # 커밋 메시지 생성
            commit_message = f"feat: {development_summary}\n\n{test_results if test_results else ''}"

            # 1단계: 로컬에서 커밋 및 푸시
            logger.info(f"변경사항 커밋 시작: {source_branch}")
            if not self.commit_changes(repo_name, source_branch, commit_message, files_to_commit, working_directory):
                logger.error("커밋 과정 실패")
                return None

            # 2단계: PR 제목과 설명 생성
            pr_title = f"🔧 Auto-generated PR: {development_summary[:60]}{'...' if len(development_summary) > 60 else ''}"
            pr_description = pr_template

            # 3단계: PR 생성
            logger.info(f"PR 생성 시작: {source_branch} -> {target_branch}")
            pr_result = self.create_pull_request(
                repo_name=repo_name,
                title=pr_title,
                description=pr_description,
                source_branch=source_branch,
                target_branch=target_branch
            )

            if pr_result:
                return {
                    "pr_info": pr_result,
                    "source_branch": source_branch,
                    "target_branch": target_branch,
                    "repository": repo_name,
                    "pr_url": pr_result.get("links", {}).get("html", {}).get("href"),
                    "pr_id": pr_result.get("id"),
                    "commit_message": commit_message
                }

            return None

        except Exception as e:
            logger.error(f"자동화된 PR 생성 중 오류: {e}")
            return None


# Bitbucket 클라이언트 인스턴스 생성 함수
def create_bitbucket_client(username: str, app_password: str, workspace: str) -> Optional[BitbucketClient]:
    """
    Bitbucket 클라이언트 인스턴스 생성
    
    Args:
        username: Bitbucket 사용자명
        app_password: Bitbucket App Password
        workspace: Bitbucket 워크스페이스명
        
    Returns:
        BitbucketClient 인스턴스 또는 None
    """
    try:
        if not all([username, app_password, workspace]):
            logger.error("Bitbucket 설정이 완전하지 않습니다")
            return None

        client = BitbucketClient(username, app_password, workspace)

        if not client.test_connection():
            logger.error("Bitbucket 연결 테스트 실패")
            return None

        return client

    except Exception as e:
        logger.error(f"Bitbucket 클라이언트 생성 중 오류: {e}")
        return None

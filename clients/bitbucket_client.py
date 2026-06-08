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


def _record_bitbucket_access(
    operation: str,
    repository: str,
    *,
    extra_args: Optional[Dict[str, Any]] = None,
    status: str = "success",
    error_message: Optional[str] = None,
) -> None:
    try:
        from clients.api_audit import record_bitbucket_api_access

        record_bitbucket_api_access(
            operation=operation,
            repository=repository,
            extra_args=extra_args,
            status=status,
            error_message=error_message,
        )
    except Exception as e:
        logger.debug(f"Bitbucket API audit log skip/fail: {e}")


class BitbucketClient:
    """Bitbucket API 클라이언트 클래스"""

    def __init__(self, username: str = "", app_password: str = "", workspace: str = "", api_token: str = ""):
        """
        Bitbucket 클라이언트 초기화
        
        Args:
            username: Bitbucket 사용자명
            app_password: Bitbucket App Password
            workspace: Bitbucket 워크스페이스명
            api_token: Bitbucket API Token
        """
        self.workspace = workspace
        self.username = username
        self.app_password = app_password
        self.api_token = api_token
        self.base_url = "https://api.bitbucket.org/2.0"

        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        if api_token and username:
            # Bitbucket user API token: Atlassian account email + token (Basic)
            auth_string = f"{username}:{api_token}"
            encoded_auth = base64.b64encode(auth_string.encode()).decode()
            self.headers["Authorization"] = f"Basic {encoded_auth}"
        elif api_token:
            # Repository/workspace access token
            self.headers["Authorization"] = f"Bearer {api_token}"
        elif username and app_password:
            auth_string = f"{username}:{app_password}"
            encoded_auth = base64.b64encode(auth_string.encode()).decode()
            self.headers["Authorization"] = f"Basic {encoded_auth}"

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

    def get_branches(self, repo_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Repository의 브랜치 목록 조회 (페이지네이션 포함)
        
        Args:
            repo_name: Repository 이름
            limit: 한 번에 가져올 브랜치 수 (기본값: 100)
            
        Returns:
            브랜치 정보 리스트
        """
        try:
            all_branches = []
            page = 1
            
            while True:
                params = {
                    "pagelen": limit,
                    "page": page
                }
                
                response = requests.get(
                    f"{self.base_url}/repositories/{self.workspace}/{repo_name}/refs/branches",
                    headers=self.headers,
                    params=params,
                    timeout=10
                )

                if response.status_code == 200:
                    data = response.json()
                    branches = data.get("values", [])
                    all_branches.extend(branches)
                    
                    # 다음 페이지가 없으면 종료
                    if not data.get("next"):
                        break
                        
                    page += 1
                    logger.debug(f"페이지 {page} 브랜치 조회 중...")
                    
                    # 너무 많은 페이지를 조회하지 않도록 제한
                    if page > 10:
                        logger.warning("브랜치 페이지가 너무 많습니다. 조회를 중단합니다.")
                        break
                else:
                    logger.error(f"브랜치 목록 조회 실패: {response.status_code} - {response.text}")
                    break

            logger.info(f"총 {len(all_branches)}개 브랜치 조회됨")
            return all_branches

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
            # PR 생성 전 브랜치 존재 여부 확인
            logger.info(f"PR 생성 시작: {source_branch} -> {target_branch}")
            
            # 소스 브랜치 존재 확인
            branches = self.get_branches(repo_name)
            source_exists = any(b['name'] == source_branch for b in branches)
            target_exists = any(b['name'] == target_branch for b in branches)
            
            logger.info(f"브랜치 존재 확인 - 소스({source_branch}): {source_exists}, 타겟({target_branch}): {target_exists}")
            
            if not source_exists:
                logger.error(f"소스 브랜치 '{source_branch}'가 원격 저장소에 존재하지 않습니다")
                branch_list = [b['name'] for b in branches[:10]]
                logger.error(f"현재 브랜치 목록 (최근 10개): {branch_list}")
                return None
                
            if not target_exists:
                logger.error(f"타겟 브랜치 '{target_branch}'가 원격 저장소에 존재하지 않습니다")
                return None
            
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
                
                # 400 에러인 경우 상세 에러 메시지 파싱
                if response.status_code == 400:
                    try:
                        error_data = response.json()
                        error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                        logger.error(f"Bitbucket API 오류: {error_msg}")
                        
                        # 브랜치 관련 오류인지 확인
                        if 'branch not found' in error_msg.lower():
                            logger.error("브랜치를 찾을 수 없는 오류입니다. 브랜치가 제대로 푸시되었는지 확인하세요.")
                    except:
                        pass
                        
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

    @staticmethod
    def _pull_request_brief(pr: Dict[str, Any], repo_name: str) -> Dict[str, Any]:
        author = pr.get("author") or {}
        source = (pr.get("source") or {}).get("branch") or {}
        destination = (pr.get("destination") or {}).get("branch") or {}
        summary = pr.get("summary") or {}

        return {
            "id": pr.get("id"),
            "title": pr.get("title"),
            "state": pr.get("state"),
            "repository": repo_name,
            "workspace": pr.get("destination", {}).get("repository", {}).get("full_name", "").split("/")[0],
            "author": author.get("display_name") or author.get("nickname"),
            "source_branch": source.get("name"),
            "destination_branch": destination.get("name"),
            "created_on": pr.get("created_on"),
            "updated_on": pr.get("updated_on"),
            "comment_count": pr.get("comment_count"),
            "task_count": pr.get("task_count"),
            "summary": summary.get("raw") or summary.get("markup") or "",
            "description": pr.get("description") or "",
            "web_url": (pr.get("links") or {}).get("html", {}).get("href"),
            "merge_commit": (pr.get("merge_commit") or {}).get("hash"),
            "reviewers": [
                (reviewer.get("display_name") or reviewer.get("nickname"))
                for reviewer in (pr.get("reviewers") or [])
            ],
        }

    def get_pull_request(self, repo_name: str, pr_id: int) -> Dict[str, Any]:
        """
        Pull Request 단건 조회

        Args:
            repo_name: Repository 이름
            pr_id: PR ID (저장소 내 번호)

        Returns:
            PR 요약 정보 또는 error 키를 포함한 딕셔너리
        """
        try:
            response = requests.get(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}/pullrequests/{pr_id}",
                headers=self.headers,
                timeout=15,
            )

            if response.status_code == 200:
                result = self._pull_request_brief(response.json(), repo_name)
                _record_bitbucket_access(
                    "get_pull_request",
                    repo_name,
                    extra_args={"pr_id": pr_id},
                )
                return result

            if response.status_code == 404:
                _record_bitbucket_access(
                    "get_pull_request",
                    repo_name,
                    extra_args={"pr_id": pr_id},
                    status="error",
                    error_message=f"PR #{pr_id} not found",
                )
                return {"error": f"PR #{pr_id} not found in {repo_name}"}

            logger.error(f"PR 조회 실패: {response.status_code} - {response.text}")
            _record_bitbucket_access(
                "get_pull_request",
                repo_name,
                extra_args={"pr_id": pr_id},
                status="error",
                error_message=f"HTTP {response.status_code}",
            )
            return {"error": f"HTTP {response.status_code}: {response.text[:200]}"}

        except Exception as e:
            logger.error(f"PR 조회 중 오류: {e}")
            _record_bitbucket_access(
                "get_pull_request",
                repo_name,
                extra_args={"pr_id": pr_id},
                status="error",
                error_message=str(e),
            )
            return {"error": str(e)}

    def find_pull_request(
        self,
        pr_id: int,
        repo_names: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        여러 Repository에서 PR ID로 검색

        Args:
            pr_id: PR ID
            repo_names: 검색할 Repository 이름 목록

        Returns:
            matches 목록 또는 단일 결과
        """
        repos = repo_names or []
        matches = []

        for repo_name in repos:
            result = self.get_pull_request(repo_name, pr_id)
            if result.get("error"):
                continue
            matches.append(result)

        if not matches:
            return {
                "error": f"PR #{pr_id} not found in searched repositories",
                "searched_repositories": repos,
            }

        return {
            "matches": matches,
            "count": len(matches),
        }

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
            logger.info(f"대상 Repository: {repo_name}")
            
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
                logger.info("기존 repository를 clone하여 올바른 히스토리를 가진 브랜치를 생성합니다")
                
                # 기존 repository를 clone
                clone_url = f"https://{self.username}:{self.app_password}@bitbucket.org/{self.workspace}/{repo_name}.git"
                clone_result = subprocess.run(
                    ["git", "clone", "--depth", "1", clone_url, "."],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if clone_result.returncode != 0:
                    logger.error(f"Repository clone 실패: {clone_result.stderr}")
                    logger.info("대신 새 repository를 초기화합니다")
                    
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
                else:
                    logger.info("Repository clone 성공")
            
            # 변경사항이 있는지 다시 확인
            status_check = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            if not status_check.stdout.strip():
                logger.info("커밋할 변경사항이 없습니다. 테스트용 파일을 생성합니다")
                
                # 테스트용 파일 생성 (안전한 파일명 사용)
                safe_branch_name = branch_name.replace("/", "_").replace(" ", "_")
                test_file_path = os.path.join(work_dir, f"auto_generated_{safe_branch_name}.txt")
                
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
            
            # 커밋 (올바른 Node.js 버전 사용을 위한 환경변수 설정)
            env = os.environ.copy()
            env["PATH"] = f"/Users/jogihyeon1/.nvm/versions/node/v20.19.0/bin:{env.get('PATH', '')}"
            
            commit_result = subprocess.run(
                ["git", "commit", "-m", commit_message],
                capture_output=True,
                text=True,
                cwd=work_dir,
                env=env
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
            
            # Bitbucket 인증을 위한 원격 URL 설정 (항상 올바른 repository로)
            auth_url = f"https://{self.username}:{self.app_password}@bitbucket.org/{self.workspace}/{repo_name}.git"
            logger.info(f"대상 원격 URL: {auth_url}")
            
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
                    
                logger.info(f"원격 저장소 추가됨: {repo_name}")
            else:
                # 기존 원격 저장소 URL 확인
                current_remote = remote_result.stdout.strip()
                logger.info(f"기존 원격 저장소: {current_remote}")
                
                # 올바른 repository로 원격 URL을 강제 설정
                set_url_result = subprocess.run(
                    ["git", "remote", "set-url", "origin", auth_url],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if set_url_result.returncode != 0:
                    logger.error(f"원격 URL 설정 실패: {set_url_result.stderr}")
                    return False
                else:
                    logger.info(f"원격 URL 변경됨: {repo_name} repository로")
            
            # 푸시 (-u 옵션으로 upstream 설정, 올바른 Node.js 버전 사용을 위한 환경변수 설정)
            env = os.environ.copy()
            env["PATH"] = f"/Users/jogihyeon1/.nvm/versions/node/v20.19.0/bin:{env.get('PATH', '')}"
            
            push_result = subprocess.run(
                ["git", "push", "-u", "origin", branch_name],
                capture_output=True,
                text=True,
                cwd=work_dir,
                env=env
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
            
            logger.info(f"ls-remote 검증 - 반환코드: {remote_branch_result.returncode}")
            logger.info(f"ls-remote stdout: {remote_branch_result.stdout}")
            logger.info(f"ls-remote stderr: {remote_branch_result.stderr}")
            
            if remote_branch_result.returncode == 0 and remote_branch_result.stdout.strip():
                logger.info(f"원격 브랜치 생성 확인됨: {branch_name}")
                logger.info(f"커밋 및 푸시 성공: {branch_name}")
                return True
            else:
                logger.error(f"원격 브랜치 생성 확인 실패: {branch_name}")
                logger.error(f"ls-remote 반환코드: {remote_branch_result.returncode}")
                logger.error(f"ls-remote stdout: {remote_branch_result.stdout}")
                logger.error(f"ls-remote stderr: {remote_branch_result.stderr}")
                
                # 푸시는 성공했지만 ls-remote 검증이 실패한 경우 경고로 처리
                if push_result.returncode == 0:
                    logger.warning(f"푸시는 성공했으나 원격 브랜치 검증 실패. 계속 진행합니다.")
                    logger.warning("이는 네트워크 지연이나 일시적 인증 문제일 수 있습니다.")
                    return True
                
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
def create_bitbucket_client(username: str = "", app_password: str = "", workspace: str = "", api_token: str = "") -> Optional[BitbucketClient]:
    """
    Bitbucket 클라이언트 인스턴스 생성
    
    Args:
        username: Bitbucket 사용자명
        app_password: Bitbucket App Password
        workspace: Bitbucket 워크스페이스명
        api_token: Bitbucket API Token
        
    Returns:
        BitbucketClient 인스턴스 또는 None
    """
    try:
        if not workspace or (not api_token and not (username and app_password)):
            logger.error("Bitbucket 설정이 완전하지 않습니다")
            return None

        if not username and api_token:
            from config import ATLASSIAN_CONFIG
            username = ATLASSIAN_CONFIG.get("username", "")
            if username:
                logger.info("BITBUCKET_USERNAME 미설정: ATLASSIAN_USERNAME을 API token 인증에 사용합니다")

        if api_token and not username:
            logger.error(
                "BITBUCKET_API_TOKEN 사용 시 Atlassian 계정 이메일이 필요합니다. "
                "BITBUCKET_USERNAME 또는 ATLASSIAN_USERNAME을 설정하세요."
            )
            return None

        client = BitbucketClient(
            username=username, 
            app_password=app_password, 
            workspace=workspace,
            api_token=api_token
        )

        if not client.test_connection():
            logger.error("Bitbucket 연결 테스트 실패")
            return None

        return client

    except Exception as e:
        logger.error(f"Bitbucket 클라이언트 생성 중 오류: {e}")
        return None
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


def _record_bitbucket_access(
    operation: str,
    repository: str,
    *,
    extra_args: Optional[Dict[str, Any]] = None,
    status: str = "success",
    error_message: Optional[str] = None,
) -> None:
    try:
        from clients.api_audit import record_bitbucket_api_access

        record_bitbucket_api_access(
            operation=operation,
            repository=repository,
            extra_args=extra_args,
            status=status,
            error_message=error_message,
        )
    except Exception as e:
        logger.debug(f"Bitbucket API audit log skip/fail: {e}")


class BitbucketClient:
    """Bitbucket API 클라이언트 클래스"""

    def __init__(self, username: str = "", app_password: str = "", workspace: str = "", api_token: str = ""):
        """
        Bitbucket 클라이언트 초기화
        
        Args:
            username: Bitbucket 사용자명
            app_password: Bitbucket App Password
            workspace: Bitbucket 워크스페이스명
            api_token: Bitbucket API Token
        """
        self.workspace = workspace
        self.username = username
        self.app_password = app_password
        self.api_token = api_token
        self.base_url = "https://api.bitbucket.org/2.0"

        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        if api_token and username:
            # Bitbucket user API token: Atlassian account email + token (Basic)
            auth_string = f"{username}:{api_token}"
            encoded_auth = base64.b64encode(auth_string.encode()).decode()
            self.headers["Authorization"] = f"Basic {encoded_auth}"
        elif api_token:
            # Repository/workspace access token
            self.headers["Authorization"] = f"Bearer {api_token}"
        elif username and app_password:
            auth_string = f"{username}:{app_password}"
            encoded_auth = base64.b64encode(auth_string.encode()).decode()
            self.headers["Authorization"] = f"Basic {encoded_auth}"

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

    def get_branches(self, repo_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Repository의 브랜치 목록 조회 (페이지네이션 포함)
        
        Args:
            repo_name: Repository 이름
            limit: 한 번에 가져올 브랜치 수 (기본값: 100)
            
        Returns:
            브랜치 정보 리스트
        """
        try:
            all_branches = []
            page = 1
            
            while True:
                params = {
                    "pagelen": limit,
                    "page": page
                }
                
                response = requests.get(
                    f"{self.base_url}/repositories/{self.workspace}/{repo_name}/refs/branches",
                    headers=self.headers,
                    params=params,
                    timeout=10
                )

                if response.status_code == 200:
                    data = response.json()
                    branches = data.get("values", [])
                    all_branches.extend(branches)
                    
                    # 다음 페이지가 없으면 종료
                    if not data.get("next"):
                        break
                        
                    page += 1
                    logger.debug(f"페이지 {page} 브랜치 조회 중...")
                    
                    # 너무 많은 페이지를 조회하지 않도록 제한
                    if page > 10:
                        logger.warning("브랜치 페이지가 너무 많습니다. 조회를 중단합니다.")
                        break
                else:
                    logger.error(f"브랜치 목록 조회 실패: {response.status_code} - {response.text}")
                    break

            logger.info(f"총 {len(all_branches)}개 브랜치 조회됨")
            return all_branches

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
            # PR 생성 전 브랜치 존재 여부 확인
            logger.info(f"PR 생성 시작: {source_branch} -> {target_branch}")
            
            # 소스 브랜치 존재 확인
            branches = self.get_branches(repo_name)
            source_exists = any(b['name'] == source_branch for b in branches)
            target_exists = any(b['name'] == target_branch for b in branches)
            
            logger.info(f"브랜치 존재 확인 - 소스({source_branch}): {source_exists}, 타겟({target_branch}): {target_exists}")
            
            if not source_exists:
                logger.error(f"소스 브랜치 '{source_branch}'가 원격 저장소에 존재하지 않습니다")
                branch_list = [b['name'] for b in branches[:10]]
                logger.error(f"현재 브랜치 목록 (최근 10개): {branch_list}")
                return None
                
            if not target_exists:
                logger.error(f"타겟 브랜치 '{target_branch}'가 원격 저장소에 존재하지 않습니다")
                return None
            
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
                
                # 400 에러인 경우 상세 에러 메시지 파싱
                if response.status_code == 400:
                    try:
                        error_data = response.json()
                        error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                        logger.error(f"Bitbucket API 오류: {error_msg}")
                        
                        # 브랜치 관련 오류인지 확인
                        if 'branch not found' in error_msg.lower():
                            logger.error("브랜치를 찾을 수 없는 오류입니다. 브랜치가 제대로 푸시되었는지 확인하세요.")
                    except:
                        pass
                        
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

    @staticmethod
    def _pull_request_brief(pr: Dict[str, Any], repo_name: str) -> Dict[str, Any]:
        author = pr.get("author") or {}
        source = (pr.get("source") or {}).get("branch") or {}
        destination = (pr.get("destination") or {}).get("branch") or {}
        summary = pr.get("summary") or {}

        return {
            "id": pr.get("id"),
            "title": pr.get("title"),
            "state": pr.get("state"),
            "repository": repo_name,
            "workspace": pr.get("destination", {}).get("repository", {}).get("full_name", "").split("/")[0],
            "author": author.get("display_name") or author.get("nickname"),
            "source_branch": source.get("name"),
            "destination_branch": destination.get("name"),
            "created_on": pr.get("created_on"),
            "updated_on": pr.get("updated_on"),
            "comment_count": pr.get("comment_count"),
            "task_count": pr.get("task_count"),
            "summary": summary.get("raw") or summary.get("markup") or "",
            "description": pr.get("description") or "",
            "web_url": (pr.get("links") or {}).get("html", {}).get("href"),
            "merge_commit": (pr.get("merge_commit") or {}).get("hash"),
            "reviewers": [
                (reviewer.get("display_name") or reviewer.get("nickname"))
                for reviewer in (pr.get("reviewers") or [])
            ],
        }

    def get_pull_request(self, repo_name: str, pr_id: int) -> Dict[str, Any]:
        """
        Pull Request 단건 조회

        Args:
            repo_name: Repository 이름
            pr_id: PR ID (저장소 내 번호)

        Returns:
            PR 요약 정보 또는 error 키를 포함한 딕셔너리
        """
        try:
            response = requests.get(
                f"{self.base_url}/repositories/{self.workspace}/{repo_name}/pullrequests/{pr_id}",
                headers=self.headers,
                timeout=15,
            )

            if response.status_code == 200:
                result = self._pull_request_brief(response.json(), repo_name)
                _record_bitbucket_access(
                    "get_pull_request",
                    repo_name,
                    extra_args={"pr_id": pr_id},
                )
                return result

            if response.status_code == 404:
                _record_bitbucket_access(
                    "get_pull_request",
                    repo_name,
                    extra_args={"pr_id": pr_id},
                    status="error",
                    error_message=f"PR #{pr_id} not found",
                )
                return {"error": f"PR #{pr_id} not found in {repo_name}"}

            logger.error(f"PR 조회 실패: {response.status_code} - {response.text}")
            _record_bitbucket_access(
                "get_pull_request",
                repo_name,
                extra_args={"pr_id": pr_id},
                status="error",
                error_message=f"HTTP {response.status_code}",
            )
            return {"error": f"HTTP {response.status_code}: {response.text[:200]}"}

        except Exception as e:
            logger.error(f"PR 조회 중 오류: {e}")
            _record_bitbucket_access(
                "get_pull_request",
                repo_name,
                extra_args={"pr_id": pr_id},
                status="error",
                error_message=str(e),
            )
            return {"error": str(e)}

    def find_pull_request(
        self,
        pr_id: int,
        repo_names: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        여러 Repository에서 PR ID로 검색

        Args:
            pr_id: PR ID
            repo_names: 검색할 Repository 이름 목록

        Returns:
            matches 목록 또는 단일 결과
        """
        repos = repo_names or []
        matches = []

        for repo_name in repos:
            result = self.get_pull_request(repo_name, pr_id)
            if result.get("error"):
                continue
            matches.append(result)

        if not matches:
            return {
                "error": f"PR #{pr_id} not found in searched repositories",
                "searched_repositories": repos,
            }

        return {
            "matches": matches,
            "count": len(matches),
        }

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
            logger.info(f"대상 Repository: {repo_name}")
            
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
                logger.info("기존 repository를 clone하여 올바른 히스토리를 가진 브랜치를 생성합니다")
                
                # 기존 repository를 clone
                clone_url = f"https://{self.username}:{self.app_password}@bitbucket.org/{self.workspace}/{repo_name}.git"
                clone_result = subprocess.run(
                    ["git", "clone", "--depth", "1", clone_url, "."],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if clone_result.returncode != 0:
                    logger.error(f"Repository clone 실패: {clone_result.stderr}")
                    logger.info("대신 새 repository를 초기화합니다")
                    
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
                else:
                    logger.info("Repository clone 성공")
            
            # 변경사항이 있는지 다시 확인
            status_check = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True,
                text=True,
                cwd=work_dir
            )
            
            if not status_check.stdout.strip():
                logger.info("커밋할 변경사항이 없습니다. 테스트용 파일을 생성합니다")
                
                # 테스트용 파일 생성 (안전한 파일명 사용)
                safe_branch_name = branch_name.replace("/", "_").replace(" ", "_")
                test_file_path = os.path.join(work_dir, f"auto_generated_{safe_branch_name}.txt")
                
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
            
            # 커밋 (올바른 Node.js 버전 사용을 위한 환경변수 설정)
            env = os.environ.copy()
            env["PATH"] = f"/Users/jogihyeon1/.nvm/versions/node/v20.19.0/bin:{env.get('PATH', '')}"
            
            commit_result = subprocess.run(
                ["git", "commit", "-m", commit_message],
                capture_output=True,
                text=True,
                cwd=work_dir,
                env=env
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
            
            # Bitbucket 인증을 위한 원격 URL 설정 (항상 올바른 repository로)
            auth_url = f"https://{self.username}:{self.app_password}@bitbucket.org/{self.workspace}/{repo_name}.git"
            logger.info(f"대상 원격 URL: {auth_url}")
            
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
                    
                logger.info(f"원격 저장소 추가됨: {repo_name}")
            else:
                # 기존 원격 저장소 URL 확인
                current_remote = remote_result.stdout.strip()
                logger.info(f"기존 원격 저장소: {current_remote}")
                
                # 올바른 repository로 원격 URL을 강제 설정
                set_url_result = subprocess.run(
                    ["git", "remote", "set-url", "origin", auth_url],
                    capture_output=True,
                    text=True,
                    cwd=work_dir
                )
                
                if set_url_result.returncode != 0:
                    logger.error(f"원격 URL 설정 실패: {set_url_result.stderr}")
                    return False
                else:
                    logger.info(f"원격 URL 변경됨: {repo_name} repository로")
            
            # 푸시 (-u 옵션으로 upstream 설정, 올바른 Node.js 버전 사용을 위한 환경변수 설정)
            env = os.environ.copy()
            env["PATH"] = f"/Users/jogihyeon1/.nvm/versions/node/v20.19.0/bin:{env.get('PATH', '')}"
            
            push_result = subprocess.run(
                ["git", "push", "-u", "origin", branch_name],
                capture_output=True,
                text=True,
                cwd=work_dir,
                env=env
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
            
            logger.info(f"ls-remote 검증 - 반환코드: {remote_branch_result.returncode}")
            logger.info(f"ls-remote stdout: {remote_branch_result.stdout}")
            logger.info(f"ls-remote stderr: {remote_branch_result.stderr}")
            
            if remote_branch_result.returncode == 0 and remote_branch_result.stdout.strip():
                logger.info(f"원격 브랜치 생성 확인됨: {branch_name}")
                logger.info(f"커밋 및 푸시 성공: {branch_name}")
                return True
            else:
                logger.error(f"원격 브랜치 생성 확인 실패: {branch_name}")
                logger.error(f"ls-remote 반환코드: {remote_branch_result.returncode}")
                logger.error(f"ls-remote stdout: {remote_branch_result.stdout}")
                logger.error(f"ls-remote stderr: {remote_branch_result.stderr}")
                
                # 푸시는 성공했지만 ls-remote 검증이 실패한 경우 경고로 처리
                if push_result.returncode == 0:
                    logger.warning(f"푸시는 성공했으나 원격 브랜치 검증 실패. 계속 진행합니다.")
                    logger.warning("이는 네트워크 지연이나 일시적 인증 문제일 수 있습니다.")
                    return True
                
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
def create_bitbucket_client(username: str = "", app_password: str = "", workspace: str = "", api_token: str = "") -> Optional[BitbucketClient]:
    """
    Bitbucket 클라이언트 인스턴스 생성
    
    Args:
        username: Bitbucket 사용자명
        app_password: Bitbucket App Password
        workspace: Bitbucket 워크스페이스명
        api_token: Bitbucket API Token
        
    Returns:
        BitbucketClient 인스턴스 또는 None
    """
    try:
        if not workspace or (not api_token and not (username and app_password)):
            logger.error("Bitbucket 설정이 완전하지 않습니다")
            return None

        if not username and api_token:
            from config import ATLASSIAN_CONFIG
            username = ATLASSIAN_CONFIG.get("username", "")
            if username:
                logger.info("BITBUCKET_USERNAME 미설정: ATLASSIAN_USERNAME을 API token 인증에 사용합니다")

        if api_token and not username:
            logger.error(
                "BITBUCKET_API_TOKEN 사용 시 Atlassian 계정 이메일이 필요합니다. "
                "BITBUCKET_USERNAME 또는 ATLASSIAN_USERNAME을 설정하세요."
            )
            return None

        client = BitbucketClient(
            username=username, 
            app_password=app_password, 
            workspace=workspace,
            api_token=api_token
        )

        if not client.test_connection():
            logger.error("Bitbucket 연결 테스트 실패")
            return None

        return client

    except Exception as e:
        logger.error(f"Bitbucket 클라이언트 생성 중 오류: {e}")
        return None

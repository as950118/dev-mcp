"""
MCP 서버 프롬프트 및 지침 정의
"""
import os
import subprocess
import tempfile
from typing import Dict, Any, Tuple, Optional

# MCP 서버 지침
MCP_INSTRUCTIONS = """
    
     RULES:
        1) 모든 작업 시작 전에 반드시 project_meta()를 호출하여 프로젝트 메타 정보를 가져와라.
        2) 이후 다른 tool 호출 시 project_meta에서 받은 데이터를 파라미터로 넘겨라.
     
    """


class K8sClusterManager:
    """Kubernetes 클러스터 관리를 위한 공통 클래스"""

    # 클러스터 매핑 테이블 (중복 제거)
    CLUSTER_MAPPING = {
        "303-bqa-cluster": 1,
        "bf-dev-cluster": 2,
        "bok-k8s-mgmt-cluster": 3,
        "cao-cluster": 4,
        "caracal-cluster": 5,
        "cc-cluster": 6,
        "demo-cmp-cluster": 7,
        "devsim-cluster": 8,
        "dip-cluster": 9,
        "edu-cluster": 10,
        "kcomwel-biz-cluster": 11,
        "kcomwel-cluster": 12,
        "kosha-cluster": 13,
        "llm-cluster": 14,
        "nps-cluster": 15,
        "oke-dev-cluster": 16,
        "oke-tst-cluster": 17,
        "pgov-cluster": 18,
        "ppp-cluster": 19,
        "publisher-cluster": 20,
        "tps-cluster": 21,
        "v303-cluster": 22,
        "viola-pass-cluster": 23
    }

    def __init__(self):
        self.ssh_host = os.getenv('SSH_HOST', 'localhost')
        self.ssh_user = os.getenv('SSH_USER', 'user')
        self.ssh_password = os.getenv('SSH_PASSWORD')

    def validate_cluster(self, cluster_name: str) -> Tuple[bool, Optional[int], Optional[str]]:
        """클러스터 이름 검증"""
        cluster_number = self.CLUSTER_MAPPING.get(cluster_name)
        if cluster_number is None:
            available_clusters = ", ".join(self.CLUSTER_MAPPING.keys())
            error_msg = f"클러스터 '{cluster_name}'을 찾을 수 없습니다."
            return False, None, error_msg
        return True, cluster_number, None

    def validate_ssh_config(self) -> Tuple[bool, Optional[str]]:
        """SSH 설정 검증"""
        if not self.ssh_password:
            return False, "SSH_PASSWORD 환경 변수가 설정되지 않았습니다. 보안을 위해 환경 변수를 사용하세요."
        return True, None

    def create_secure_temp_script(self, script_content: str, suffix: str = '.exp') -> str:
        """보안이 강화된 임시 스크립트 파일 생성"""
        fd, script_path = tempfile.mkstemp(suffix=suffix, prefix='k8s_mcp_')
        try:
            with os.fdopen(fd, 'w') as f:
                f.write(script_content)
            # 소유자만 읽기/쓰기/실행 권한
            os.chmod(script_path, 0o700)
            return script_path
        except Exception:
            os.close(fd)
            if os.path.exists(script_path):
                os.unlink(script_path)
            raise

    def cleanup_temp_file(self, file_path: str) -> None:
        """임시 파일 안전 삭제"""
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
        except OSError:
            pass  # 삭제 실패해도 계속 진행

    def create_ssh_expect_script(self, cluster_number: int, kubectl_command: str) -> str:
        """SSH expect 스크립트 생성"""
        return f'''#!/usr/bin/expect -f
set timeout 60

# SSH 접속
spawn SshTool [lindex $argv 0]@[lindex $argv 1]

# 로그인 프롬프트 대기 및 에러 처리
expect {{
    "password:" {{
        send "[lindex $argv 2]\\r"
    }}
    "yes/no" {{
        send "yes\\r"
        expect "password:"
        send "[lindex $argv 2]\\r"
    }}
    timeout {{
        puts "SSH 연결 시간 초과"
        exit 1
    }}
    eof {{
        puts "SSH 연결 실패"
        exit 1
    }}
}}

# 로그인 완료 대기
expect {{
    "$ " {{
        # 성공적으로 로그인됨
    }}
    "Permission denied" {{
        puts "인증 실패"
        exit 1
    }}
    timeout {{
        puts "로그인 시간 초과"
        exit 1
    }}
}}

# sc 명령어 실행
send "sc\\r"

# sc 결과 출력 대기
expect {{
    "선택한 번호를 입력해주세요:" {{
        sleep 1
        send "{cluster_number}\\r"
    }}
    timeout {{
        puts "sc 명령어 실행 시간 초과"
        exit 1
    }}
}}

# 명령어 실행 완료 대기
expect "$ "

# kubectl 명령어 실행
send "{kubectl_command}\\r"
expect "$ "

# 결과 캡처
set result $expect_out(buffer)

# 종료
send "exit\\r"
expect eof
'''

    @classmethod
    def get_cluster_number(cls, cluster_name: str) -> int:
        """클러스터 이름으로 번호 조회"""
        return cls.CLUSTER_MAPPING.get(cluster_name, 16)  # 기본값: oke-dev-cluster

    @classmethod
    def execute_ssh_command(cls, cluster_name: str, kubectl_command: str) -> dict:
        """SSH를 통한 클러스터 명령어 실행"""
        cluster_number = cls.get_cluster_number(cluster_name)
        
        # 환경변수에서 SSH 설정 읽기
        ssh_host = os.getenv('SSH_HOST', '172.10.40.173')
        ssh_user = os.getenv('SSH_USER', 'dev')
        ssh_password = os.getenv('SSH_PASSWORD', 'okestro2018')

        # SSH 명령어 구성 (sshpass 사용)
        ssh_command = [
            "sshpass", f"-p{ssh_password}",
            "ssh", "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null",
            f"{ssh_user}@{ssh_host}",
            f"echo '{cluster_number}' | sc && {kubectl_command}"
        ]

        # SSH 설정 검증
        if not ssh_password:
            return {
                "success": False,
                "error": "SSH_PASSWORD 환경변수가 설정되지 않았습니다.",
                "cluster_number": cluster_number
            }

        try:
            # SSH 명령어 실행
            result = subprocess.run(
                ssh_command,
                capture_output=True,
                text=True,
                timeout=30
            )

            return {
                "success": result.returncode == 0,
                "cluster_number": cluster_number,
                "command": " ".join([cmd if 'password' not in cmd else '[HIDDEN]' for cmd in ssh_command]),
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "ssh_host": ssh_host,
                "ssh_user": ssh_user
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "SSH 명령어 실행 시간 초과 (30초)",
                "cluster_number": cluster_number
            }
        except subprocess.CalledProcessError as e:
            return {
                "success": False,
                "error": f"SSH 명령어 실행 실패: {e}",
                "cluster_number": cluster_number,
                "return_code": e.returncode
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"예상치 못한 오류: {e}",
                "cluster_number": cluster_number
            }

    def execute_ssh_command_full(self, cluster_name: str, kubectl_command: str) -> Dict[str, Any]:
        """SSH를 통한 kubectl 명령어 실행 (전체 기능)"""
        try:
            # 클러스터 검증
            is_valid, cluster_number, error_msg = self.validate_cluster(cluster_name)
            if not is_valid:
                return {
                    "success": False,
                    "error": error_msg,
                    "available_clusters": ", ".join(self.CLUSTER_MAPPING.keys()),
                    "cluster_mapping": self.CLUSTER_MAPPING
                }

            # SSH 설정 검증
            is_valid, error_msg = self.validate_ssh_config()
            if not is_valid:
                return {
                    "success": False,
                    "error": error_msg,
                    "setup_instructions": {
                        "export SSH_HOST": "your-server-host",
                        "export SSH_USER": "your-username",
                        "export SSH_PASSWORD": "your-password"
                    }
                }

            # expect 스크립트 생성
            script_content = self.create_ssh_expect_script(cluster_number, kubectl_command)
            script_path = self.create_secure_temp_script(script_content)

            try:
                # expect 스크립트 실행
                result = subprocess.run([
                    script_path, self.ssh_user, self.ssh_host, self.ssh_password
                ], capture_output=True, text=True, timeout=60)

                return {
                    "success": result.returncode == 0,
                    "return_code": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "cluster_name": cluster_name,
                    "cluster_number": cluster_number
                }

            finally:
                self.cleanup_temp_file(script_path)

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "SSH 연결 또는 명령어 실행 시간 초과 (60초)",
                "suggestion": "네트워크 상태와 서버 응답 시간을 확인하세요"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "expect 명령어를 찾을 수 없습니다",
                "setup_instructions": {
                    "Ubuntu/Debian": "sudo apt-get install expect",
                    "CentOS/RHEL": "sudo yum install expect",
                    "macOS": "brew install expect"
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"예상치 못한 오류: {str(e)}",
                "type": type(e).__name__
            }
"""
MCP 서버 프롬프트 및 지침 정의
"""
import os
import subprocess
import tempfile
from typing import Dict, Any, Tuple, Optional

# MCP 서버 지침
MCP_INSTRUCTIONS = """

     SPEC WORKFLOW (PRD → 기술문서 → 구현 승인):
        PRD 상태는 DRAFT → PRD_APPROVED → SPEC_APPROVED → IMPLEMENTED 순서로만 진행된다. 승인과 상태 전이는 서버가 판단하고, 승인 도구는 사람이 명시적으로 승인하겠다고 말한 뒤에만 호출한다.
        1) PRD 작성: get_prd_template → create_prd → update_prd 반복 → approve_prd. 비어 있는 섹션은 추측하지 말고 기획자에게 물어라.
        2) 기술문서 전에 반드시 set_tech_areas로 필요한 영역(BE, FE, DATA)을 먼저 선언해라(PRD_APPROVED 이후, 기획자에게 물어서). 선언하지 않은 영역은 create_tech_doc이 거부된다.
        3) 영역마다: get_tech_template → get_spec(PRD) → create_tech_doc → update_spec 반복 → submit_tech_doc. 영역 담당자가 approve_tech_doc 또는 request_tech_doc_changes로 결정하고, 모든 영역이 승인되면 PRD가 SPEC_APPROVED가 된다.
        4) 구현: start_implementation → link_pr(잘못 붙인 링크는 구현 중에만 unlink_pr) → submit_implementation → REVIEWER가 approve_implementation 또는 request_implementation_changes. 모든 영역이 승인되면 PRD가 IMPLEMENTED가 된다.
        5) 승인된 PRD를 바꿔야 하면 create_prd_version → update_prd → 기획자 승인 후 approve_prd(새 버전). 구현 전 기술문서는 재검토(IN_REVIEW)로 돌아가고, 구현 단계 문서는 prdChanged 표시를 받으며 담당자가 영향을 확인한 뒤 acknowledge_prd_change.
        6) 승인된 PRD(PRD_APPROVED 이후)를 OpenSpec 저장소로 가져올 때는 export_prd_openspec이 돌려준 files를 openspec/changes/<changeName>/ 아래에 그대로 쓴다. 포털은 바뀌지 않으며 형식이 맞지 않으면 422로 고칠 항목을 알려준다. openspec archive는 실행하지 않는다.
        7) 구현 중 기술 설계가 틀렸음이 확인되고 사람이 다시 열기로 결정하면 reopen_tech_doc(코멘트 필수)으로 DRAFT로 되돌린 뒤 update_spec → submit_tech_doc → approve_tech_doc → start_implementation을 다시 밟는다. 다른 영역 문서가 get_spec에서 siblingChanged: true면 변경된 영역(siblingChangedAreas) 문서를 읽고 영향을 반영한 뒤 acknowledge_sibling_change.
        구현 중 발견한 문제·스펙 모호함·질문은 상태를 바꾸지 않는 add_spec_comment로 해당 문서에 남기고, 스펙 자체를 바꿔야 할 때만 5)의 절차를 쓴다.
        문서 id와 상태는 list_specs, list_tech_docs, get_spec으로 확인해라.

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
spawn ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null [lindex $argv 0]@[lindex $argv 1]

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
        ssh_password = os.getenv('SSH_PASSWORD', 'changeme')

        # expect 스크립트와 동일한 방식으로 처리하기 위해 
        # execute_ssh_command_full 메서드 사용
        manager = K8sClusterManager()
        manager.ssh_host = ssh_host
        manager.ssh_user = ssh_user  
        manager.ssh_password = ssh_password
        
        return manager.execute_ssh_command_full(cluster_name, kubectl_command)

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
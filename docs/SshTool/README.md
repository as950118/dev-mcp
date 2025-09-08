# MCP SSH Kubernetes 관리 도구

> SSH를 통한 원격 Kubernetes 클러스터 관리 및 모니터링 도구

## 🎯 개요

MCP 서버에서 제공하는 SSH 기반 Kubernetes 관리 도구로, 원격 클러스터의 Pod 상태 확인, 로그 조회, 자동 분석을 지원합니다.

## 🔧 제공 도구

| 도구명 | 기능 | 사용 시점 |
|--------|------|-----------|
| `run_sc_and_get_pods` | Pod 목록 조회 | 클러스터 상태 확인 |
| `get_pod_logs` | Pod 로그 조회 | 로그 확인 및 디버깅 |
| `analyze_pod_logs` | 로그 자동 분석 | 문제 진단 및 인사이트 |

## 🚀 빠른 시작

### 1. 환경 설정
```bash
export SSH_HOST="your-server-host"
export SSH_USER="your-username"  
export SSH_PASSWORD="your-password"
```

### 2. 기본 사용법
```python
# Pod 목록 조회
result = run_sc_and_get_pods()

# Pod 로그 확인  
logs = get_pod_logs(pod_name="my-app-123")

# 로그 분석
analysis = analyze_pod_logs(analysis_type="all")
```

## 📚 상세 문서

- **[종합 사용 가이드](MCP-SSH-KUBERNETES-TOOLS-GUIDE.md)** - 전체 기능 상세 설명
- **[run_sc_and_get_pods](MCP-TOOL-run_sc_and_get_pods.md)** - Pod 목록 조회 도구
- **[get_pod_logs](MCP-TOOL-get_pod_logs.md)** - Pod 로그 조회 도구  
- **[analyze_pod_logs](MCP-TOOL-analyze_pod_logs.md)** - Pod 로그 분석 도구

## 🛠 지원 환경

- **클러스터**: 23개 클러스터 지원 (oke-dev-cluster 등)
- **OS**: Linux, macOS, Windows (WSL)
- **필수 패키지**: expect

## 🆘 문제 해결

### 자주 발생하는 문제
1. **SSH 연결 실패** → SSH 호스트/계정 정보 확인
2. **expect 명령어 없음** → `sudo apt install expect` 또는 `brew install expect`
3. **클러스터 찾을 수 없음** → 지원 클러스터 목록 확인
4. **환경변수 미설정** → SSH 접속 정보 환경변수 설정

자세한 해결 방법은 [종합 가이드](MCP-SSH-KUBERNETES-TOOLS-GUIDE.md#문제-해결-가이드)를 참조하세요.

---

*최종 업데이트: 2024년 1월*

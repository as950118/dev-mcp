# MCP SSH Kubernetes 관리 도구 사용 가이드

## 📋 목차
- [개요](#개요)
- [사전 준비사항](#사전-준비사항)
- [도구 목록](#도구-목록)
- [상세 사용법](#상세-사용법)
  - [1. run_sc_and_get_pods](#1-run_sc_and_get_pods)
  - [2. get_pod_logs](#2-get_pod_logs)
  - [3. analyze_pod_logs](#3-analyze_pod_logs)
- [문제 해결 가이드](#문제-해결-가이드)
- [FAQ](#faq)

## 개요

이 문서는 사내 MCP(Model Context Protocol) 서버에서 제공하는 SSH를 통한 Kubernetes 클러스터 관리 도구들의 사용 가이드입니다. 이 도구들을 통해 원격 클러스터에 접속하여 Pod 상태 확인, 로그 조회, 로그 분석 등을 자동화할 수 있습니다.

### 🎯 주요 기능
- **원격 클러스터 접속**: SSH를 통한 안전한 클러스터 접근
- **Pod 상태 모니터링**: 실시간 Pod 상태 확인
- **로그 조회**: 특정 Pod의 로그 실시간 조회
- **로그 분석**: 에러, 성능, 보안 이슈 자동 분석

## 사전 준비사항

### 1. 시스템 요구사항
- **운영체제**: Linux, macOS, Windows (WSL)
- **필수 패키지**: `expect` 명령어 설치 필요

```bash
# Ubuntu/Debian
sudo apt-get install expect

# CentOS/RHEL
sudo yum install expect

# macOS
brew install expect
```

### 2. 환경 변수 설정
보안을 위해 SSH 접속 정보는 환경 변수로 설정해야 합니다:

```bash
export SSH_HOST="your-server-host"
export SSH_USER="your-username"
export SSH_PASSWORD="your-password"
```

### 3. 지원 클러스터 목록
현재 지원되는 클러스터 목록:

| 클러스터 이름 | 번호 | 설명 |
|-------------|------|------|
| 303-bqa-cluster | 1 | BQA 환경 |
| bf-dev-cluster | 2 | BF 개발 환경 |
| bok-k8s-mgmt-cluster | 3 | BOK 관리 클러스터 |
| cao-cluster | 4 | CAO 클러스터 |
| caracal-cluster | 5 | Caracal 클러스터 |
| cc-cluster | 6 | CC 클러스터 |
| demo-cmp-cluster | 7 | 데모 CMP 클러스터 |
| devsim-cluster | 8 | 개발 시뮬레이션 |
| dip-cluster | 9 | DIP 클러스터 |
| edu-cluster | 10 | 교육용 클러스터 |
| kcomwel-biz-cluster | 11 | KCOMWEL 비즈니스 |
| kcomwel-cluster | 12 | KCOMWEL 클러스터 |
| kosha-cluster | 13 | KOSHA 클러스터 |
| llm-cluster | 14 | LLM 클러스터 |
| nps-cluster | 15 | NPS 클러스터 |
| oke-dev-cluster | 16 | OKE 개발 클러스터 (기본값) |
| oke-tst-cluster | 17 | OKE 테스트 클러스터 |
| pgov-cluster | 18 | PGOV 클러스터 |
| ppp-cluster | 19 | PPP 클러스터 |
| publisher-cluster | 20 | Publisher 클러스터 |
| tps-cluster | 21 | TPS 클러스터 |
| v303-cluster | 22 | V303 클러스터 |
| viola-pass-cluster | 23 | Viola Pass 클러스터 |

## 도구 목록

### 🔧 도구 개요

| 도구명 | 기능 | 사용 시점 |
|--------|------|-----------|
| `run_sc_and_get_pods` | Pod 목록 조회 | 클러스터 상태 확인 시 |
| `get_pod_logs` | Pod 로그 조회 | 특정 Pod 로그 확인 시 |
| `analyze_pod_logs` | 로그 분석 | 문제 진단 및 분석 시 |

## 상세 사용법

### 1. run_sc_and_get_pods

**목적**: SSH를 통해 원격 서버에 접속하고 'sc' 명령어로 클러스터를 선택한 후 Pod 목록을 조회합니다.

#### 📝 매개변수
- `cluster_name` (선택사항): 클러스터 이름 (기본값: "oke-dev-cluster")
- `namespace` (선택사항): 네임스페이스 (기본값: "argo")

#### 💡 사용 예시

**기본 사용법 (기본 클러스터, argo 네임스페이스)**:
```python
result = run_sc_and_get_pods()
```

**특정 클러스터 지정**:
```python
result = run_sc_and_get_pods(cluster_name="demo-cmp-cluster")
```

**클러스터와 네임스페이스 모두 지정**:
```python
result = run_sc_and_get_pods(
    cluster_name="edu-cluster", 
    namespace="vista"
)
```

#### 📤 응답 형식

**성공 시**:
```json
{
  "success": true,
  "ssh_connection": "성공",
  "sc_execution": "성공",
  "cluster_selection": "oke-dev-cluster (번호: 16) 선택됨",
  "kubectl_command": "kubectl get po -n argo 실행됨",
  "cluster_name": "oke-dev-cluster",
  "namespace": "argo",
  "cluster_number": 16,
  "pod_information": [
    "NAME                    READY   STATUS    RESTARTS   AGE",
    "my-app-123456-abcde    1/1     Running   0          2d",
    "worker-789012-fghij    1/1     Running   1          1d"
  ],
  "raw_output": "전체 SSH 세션 출력",
  "error_output": ""
}
```

**실패 시**:
```json
{
  "success": false,
  "error": "클러스터 'wrong-cluster'을 찾을 수 없습니다.",
  "available_clusters": "303-bqa-cluster, bf-dev-cluster, ...",
  "cluster_mapping": {...}
}
```

### 2. get_pod_logs

**목적**: 특정 Pod의 로그를 조회합니다. Pod 이름을 지정하지 않으면 자동으로 첫 번째 Running 상태의 Pod를 선택합니다.

#### 📝 매개변수
- `cluster_name` (선택사항): 클러스터 이름 (기본값: "oke-dev-cluster")
- `namespace` (선택사항): 네임스페이스 (기본값: "argo")
- `pod_name` (선택사항): Pod 이름 (None이면 자동 선택)
- `tail_lines` (선택사항): 조회할 로그 라인 수 (기본값: 100)

#### 💡 사용 예시

**자동 Pod 선택으로 최근 100줄 로그 조회**:
```python
result = get_pod_logs()
```

**특정 Pod의 로그 조회**:
```python
result = get_pod_logs(
    pod_name="my-app-123456-abcde",
    tail_lines=50
)
```

**다른 클러스터의 특정 네임스페이스에서 로그 조회**:
```python
result = get_pod_logs(
    cluster_name="demo-cmp-cluster",
    namespace="vista",
    pod_name="worker-789012-fghij",
    tail_lines=200
)
```

#### 📤 응답 형식

**성공 시**:
```json
{
  "success": true,
  "cluster_name": "oke-dev-cluster",
  "namespace": "argo",
  "pod_name": "my-app-123456-abcde",
  "tail_lines": 100,
  "log_content": "2024-01-15 10:30:01 INFO Starting application...\n2024-01-15 10:30:02 INFO Database connected...",
  "log_lines": 95,
  "raw_output": "전체 SSH 세션 출력",
  "error_output": ""
}
```

### 3. analyze_pod_logs

**목적**: Pod 로그를 자동으로 분석하여 에러, 성능 이슈, 보안 문제 등을 탐지합니다.

#### 📝 매개변수
- `cluster_name` (선택사항): 클러스터 이름 (기본값: "oke-dev-cluster")
- `namespace` (선택사항): 네임스페이스 (기본값: "argo")
- `pod_name` (선택사항): Pod 이름 (None이면 자동 선택)
- `analysis_type` (선택사항): 분석 유형 (기본값: "error")
  - `"error"`: 에러만 분석
  - `"performance"`: 성능 이슈만 분석
  - `"security"`: 보안 이슈만 분석
  - `"all"`: 모든 유형 분석

#### 💡 사용 예시

**에러 분석만 수행**:
```python
result = analyze_pod_logs()
```

**모든 유형의 분석 수행**:
```python
result = analyze_pod_logs(analysis_type="all")
```

**특정 Pod의 성능 분석**:
```python
result = analyze_pod_logs(
    pod_name="my-app-123456-abcde",
    analysis_type="performance"
)
```

**다른 클러스터에서 보안 분석**:
```python
result = analyze_pod_logs(
    cluster_name="demo-cmp-cluster",
    namespace="vista",
    analysis_type="security"
)
```

#### 📤 응답 형식

**에러 분석 결과**:
```json
{
  "success": true,
  "cluster_name": "oke-dev-cluster",
  "namespace": "argo",
  "pod_name": "my-app-123456-abcde",
  "analysis_type": "error",
  "total_log_lines": 150,
  "analysis_timestamp": "2024-01-15 14:30:25",
  "error_analysis": {
    "total_errors": 3,
    "error_types": ["Connection refused", "ERROR", "Failed"],
    "error_summary": "총 3개의 에러가 발견되었습니다."
  }
}
```

**전체 분석 결과**:
```json
{
  "success": true,
  "cluster_name": "oke-dev-cluster",
  "namespace": "argo",
  "pod_name": "my-app-123456-abcde",
  "analysis_type": "all",
  "total_log_lines": 200,
  "analysis_timestamp": "2024-01-15 14:35:12",
  "error_analysis": {
    "total_errors": 5,
    "error_types": ["ERROR", "Exception", "Failed"],
    "error_summary": "총 5개의 에러가 발견되었습니다."
  },
  "performance_analysis": {
    "total_issues": 2,
    "issue_types": ["slow", "timeout"],
    "performance_summary": "총 2개의 성능 관련 이슈가 발견되었습니다."
  },
  "security_analysis": {
    "total_issues": 1,
    "issue_types": ["unauthorized"],
    "security_summary": "총 1개의 보안 관련 이슈가 발견되었습니다."
  },
  "overall_summary": {
    "total_issues_found": 8,
    "recommendation": "즉시 조치가 필요한 이슈들이 발견되었습니다.",
    "priority": "HIGH"
  }
}
```

## 문제 해결 가이드

### 🚨 일반적인 오류와 해결방법

#### 1. SSH 연결 실패
**오류**: `SSH 실행 실패: Connection refused`

**원인**: 
- SSH 서버가 실행되지 않음
- 네트워크 연결 문제
- 잘못된 SSH 호스트 정보

**해결방법**:
```bash
# SSH 연결 테스트
SshTool username@hostname

# 환경 변수 확인
echo $SSH_HOST
echo $SSH_USER
# 비밀번호는 보안상 출력하지 마세요
```

#### 2. expect 명령어 없음
**오류**: `expect 명령어를 찾을 수 없습니다`

**해결방법**:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install expect

# CentOS/RHEL
sudo yum install expect

# macOS
brew install expect
```

#### 3. 클러스터를 찾을 수 없음
**오류**: `클러스터 'wrong-name'을 찾을 수 없습니다`

**해결방법**: 
- 지원되는 클러스터 목록 확인
- 정확한 클러스터 이름 사용

#### 4. 환경 변수 미설정
**오류**: `SSH_PASSWORD 환경 변수가 설정되지 않았습니다`

**해결방법**:
```bash
export SSH_HOST="your-server-host"
export SSH_USER="your-username"
export SSH_PASSWORD="your-password"

# 영구 설정 (bashrc/zshrc에 추가)
echo 'export SSH_HOST="your-server-host"' >> ~/.bashrc
echo 'export SSH_USER="your-username"' >> ~/.bashrc
echo 'export SSH_PASSWORD="your-password"' >> ~/.bashrc
source ~/.bashrc
```

#### 5. 시간 초과 오류
**오류**: `SSH 연결 또는 명령어 실행 시간 초과 (60초)`

**해결방법**:
- 네트워크 상태 확인
- 서버 부하 상태 확인
- 잠시 후 다시 시도

### 🔍 디버깅 팁

1. **상세 로그 확인**: 응답의 `raw_output` 필드에서 전체 실행 과정 확인
2. **단계별 테스트**: 먼저 `run_sc_and_get_pods`로 연결 테스트 후 다른 도구 사용
3. **권한 확인**: SSH 사용자가 kubectl 명령어 실행 권한이 있는지 확인

## FAQ

### Q1: 여러 클러스터를 동시에 모니터링할 수 있나요?
**A**: 현재는 한 번에 하나의 클러스터만 접근 가능합니다. 여러 클러스터를 모니터링하려면 각각 별도의 호출이 필요합니다.

### Q2: 로그 분석 결과를 파일로 저장할 수 있나요?
**A**: 도구 자체에서는 파일 저장 기능을 제공하지 않습니다. 응답 결과를 받아서 별도로 파일에 저장해야 합니다.

### Q3: 실시간 로그 모니터링이 가능한가요?
**A**: 현재는 특정 시점의 로그만 조회 가능합니다. 실시간 모니터링을 위해서는 주기적으로 호출해야 합니다.

### Q4: 다른 네임스페이스의 Pod도 조회할 수 있나요?
**A**: 네, `namespace` 매개변수를 통해 원하는 네임스페이스를 지정할 수 있습니다.

### Q5: 로그 분석에서 커스텀 패턴을 추가할 수 있나요?
**A**: 현재는 미리 정의된 패턴만 사용합니다. 커스텀 패턴이 필요하다면 개발팀에 요청해주세요.

### Q6: SSH 비밀번호를 환경 변수로 설정하는 것이 안전한가요?
**A**: 보안상 SSH 키 인증을 권장하지만, 현재 구조상 비밀번호 인증을 사용합니다. 환경 변수는 하드코딩보다는 안전하지만, 프로덕션 환경에서는 더 안전한 인증 방법을 고려해야 합니다.



---

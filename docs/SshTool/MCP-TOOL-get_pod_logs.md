# get_pod_logs

> SSH를 통한 Kubernetes Pod 로그 조회 도구

## 📝 기능

원격 클러스터의 특정 Pod 로그를 조회합니다. Pod 이름을 지정하지 않으면 Running 상태의 첫 번째 Pod를 자동으로 선택합니다.

### 주요 기능
- 자동 Pod 선택 (Running 상태 우선)
- 지정된 라인 수만큼 로그 조회
- 구조화된 로그 데이터 반환
- 실시간 로그 상태 확인

## 📋 매개변수

| 매개변수 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `cluster_name` | string | "oke-dev-cluster" | 접속할 클러스터 이름 |
| `namespace` | string | "argo" | Pod가 위치한 네임스페이스 |
| `pod_name` | string | None | 조회할 Pod 이름 (None이면 자동 선택) |
| `tail_lines` | int | 100 | 조회할 로그 라인 수 |

## 💡 사용 예시

### 자동 Pod 선택
```python
# 자동으로 Pod 선택하여 최근 100줄 조회
result = get_pod_logs()
```

### 특정 Pod 로그 조회
```python
# 특정 Pod의 최근 500줄 조회
result = get_pod_logs(
    pod_name="my-app-123456-abcde", 
    tail_lines=500
)
```

### 다른 클러스터에서 조회
```python
# 다른 클러스터의 특정 네임스페이스에서 조회
result = get_pod_logs(
    cluster_name="demo-cmp-cluster",
    namespace="production",
    pod_name="api-server-456"
)
```

## 📤 응답 형식

### 성공 시
```json
{
  "success": true,
  "cluster_name": "oke-dev-cluster",
  "namespace": "argo",
  "pod_name": "my-app-123456-abcde",
  "tail_lines": 100,
  "log_content": "2024-01-15 10:30:01 INFO Starting application...\n2024-01-15 10:30:02 INFO Database connected...",
  "log_lines": 95,
  "timestamp": "2024-01-15 10:35:20",
  "raw_output": "전체 SSH 출력"
}
```

### 실패 시
```json
{
  "success": false,
  "error": "네임스페이스 'argo'에서 Running 상태의 파드를 찾을 수 없습니다",
  "suggestion": "Pod 이름을 직접 지정하거나 네임스페이스를 확인하세요"
}
```

## 🎯 사용 시나리오

### 디버깅
- 애플리케이션 에러 원인 추적
- 배포 후 상태 확인
- 성능 문제 분석

### 모니터링
- 주기적인 로그 확인
- 시스템 상태 점검
- 장애 대응

## 🛠 문제 해결

### 일반적인 오류
1. **Pod를 찾을 수 없음** → 네임스페이스 확인 또는 직접 Pod 이름 지정
2. **SSH 연결 실패** → 네트워크 및 인증 정보 확인
3. **권한 부족** → kubectl logs 실행 권한 확인

### 성능 최적화 팁
- 필요한 만큼만 `tail_lines` 설정
- 대용량 로그는 단계적으로 조회
- 정확한 Pod 이름 지정으로 검색 시간 단축

---

*자세한 내용은 [종합 가이드](MCP-SSH-KUBERNETES-TOOLS-GUIDE.md)를 참조하세요.*
# run_sc_and_get_pods

> SSH를 통한 Kubernetes Pod 목록 조회 도구

## 📝 기능

원격 클러스터에 SSH 접속하여 `sc` 명령어로 클러스터를 선택하고, 지정된 네임스페이스의 Pod 목록을 조회합니다.

### 주요 기능
- SSH 자동 접속 및 클러스터 선택
- Pod 상태 정보 수집
- 구조화된 데이터 반환

## 📋 매개변수

| 매개변수 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `cluster_name` | string | "oke-dev-cluster" | 접속할 클러스터 이름 |
| `namespace` | string | "argo" | 조회할 네임스페이스 |

### 지원 클러스터
23개 클러스터 지원 (oke-dev-cluster, demo-cmp-cluster, edu-cluster 등)

## 💡 사용 예시

### 기본 사용법
```python
# 기본 설정으로 조회
result = run_sc_and_get_pods()
```

### 특정 클러스터 지정
```python
# 특정 클러스터와 네임스페이스 지정
result = run_sc_and_get_pods(
    cluster_name="demo-cmp-cluster", 
    namespace="production"
)
```

## 📤 응답 형식

### 성공 시
```json
{
  "success": true,
  "cluster_name": "oke-dev-cluster",
  "namespace": "argo",
  "pods_count": 5,
  "running_pods": 3,
  "pods_structured": [
    {
      "name": "my-app-123456-abcde",
      "namespace": "argo",
      "ready": "1/1",
      "status": "Running",
      "restarts": 0,
      "age": "2d"
    }
  ],
  "pod_information": ["원본 kubectl 출력"],
  "raw_output": "전체 SSH 출력"
}
```

### 실패 시
```json
{
  "success": false,
  "error": "클러스터를 찾을 수 없습니다",
  "available_clusters": "지원 클러스터 목록"
}
```

## 🛠 문제 해결

### 일반적인 오류
1. **SSH 연결 실패** → SSH 호스트/계정 정보 확인
2. **클러스터 찾을 수 없음** → 지원 클러스터 목록 확인
3. **권한 부족** → kubectl 실행 권한 확인

### 디버깅 팁
- `raw_output` 필드에서 전체 실행 과정 확인
- 환경변수 설정 상태 점검
- 네트워크 연결 상태 확인

---

*자세한 내용은 [종합 가이드](MCP-SSH-KUBERNETES-TOOLS-GUIDE.md)를 참조하세요.*
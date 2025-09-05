# analyze_pod_logs

> Kubernetes Pod 로그 자동 분석 도구

## 📝 기능

Pod 로그를 자동으로 분석하여 에러, 성능 이슈, 보안 문제를 탐지하고 실행 가능한 인사이트를 제공합니다.

### 주요 기능
- 다중 패턴 기반 로그 분석
- 에러/성능/보안 측면 종합 분석
- 우선순위 기반 권장사항 제시
- 자동화된 문제 탐지

## 📋 매개변수

| 매개변수 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `cluster_name` | string | "oke-dev-cluster" | 접속할 클러스터 이름 |
| `namespace` | string | "argo" | Pod가 위치한 네임스페이스 |
| `pod_name` | string | None | 분석할 Pod 이름 (None이면 자동 선택) |
| `analysis_type` | string | "error" | 분석 유형 |

### 분석 유형

| 유형 | 설명 | 탐지 항목 |
|------|------|----------|
| `error` | 에러 및 예외 분석 | Fatal, Exception, Failed, HTTP 4xx/5xx |
| `performance` | 성능 문제 분석 | 응답시간, 메모리 사용량, 느린 쿼리 |
| `security` | 보안 이슈 분석 | 인증 실패, 권한 오류, 보안 위협 |
| `all` | 종합 분석 | 모든 유형의 이슈 통합 분석 |

## 💡 사용 예시

### 에러 분석
```python
# 기본 에러 분석
result = analyze_pod_logs()
```

### 종합 분석
```python
# 모든 유형의 분석 수행
result = analyze_pod_logs(analysis_type="all")
```

### 특정 Pod 성능 분석
```python
# 특정 Pod의 성능 이슈 분석
result = analyze_pod_logs(
    pod_name="api-server-456",
    analysis_type="performance"
)
```

## 📤 응답 형식

### 에러 분석 결과
```json
{
  "success": true,
  "analysis_type": "error",
  "total_log_lines": 200,
  "error_analysis": {
    "critical_errors": 2,
    "general_errors": 5,
    "total_errors": 7,
    "severity": "HIGH"
  }
}
```

### 종합 분석 결과
```json
{
  "success": true,
  "analysis_type": "all",
  "error_analysis": { "total_errors": 7, "severity": "HIGH" },
  "performance_analysis": { "total_issues": 4 },
  "security_analysis": { "total_issues": 2 },
  "overall_summary": {
    "total_issues_found": 13,
    "priority": "HIGH",
    "recommendation": "치명적 에러가 발생했습니다. 즉시 조치가 필요합니다",
    "next_actions": [
      "1. 즉시 애플리케이션 상태 점검",
      "2. 에러 컨텍스트 분석 및 근본 원인 파악"
    ]
  }
}
```

## 🎯 분석 패턴

### 에러 패턴
- **Critical**: FATAL, OutOfMemoryError, panic
- **General**: ERROR, Exception, Failed, Timeout
- **HTTP**: 4xx, 5xx 상태 코드

### 성능 패턴
- **응답시간**: response time, took, duration
- **메모리**: memory usage, heap size, GC time
- **쿼리**: slow query, query time, timeout

### 보안 패턴
- **인증**: unauthorized, authentication failed
- **권한**: forbidden, permission denied
- **위협**: SQL injection, XSS, CSRF

## 🎯 사용 시나리오

### 장애 대응
1. 에러 분석으로 문제 유형 파악
2. 성능 분석으로 병목 지점 식별
3. 종합 분석으로 전체 상황 파악

### 정기 모니터링
- 주요 서비스 상태 점검
- 성능 트렌드 모니터링
- 보안 이슈 조기 탐지

## 🛠 문제 해결

### 일반적인 오류
1. **로그 조회 실패** → Pod 상태 및 권한 확인
2. **분석 내용 없음** → 로그 내용 및 패턴 확인
3. **분석 오류** → 로그 형식 및 크기 점검

---

*자세한 내용은 [종합 가이드](MCP-SSH-KUBERNETES-TOOLS-GUIDE.md)를 참조하세요.*

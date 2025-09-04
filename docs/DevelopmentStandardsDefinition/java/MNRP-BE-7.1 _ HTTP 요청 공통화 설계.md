# MNRP-BE-7.1 : HTTP 요청 공통화 설계

**페이지 ID**: 2107244729  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244729/MNRP-BE-7.1+HTTP  
**최종 수정**: 2025-08-13T10:01:02.048Z  
**작성자**: 최두영  
**경로**: MNRP-BE-7.1 : HTTP 요청 공통화 설계

---

none

# 4. 요청 공통화

### 4.1. 목적

- API 간 통신 시 공통적으로 사용하는 HTTP 헤더 네이밍 표준을 정의하여 **일관성**, **가독성**, **확장성** 확보합니다
- 사용자 식별 등 필수 정보가 모든 API 요청에 명확히 포함되도록 합니다

---

### 4.2. 헤더 명명 규칙

| 구분 | 설명 | 예시 |
| --- | --- | --- |
| 의미 기반 명명 | 기능 중심으로 명확하게 | `User-Id`, `Client-Version` |
| 고유 접두사 명명 | 조직/제품 식별자 포함 | `Vista-Request-Id`, `Vista-User-Id` |
| 소문자 사용 여부 | HTTP는 대소문자 구분 하지않음  일반적으론 `Pascal-Case` 사용 | `User-Id`, `Request-Id` |

---

### 4.3. 공통 필수 헤더 목록

| **요청구분** | 헤더 이름 | 필수 여부 | 설명 | 예시 값 |
| --- | --- | --- | --- | --- |
| g/w | `traceparent` | 필수 | 요청 추적용 고유 ID (UUID 또는 trace id)  게이트웨이에서 식별해준 데이터가 셋팅된  국제표준 준수  <https://www.w3.org/TR/trace-context/#traceparent-header> | `traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01` |
| client | `Request-Origin-Name` | 필수 | 서비스 요청지 이름 | `CMP-USER-CONSOLE` |
| client | `Request-Origin-Version` | 필수 | 서비스 요청지 버전 | `v1.0` |
| client | `Cmp-User-Id` | 필수 | 로그인 사용자 식별자 현재 클라이언트에서는 auth token으로 대체함 | `123e4567-e89b-12d3-a456-426614174000` |
| client | `Cmp-Workspace-Id` | 선택 | 워크스페이스 ID | `corp-a123` |
| client | `Cmp-Attr-Id` | 선택 | 속성 ID |  |

---

### 4.4. 예시 요청 헤더

POST /api/resource HTTP/1.1
Host: api.example.com
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
Request-Origin-Name: CMP-USER-CONSOLE
Request-Origin-Version: v1.0
Governance-User-Id: 123e4567-e89b-12d3-a456-426614174000
Governance-Workspace-Id: corp-a123

---

### 4.5. 가이드라인 요약

- `userId`는 모든 요청에 **반드시 포함**
- `X-` 접두사는 신규 도입 시 **가급적 사용하지 않음**
- 조직 접두사 (`Monitoring-`, `Acme-`)는 향후 확장 시 고려
- 헤더 이름은 Pascal-Case 또는 kebab-case 일관 유지

---

### 4.6. ABAC을 위한 리소스에 대한 구분

1. URI : `/{ResourceType}/{ResourceId}`
2. 각 API에 대상 ResourceType을 사전에 정의

uri 기반으로 리소스에 대해 명시적으로 구분

API 컨트롤러에 어노테이션 형태로, 해당 API가 어떤 ResourceType인지, 어떤 권한이 있어야하는지에 대한 제어 기능 제공 예정

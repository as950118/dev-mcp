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

| 발생시점        | 헤더명                   | 필수여부 | 설명                                                                                          | 예시데이터                          |
|-----------------|--------------------------|----------|---------------------------------------------------------------------------------------------|-------------------------------------|
| g/w             | traceparent              | 필수     | 요청 추적용 고유 ID. version-traceid-spanid-flag (version,flag는 00,01로 고정해 사용. 길이 8바이트) | traceparent: 00-4bf92f3577b34da6a3ce929d0e04736-00f067aa0ba902b7-1 |
| g/w             | Cmp-Gw-UserId            | 필수     | 토큰에서 추출된 사용자 정보                                                                    | UUID                                |
| g/w             | Cmp-Gw-AttributeIds      | 선택 (서버에 의해 리소스 필터링이 필요한 API의 경우 한정적으로 제공) | 게이트웨이에서 사용자가 접근 가능한 속성 목록. 쉼표 형태의 목록으로 제공                  | key:value,key:value,key:value        |
| client          | Cmp-Channel-OriginName   | 필수     | 요청 채널(요청지, client) 이름                                                                | CMP-USER-CONSOLE INTERFACE-BRIDGE   |
| client          | Cmp-Channel-OriginVersion| 필수     | 요청 채널 버전                                                                                | v1.0                                |
| client          | Cmp-Channel-WorkspaceId  | 선택 (사용자콘솔에서는 미입력 시 Resource성 API 조회 불가)   | 요청 채널 워크스페이스 ID                                                             | UUID                                |
| client (Cookie) | Cmp-Channel-AccessToken  | 필수     | 요청 채널 인증 단기성 JWT 토큰. 재발급 시 기존 토큰 재사용 불가                                 | JWT                                 |
| client (Cookie) | Cmp-Channel-RefreshToken | 필수     | 요청 채널 토큰 재발급 받기 위한 토큰. 세션과 연동되어 있으며, 서버에 의해 회수 가능함                | UUID                                |

---

### 4.4. 예시 요청 헤더

클라이언트에서 전송하는 요청은 다음과 같습니다.
```
POST /api/resource HTTP/1.1
Host: api.example.com
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
Cmp-Channel-OriginName: CMP-USER-CONSOLE
Cmp-Channel-OriginVersion: v1.0
Cmp-Channel-WorkspaceId: 456e4567-e89b-12d3-a456-426614174000
Cookie: Cmp-Channel-AccessToken=eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...;Cmp-Channel-RefreshToken=567e4567-e89b-12d3-a456-426614174000
```

게이트웨이에서 서버로 전송하는 요청은 다음과 같습니다.
Cmp-Gw로 시작하는 헤더가 추가되고, 나머지 헤더와 쿠키는 그대로 전달됩니다.
```
POST /api/resource HTTP/1.1
Host: api.example.com
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
Cmp-Gw-UserId: 123e4567-e89b-12d3-a456-426614174000
Cmp-Gw-AttributeIds: work-code:WC123456, catalog:a1234567 
Cmp-Channel-OriginName: CMP-USER-CONSOLE
Cmp-Channel-OriginVersion: v1.0
Cmp-Channel-WorkspaceId: 456e4567-e89b-12d3-a456-426614174000
Cookie: Cmp-Channel-AccessToken=eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...;Cmp-Channel-RefreshToken=567e4567-e89b-12d3-a456-426614174000
```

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

> 일관된 속성 포맷을 위해, Rest 규격을 통한 관리
> - 단일 대상 : Gateway에서 접근 가능한지 검증  (Rest 기반)
> - 목록 대상 : Gateway에서 접근 가능한 속성 목록(헤더참조)을 제공, 각 서버에서 속성에 해당되는 데이터만 필터링하여 제공

- URL 기반으로 리소스에 대해 명시적으로 구분
- API 컨트롤러에 어노테이션 형태로, 해당 API가 어떤 ResourceType인지, 어떤 권한이 있어야하는지에 대한 제어 기능 제공 예정
- 사전에 ResourceType을 정의  (별칭과 함께)
    - Instance  (instances)
    - Namespace (namespaces)
    - Pod (pods)
- 각 Endpoint들은 어떤 리소스 타입을 대상으로 하는 API인지 명시한다.
    - (방법은 거버넌스 팀에서 어노테이션 라이브러리를 제공하며, resourceType이 비어있는 경우 ABAC 대상이 아님)
- 서버에서는 /resource-type/{value} 형태의 쌍을 이루는 가장 마지막 값을 찾아 ABAC 판단 재료로 사용

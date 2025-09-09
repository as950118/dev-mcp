# MNRP-BE-13.1 : 개발 공통 코드 설계

**페이지 ID**: 2107245764  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245764/MNRP-BE-13.1  
**최종 수정**: 2025-08-13T10:01:23.616Z  
**작성자**: 최두영  
**경로**: MNRP-BE-13.1 : 개발 공통 코드 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.21 | 초안 작성 |
|  | 2025.07.28 | 구조를 필요로 하는 내용은 mermaid 그림 추가 |
|  | 2025.08.04 | common\_error\_code 테이블 초안  공통코드와 에러코드 분리 |

none

# 1. 개요

공통 코드는 시스템 전반에서 반복적으로 사용되는 코드 값을 표준화하여, 일관된 데이터 처리와 UI 구성, 유지보수의 효율성을 높이는 데 목적이 있습니다. 이 문서는 공통 코드를 실제로 어떻게 구현하고 운영할지를 중점적으로 다룹니다.

---

# 2. 목적

- 전사 시스템에서 공통적으로 사용하는 코드 체계를 통합 관리
- API 기반 코드 조회 방식 구현
- 관리자 등록/수정 기능을 통한 운영 유연성 확보
- 정적(enum) + 동적(DB) 방식을 병행하는 코드 관리 전략 수립

---

# 3. 구현 대상 및 구성 요소

- DB 테이블: 코드 그룹, 코드 항목
- 백엔드: 코드 API (조회/등록/수정)
- 프론트: 드롭다운, 라벨 매핑
- 관리자 UI: 코드 CRUD

왜 구분하는가?

1. **Admin UI**

   - 운영자/관리자용 화면
   - 공통 코드 등록, 수정, 삭제 같은 관리 기능
   - 접근 권한이 제한됨
2. **일반 Front (사용자 화면)**

   - 최종 사용자(서비스 이용자)용 화면
   - 공통 코드 조회하여 드롭다운, 상태 표시 등에 활용
8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem9efab9f0-9e28-4493-9e3a-499aed4c904aari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTION
graph TD
DB[DB]
Backend[Backend]
Front[Front]
Admin[AdminUI]
DB --- Backend
Backend --- Front
Backend --- AdminMermaid diagramdefault9efab9f0-9e28-4493-9e3a-499aed4c904a8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem9efab9f0-9e28-4493-9e3a-499aed4c904aari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
DB[DB]
Backend[Backend]
Front[Front]
Admin[AdminUI]
DB --- Backend
Backend --- Front
Backend --- AdminMermaid diagramdefault9efab9f0-9e28-4493-9e3a-499aed4c904a

---

# 4. 시스템 연계 흐름

1. 공통 코드 등록: 관리자 UI → POST /common-code → DB 저장
2. 서비스 조회: 각 서비스에서 API 또는 캐시를 통해 공통 코드 로딩
3. 사용 예: 드롭다운, 상태 출력, 유효성 검사 등

8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystemf3088f68-2988-48b9-a918-48b35d7cc897ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
AdminUI[관리자 UI]
API[Spring Boot API]
DB[DB]
Service[서비스 Layer]
Front[프론트]
User[사용자 화면]
AdminUI --> API
API --> DB
DB --> Service
Service --> Front
Front --> UserMermaid diagramdefaultf3088f68-2988-48b9-a918-48b35d7cc8978c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystemf3088f68-2988-48b9-a918-48b35d7cc897ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
AdminUI[관리자 UI]
API[Spring Boot API]
DB[DB]
Service[서비스 Layer]
Front[프론트]
User[사용자 화면]
AdminUI --> API
API --> DB
DB --> Service
Service --> Front
Front --> UserMermaid diagramdefaultf3088f68-2988-48b9-a918-48b35d7cc897mermaid

graph TD
 AdminUI[관리자 UI]
 API[Spring Boot API]
 DB[DB]
 Service[서비스 Layer]
 Front[프론트]
 User[사용자 화면]

AdminUI --> API
API --> DB
DB --> Service
Service --> Front
Front --> User

---

# 5. 기술 스택 및 구성

- DB: MariaDB (공통 코드 테이블)
- 백엔드: Spring Boot 3.4.7, Spring Data JPA, Hibernate
- 캐시: Caffeine 또는 Redis
- 프론트: Vue 등에서 공통 코드 조회
- 배포: CI/CD를 통한 자동 반영

8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystemcabdf198-4881-4c3d-9a88-7c3272af1d77ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONclassDiagram
```mermaid
class DB {
+MariaDB
+공통 코드 테이블
}
class Cache {
+Caffeine
+Redis (옵션)
}
class API\_Layer {
+Spring Boot 3.4.7
+Spring Data JPA
+Hibernate
}
class Service\_Layer {
+코드 조회 로직
+캐시 무효화 정책
}
class Front {
+Vue
+공통 코드 드롭다운/라벨 매핑
}
class AdminUI {
+코드 CRUD 화면
+Swagger 제한 관리
}
DB <.. API\_Layer : JPA 저장/조회
Cache <.. API\_Layer : 캐시 조회/저장
API\_Layer <.. Service\_Layer : 서비스 호출
Service\_Layer <.. Front : API 호출
Service\_Layer <.. AdminUI : 관리 기능 호출
Mermaid diagramdefaultcabdf198-4881-4c3d-9a88-7c3272af1d778c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystemcabdf198-4881-4c3d-9a88-7c3272af1d77ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONclassDiagram
class DB {
+MariaDB
+공통 코드 테이블
}
class Cache {
+Caffeine
+Redis (옵션)
}
class API\_Layer {
+Spring Boot 3.4.7
+Spring Data JPA
+Hibernate
}
class Service\_Layer {
+코드 조회 로직
+캐시 무효화 정책
}
class Front {
+Vue
+공통 코드 드롭다운/라벨 매핑
}
class AdminUI {
+코드 CRUD 화면
+Swagger 제한 관리
}
DB <.. API\_Layer : JPA 저장/조회
Cache <.. API\_Layer : 캐시 조회/저장
API\_Layer <.. Service\_Layer : 서비스 호출
Service\_Layer <.. Front : API 호출
Service\_Layer <.. AdminUI : 관리 기능 호출
Mermaid diagramdefaultcabdf198-4881-4c3d-9a88-7c3272af1d77
```

---

# 6. API 설계 예시

- GET /common-code/{groupId} → 그룹별 코드 목록

```json
응답 예시:
[
  {
    "code": "A",
    "label": "활성",
    "sortOrder": 1
  },
  {
    "code": "I",
    "label": "비활성",
    "sortOrder": 2
  }
]
```

- POST /common-code → 코드 등록 (관리자)

```json
요청 예시:
{
  "groupId": "status",
  "code": "A",
  "labelKo": "활성",
  "labelEn": "Active",
  "sortOrder": 1
}
```

- PUT /common-code/{codeId} → 코드 수정

```json
요청 예시:
{
  "labelKo": "비활성",
  "labelEn": "Inactive",
  "sortOrder": 2,
  "isActive": false
}
```
---

# 7. DB 스키마 정의

### 공통 코드 그룹 : common\_code\_group

| 컬럼명 | 타입 | 설명 |
| --- | --- | --- |
| group\_id | VARCHAR | PK |
| group\_name | VARCHAR | 그룹명 |
| description | TEXT | 설명 |
| is\_active | BOOLEAN | 사용 여부 |
| created\_at | DATETIME | 생성일 |

### 공통 코드 : common\_code

|  |  |  |
| --- | --- | --- |
| 컬럼명 | 타입 | 설명 |
| code\_id | BIGINT | PK |
| group\_id | VARCHAR | FK (common\_code\_group) |
| code | VARCHAR | 코드값 |
| label\_ko | VARCHAR | 한국어 라벨 |
| label\_en | VARCHAR | 영어 라벨 |
| sort\_order | INT | 정렬 순서 |
| is\_active | BOOLEAN | 사용 여부 |
| created\_at | DATETIME | 생성일 |

### 에러코드 : common\_error\_code

| 컬럼명 | 타입 | 설명 |
| --- | --- | --- |
| `error_code` | VARCHAR(30) | 비즈니스 에러 코드 (ex. `USR-CIS-ERR-000001`) |
| `message_ko` | TEXT | 한국어 메시지 |
| `message_en` | TEXT | 영어 메시지 |
| `http_status` | INT | HTTP 상태 코드 (200 고정 또는 원래 상태코드) |
| `portal` | VARCHAR(10) | 포털 구분 (`USR`, `ADM`, `SYS`) |
| `service_domain` | VARCHAR(20) | 서비스 구분 (`CIS`, `AUTH`, `MSTR` 등) |
| `error_level` | VARCHAR(10) | `CRITICAL`, `ERROR`, `WARNING` 등 |
| `is_retryable` | BOOLEAN | 재시도 가능 여부 |
| `is_active` | BOOLEAN | 사용 여부 |
| `created_at` | DATETIME | 생성일 |
| `updated_at` | DATETIME | 수정일 (선택) |

---

# 8. 테스트 전략

- 단위 테스트: 유틸, 서비스 레이어 검증
- 통합 테스트: 코드 등록 → 조회 → 수정 전체 흐름 검증
- E2E 테스트: 프론트 연동 테스트 포함

---

# 9. 운영 고려사항

- 코드 삭제 대신 비활성화 처리
- Swagger에는 관리자 기능 노출 제한
- 코드 변경 시 캐시 무효화 정책 마련

---

# 10. 확장 전략

- 다국어 지원을 위한 locale 기반 라벨 관리
- 코드 변경 이력 테이블 추가
- enum ↔ DB 자동 변환 유틸 적용

---

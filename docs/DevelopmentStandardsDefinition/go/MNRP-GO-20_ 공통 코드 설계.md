# MNRP-GO-20: 공통 코드 설계

**페이지 ID**: 2107310672  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310672/MNRP-GO-20  
**최종 수정**: 2025-08-13T10:27:17.241Z  
**작성자**: 최두영  
**경로**: MNRP-GO-20: 공통 코드 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.08.04 | 초안 작성 |

none

## 1. 개요

본 문서는 시스템 전반에서 사용되는 공통 코드 및 에러 코드를 중앙 집중화된 DB 테이블로 관리하고, 이를 기반으로 다국어 지원, UI/UX 일관성, 에러 메시지 통합 대응을 가능하게 하기 위한 스키마 정의를 제공합니다.

---

## 2. 목적

- 시스템 전반에서 사용되는 코드 및 에러 메시지에 대한 일관된 관리
- 다양한 애플리케이션 언어(Java, Go 등)에서 초기 로딩 시 메모리에 캐싱하여 성능 향상
- 다국어(한국어/영어) 및 도메인별 서비스 분리를 통한 유지 보수성 향상
- API/프론트/백오피스 등 다양한 클라이언트에서 동일 기준으로 코드 사용 가능

---

## 3. 구성도

2100206946342820699874051db11https://okestro.atlassian.net/wikidb0630420

---

## 4. 테이블 스키마 정의

### 4.1 공통 코드 그룹 : common\_code\_group

| 컬럼명 | 타입 | 설명 |
| --- | --- | --- |
| group\_id | VARCHAR | PK |
| group\_name | VARCHAR | 그룹명 |
| description | TEXT | 설명 |
| is\_active | BOOLEAN | 사용 여부 |
| created\_at | DATETIME | 생성일 |

### 4.2 공통 코드 : common\_code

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

### 4.3 에러코드 : common\_error\_code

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

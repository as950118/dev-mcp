# MNRP-BE-13 : 개발 공통 코드 정책

**페이지 ID**: 2107244877  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244877/MNRP-BE-13  
**최종 수정**: 2025-08-13T09:59:33.741Z  
**작성자**: 최두영  
**경로**: MNRP-BE-13 : 개발 공통 코드 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.10 | 초안 작성 |
|  | 2025.07.14 | 국제화 및 보안 고려사항 추가 |
|  | 2025.07.23 | common\_code 항목에서  team\_code 관련 내용 삭제 |
|  | 2025.08.01 | 팀 단위를 서비스단위로 변경 |

none

# 1. 개요

공통코드는 시스템 전반에서 반복적으로 사용되는 코드 값을 일관성 있고 유연하게 관리하기 위한 핵심 구성요소입니다.
본 문서는 여러 레포를 통합하여 하나의 시스템으로 공통코드를 일원화하는 과정에서, 코드 정의, 테이블 구조, Enum 병행 전략, API 구성 등 실질적인 관리 방식을 제안합니다.

---

# 2. 목적

- **레거시 레포 통합에 따른 코드 일원화**
- **서비스 도메인 간 중복 제거 및 공통 규칙 수립**
- **운영 중 코드 변경/추가에 유연하게 대응**
- **정적 타입 안정성과 동적 관리의 균형 확보**
- **모든 시스템(UI/API/배치)에서 일관된 코드 사용**

---

# 3. 구조 설계 – DB 기반 공통코드 관리

| **서비스 도메인** | Language | **비고** |
| --- | --- | --- |
| agent | go |  |
| collector | go |  |
| broker | go |  |
| finops | Java |  |
| aws | Java |  |
| vmware | Java |  |

## 핵심 테이블 구성

##### `common_code_group` (코드 그룹 정의)

| 컬럼명 | 타입 | 설명 |
| --- | --- | --- |
| `group_id` | VARCHAR | 코드 그룹 ID (예: `SERVICE`, `STATUS`) |
| `group_name` | VARCHAR | 그룹명 (예: 서비스도메인, 상태) |
| `description` | TEXT | 그룹 설명 |
| `use_yn` | CHAR(1) | 사용 여부 (`Y`, `N`) |
| `created_at` | DATETIME | 생성일 |
| `updated_at` | DATETIME | 수정일 |

---

##### `common_code` (세부 코드 항목)

| 컬럼명 | 타입 | 설명 |
| --- | --- | --- |
| `code_id` | BIGINT | 코드 항목 ID (PK) |
| `group_id` | VARCHAR | 그룹 ID (FK) |
| `code_value` | VARCHAR | 실제 코드 값 (ex: `DEV`, `PENDING`) |
| `code_label` | VARCHAR | 사용자 출력용 명칭 |
| `sort_order` | INT | 정렬 순서 |
| `use_yn` | CHAR(1) | 사용 여부 |
| `description` | TEXT | 설명 |
| `domain_code` | VARCHAR | (선택) 서비스 도메인 구분값 |
| `created_at` | DATETIME | 생성일 |
| `updated_at` | DATETIME | 수정일 |

---

# 4. 활용 예시

## 그룹 예시 (`common_code_group`)

| group\_id | group\_name | use\_yn |
| --- | --- | --- |
| DOMAIN | 도메인 (서비스 도메인 참고) | Y |
| POSITION | 직급 | Y |
| STATUS | 계정 상태 | Y |

## 코드 항목 예시 (`common_code`)

| **서비스 도메인** | Language | **비고** |
| --- | --- | --- |
| agent | go |  |
| collector | go |  |
| broker | go |  |
| finops | Java |  |
| aws | Java |  |
| vmware | Java |  |

| group\_id | code\_value | code\_label |
| --- | --- | --- |
| DOMAIN | COLLECTOR | 수집 |
| DOMAIN | FINOPS | 비용 |
| POSITION | LEAD | 팀 리더 |
| STATUS | ACTIVE | 활성 |

---

# 5. 공통코드 API 구성

## REST API 예시

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| `GET` | `/common-code/{groupId}` | 그룹별 코드 조회 |
| `GET` | `/common-code/{groupId}?domainCode=HYBE` | 서비스/모듈 단위별 코드 조회 |
| `POST` | `/common-code` | 코드 등록 (관리자) |
| `PUT` | `/common-code/{codeId}` | 코드 수정 (관리자) |

→ 모든 서비스 도메인이 이 API를 통해 공통코드를 조회

# 6. 운영 정책 및 확장 전략

- `service_code, module_code` 등을 통해 서비스/모듈 단위 코드 관리 병행
- 관리자 UI를 통해 코드 등록/수정/비활성화 가능
- 코드 변경 시 API 캐시 무효화 적용
- 코드 변경 이력을 위한 `common_code_history` 도입 가능

---

# 7. 공통코드 테이블 DDL (Maria DB 기준)

```sql
-- 코드 그룹 테이블
CREATE TABLE common_code_group (
  group_id     VARCHAR(50)  NOT NULL PRIMARY KEY,
  group_name   VARCHAR(100) NOT NULL,
  description  TEXT,
  use_yn       CHAR(1)      DEFAULT 'Y',
  created_at   DATETIME     DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 코드 항목 테이블
CREATE TABLE common_code (
  code_id      BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
  group_id     VARCHAR(50)  NOT NULL,
  code_value   VARCHAR(50)  NOT NULL,
  locale_code  VARCHAR(50)  NOT NULL, /* 국제화 로케일 코드 */
  code_label   VARCHAR(100) NOT NULL,
  sort_order   INT          DEFAULT 0,
  use_yn       CHAR(1)      DEFAULT 'Y',
  description  TEXT,
  service_code    VARCHAR(50),
  created_at   DATETIME     DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_common_code_group FOREIGN KEY (group_id)
    REFERENCES common_code_group(group_id)
);
```

# 8. 국제화 및 보안 고려사항

공통 코드의 다국어 지원을 위해 각 데이터 베이스 locale 따라 18n 메시지 키를 포함시켜
프론트엔드 및 백엔드에서 사용자 언어에 따라 적절한 라벨을 출력할 수 있도록 한다.

또한, 시스템 내부 상태 코드 또는 민감한 enum 값이 외부에 노출되지 않도록
다음과 같은 보안 필터링 전략을 적용할 수 있다:

- 외부에는 enum name/code가 아닌 가공된 label만 전달
- Swagger 문서에서 불필요한 코드 항목은 숨김 처리
- 외부 요청으로 받은 code 값은 strict validation 적용

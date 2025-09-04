# MNRP-BE-2 : 개발 명명 규칙 정책

**페이지 ID**: 2107244604  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244604/MNRP-BE-2  
**최종 수정**: 2025-08-13T10:05:13.696Z  
**작성자**: 최두영  
**경로**: MNRP-BE-2 : 개발 명명 규칙 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.08 | 초안 작성 |
|  | 2025.07.14 | 표준 단어 사전 연계 내용 추가,  어플리케이션 설정 및 운영 환경 내용 추가 |
|  | 2025.07.23 | 개발 데이터 사전 소문자로 수정 |
|  | 2025.08.01 | 4. 표준 단어 사전 연계 표에 없는 예외사항에 대비한 일관적인 기준 명시 |

none

# 1. 개요

## 1.1 목적

본 명명 규칙 정의서는 프로젝트 개발 시 클래스, 메서드, 변수, 상수, 패키지 등 코드 구성 요소의 이름을 일관성 있게 정의하여 코드 가독성 및 유지보수성을 향상시키고, 협업 과정에서의 혼선을 방지하기 위함입니다.

---

## 1.2 적용 대상

- 프로젝트 전반의 코드 구성 요소 (클래스, 인터페이스, 메서드, 변수, 상수, 패키지, 레코드, YML 등)
- 표준 데이터 용어 및 단어
- DB 객체 및 필드명
- API 명세 및 응답 필드

---

# 2. 명명 대상 및 표기 규칙

| **대상** | **표기법** | **예시** |
| --- | --- | --- |
| 패키지 이름 | 케밥 표기법 | `user-management`, `order-util` |
| 클래스 이름 | 파스칼 표기법 | `UserService`, `OrderManager` |
| 인터페이스 이름 | 파스칼 표기법 | `PaymentUseCase` |
| Enum 클래스 | 파스칼 표기법 | `UserType` |
| Enum 값 | 대문자 스네이크 표기법 | `ADMIN`, `USER` |
| 레코드 | 파스칼 표기법 | `ProviderCommand` |
| 메서드 | 카멜 표기법 | `calculateAmount()` |
| 변수 | 카멜 표기법 | `totalAmount`, `userId` |
| 상수 | 대문자 스네이크 표기법 | `MAX_RETRY_COUNT`, `API_KEY` |
| YML 키 | 케밥 표기법 | `server-port`, `spring-profiles` |
| DB 테이블명 | 스네이크 소문자 | `user_info`, `order_detail` |
| DB 컬럼명 | 스네이크 소문자 | `user_id`, `created_at` |
| API URI 경로 | 케밥 표기법 | `/user-info/{id}` |

---

# 3. 명명 구성 원칙

## 3.1 일관성 유지

- 모든 팀원은 동일한 명명 규칙을 따르며, 신규 객체나 API 설계 시 반드시 본 규칙을 참조해야 함.
- 기존 코드 리팩토링 시에도 일관된 명명 체계를 따름.

## 3.2 축약어 및 약어 사용

- 약어는 통용되는 축약어만 허용 (예: `qty`, `amt`, `addr`)
- 명확성을 해치지 않는 한도 내에서 약어 사용을 허용

## 3.3 동음이의어 및 유사 용어 관리

- 같은 의미의 용어는 하나로 통일 (예: `member` vs `user` → `user`로 통일)
- 혼용 방지를 위해 금칙어 목록 관리

## 3.4 DB 및 API 명명 원칙

- DB 테이블 및 컬럼은 모두 소문자 스네이크 표기법 사용
- API 응답 필드는 JSON 키와 동일하게 소문자 스네이크 표기법 사용 (`user_id`, `order_status`)

---

# 4. 표준 단어 사전 연계

본 명명 규칙은 표준 데이터 단어 정의서 및 표준 데이터 용어 정의서의 구성 요소를 기반으로 작성됩니다. 다음과 같은 표준 항목과 관리 방안을 연계하여 각 명칭을 구성하고, 명명 일관성과 운영 효율성을 확보합니다.

| **항목** | **영문 표기** | **영문 약어** | **설명** |
| --- | --- | --- | --- |
| 회원 | Member | MEM | 시스템 사용자 |
| 주문 | Order | ORD | 제품 구매 요청 |
| 금액 | Amount | AMT | 수치 정보 |
| 일자 | Date | DT | 날짜 정보 |

**표준 단어 관리 (FE, BE 공통)**: 표준 단어 사전은 프론트엔드(Front-End), 백엔드(Back-End)에서 공통으로 활용되며, **엑셀 기반으로 단일 관리**하는 것을 원칙으로 하되, 협업성과 확장성을 고려

**표준 관리 범위**:

- **개발 표준 용어 사전**: 개발 중 사용되는 모든 용어(예: API 응답 필드명, DB 객체명, 클래스 및 메서드명, 변수명 등)에 대한 표준화된 정의를 관리합니다. 이 사전은 표준 데이터 단어 정의서 및 표준 데이터 용어 정의서와 연계하여 작성되며, 코드, API, 데이터베이스 전반에 일관되게 적용됩니다.

**※예외 사항 처리 기준 :**

1. **표준 단어 사전에 없는 신규 용어 발생 시:**

   - 의미 단위를 기준으로 영문 단어를 분리합니다.
   - 가능한 경우 **앞글자 조합 약어**를 사용합니다.

     - 예) `Super Uber Deeper` → `SUD`
   - 중복·혼동 가능성이 있을 경우 영문 단어 전체를 사용합니다. (가독성 우선)
2. **유사한 용어가 복수 존재할 경우:**

   - 기존에 정의된 용어와 가장 의미가 가까운 단어를 선택하여 **통일**합니다.
   - 의미가 겹치면 데이터 관리자/개발 리더 승인 후 하나로 통일합니다.
3. **표준 축약어가 없는 경우:**

   - 도메인/시스템에서 널리 쓰이는 축약어를 조사하여 채택합니다.
   - 약어 생성 시 **2~4자 이내**로 축약하고 의미를 명확히 기술합니다.

|  |  |  |  |
| --- | --- | --- | --- |
| 표준단어명 | 영문약어 | 영문 명 | 설명 |
| 0 | zero | ZERO | 숫자 0 |
| 0세 | age0 | ZERO YEARS OLD | 0세 |
| 0시 | hr0 | HOUR 0 | 0시 |
| 1 | one | ONE | 숫자 1 |
| 10 | ten | TEN | 아라비아 숫자로는 '10', 로마 숫자로는 'X'으로 씀 |
| 1000만원 | mlw10 | 10 MILION WON | 1000만원 |
| 1000만원권 | mlw10b | 10 MILION WON BILL | 1000만원권 |
| 100만원 | mlw1 | 1 MILION WON | 100만원 |
| 100만원권 | mlw1b | 1 MILION WON BILL | 100만원권 |
| 100퍼센트 | pct100 | 100 PERCENTAGE | 100퍼센트 |
| 10개월 | mm10 | 10 MONTH | 월수가 10개임을 의미. 월의 COUNT를 말함. |
| 10년 | yy10 | 10 YEAR | 10년 |
| 10단계 | stg10 | STAGE 10 | 10단계 |
| 10대 | gn10 | GENERATION 10 | 10대 |
| 10등 | rnk10 | RANK 10TH | 10등 |
| 10만원 | ttw10 | 10 TEN THOUSAND WON | 10만원 |
| 10만원권 | ttw10b | 10 TEN THOUSAND WON BILL | 10만원권 |
| 10번홀 | hole10 | HOLE 10 | 10번홀 |
| 10세 | age10 | TEN YEARS OLD | 10세 |
| 10시 | hr10 | HOUR 10 | 10시 |
| 10월 | oct | OCTOBER | 10월 |
| 10일 | dd10 | DAY 10 | 10일 |

- **개발 데이터 사전**: 도메인별 데이터 항목 정의 및 명세 관리.

| 구분 | 한글명 | 영문명 | 데이터타입 | 비고 |
| --- | --- | --- | --- | --- |
| 계정 | GPKI\_DN | gpki\_dn | VARCHAR(500) | |
| 계정 | SALT | salt | VARCHAR(16) | |
| 계정 | SSO\_키 | sso\_key | CHAR(36) |  |
| 계정 | 법인등록번호 | jur\_reg\_no | VARCHAR(12) | |
| 계정 | 비밀번호 | pw | VARCHAR(50) | |
| 계정 | 비밀번호\_암호화 | pw\_enc | VARCHAR(300) | |
| 계정 | 사업자등록번호 | biz\_reg\_no | VARCHAR(12) | |
| 계정 | 생년월일 | birthday | VARCHAR(8) | |
| 계정 | 생년월일\_암호화 | birthday\_enc | VARCHAR(256) | |
| 계정 | 아이디 | id | VARCHAR(20) | |
| 계정 | 아이디\_이메일 | id\_email | VARCHAR(50) | |
| 계정 | 이름 | nm | VARCHAR(100) | |
| 계정 | 이름\_암호화 | name\_enc | VARCHAR(256) | |
| 계정 | 이메일 | email | VARCHAR(100) | |
| 계정 | 이메일\_암호화 | email\_enc | VARCHAR(256) | |
| 계정 | 인증번호 | auth\_num | VARCHAR(8) | |
| 계정 | 전화번호 | tel | VARCHAR(30) | |
| 계정 | 전화번호\_암호화 | tel\_enc | VARCHAR(256) | |
| 코드 | 그룹 ID | id | VARCHAR(20) | |
| 코드 | 코드 ID | id | VARCHAR(20) | |
| 코드 | 코드명 | cd\_nm | VARCHAR(100) | |
| 코드 | 납장 | c\_date | CHAR(18) |  |

---

# 5. 관리 및 운영 방안

## 5.1 용어 및 명칭 등록 프로세스

- 신규 명칭 도입 시 표준 용어 사전 및 명명 규칙에 따라 작성
- 데이터 관리자 및 개발 리더 승인 후 적용

## 5.2 변경 관리

- 명명 규칙 변경 시 변경 이력 관리
- 레거시 시스템 호환성을 고려한 단계적 적용

## 5.3 교육 및 문서화

- 신규 입사자 대상 가이드라인 교육
- 규칙 변경 시 전사 공지 및 문서 업데이트

---

# 6. 참고 문서

- [표준 데이터 단어 정의서 (MCA-MSO-C005-202501-002)](https://okekr-my.sharepoint.com/:w:/g/personal/dy_choi_okekr_onmicrosoft_com/EXRyfMH7KoREtVqDiOqe1UsB24raQzlMzfqGJVktn0E1XA?e=aJfQgB)
- [표준 데이터 용어 정의서 (MCA-MSO-C005-202501-001)](https://okekr-my.sharepoint.com/:w:/g/personal/dy_choi_okekr_onmicrosoft_com/Eb2wPpWuFN5HtPFl_0xfxqcBIzBDVYyglpYph_nehp-nDA?e=5pdrxa)
- [개발표준정의서 (MCA-MSO-C001-202501-001)](https://okekr-my.sharepoint.com/:w:/g/personal/dy_choi_okekr_onmicrosoft_com/ERw0pmfcFQZIn7FkpWGpgrEB7mzr2QJbe_mINa0-7eYC_w?e=2SykKL)
- ISO/IEC 11179: 메타데이터 표준

---

# 7. 예시

- `회원가입일자`: `UserJoinDate` → `USER_JOIN_DT`
- `총결제금액`: `TotalPaymentAmount` → `TOT_PAY_AMT`

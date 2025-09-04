# MNRP-GO-2: 개발 명명 규칙 정의

**페이지 ID**: 2107310130  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310130/MNRP-GO-2  
**최종 수정**: 2025-08-13T09:45:06.619Z  
**작성자**: 최두영  
**경로**: MNRP-GO-2: 개발 명명 규칙 정의

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.21 | 초안 작성 |
|  | 2025.07.29 | 상수 표현법 변경 |
|  | 2025.08.05 | 내용 정리 |

none

## 1. 개요

### 1.1 목적

본 명명 규칙 정의서는 Go 언어 프로젝트 개발 시시 패키지, 구조체, 인터페이스, 메서드, 변수 등의 명명 규칙을 표준화하여, 코드의 가독성과 유지보수성을 향상시키고 팀 내 협업의 일관성을 확보합니다.

---

### 1.2 적용 대상

- Go 언어 코드 전반
- 표준 데이터 용어 및 단어
- DB 객체 및 필드명
- API 명세 및 응답 필드
- YML 설정 키

---

## 2. 명명 대상 및 표기 규칙

| 대상 | 표기법 | 예시 | 비고 |
| --- | --- | --- | --- |
| 패키지 이름 | 소문자 한 단어 | controller, service, repo | 패키지 명은 반드시 한 단어 사용 |
| 인터페이스 | 접두사 + 파스칼 + MFC 표기법 | `IAws`, `IUser` | 접두사 `I` 사용 |
| 핸들러 구조체 | 접두사 + 파스칼 + MFC 표기법 | `HAws`, `HUser` | 접두사 `H` 사용 |
| VO 구조체 | 접두사 + 파스칼 + MFC 표기법 | `VAwsVpc`, `VUserInfo` | `vo/` 디렉터리 하위에 배치 |
| 메서드 이름 | 카멜 표기법 | `createVpc()`, `calculateTotal()` | Export 시 대문자로 시작 |
| 변수 이름 | 카멜 표기법 | `totalAmount`, `userID` |  |
| 상수 | MixedCaps | `MaxPacketSize`, `ApiKey` | `const` 블록 내 사용 |
| YML 키 | 케밥 표기법 | `server-port`, `auth-token` | 환경 설정 파일에서 사용 |
| DB 테이블 이름 | 스네이크 소문자 | `user_info`, `order_detail` | 모두 소문자 |
| DB 컬럼 이름 | 스네이크 소문자 | `user_id`, `created_at` | 모두 소문자 |
| API URI 경로 | 케밥 표기법 | `/user-info/{id}` | RESTful URI에 적용 |

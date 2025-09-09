# MNRP-BE-11 : API Endpoint  표준 정책

**페이지 ID**: 2107244843  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244843/MNRP-BE-11+API+Endpoint  
**최종 수정**: 2025-08-13T10:05:18.901Z  
**작성자**: 최두영  
**경로**: MNRP-BE-11 : API Endpoint  표준 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.08 | 초안 작성 |

none

---

# 1. 문서 목적 및 적용 범위

본 문서는 CMP 개발실의 개발자 대상으로 작성되었으며, API Endpoint 관련 요구사항을 충족하기 위한 가이드라인을 제공하며, 문서에서 다루는 내용은 다음과 같습니다.

# 2. 기본 원칙

- **RESTful 원칙 준수:** 자원(Resource) 중심의 설계, Stateless, 균일한 인터페이스 등의 RESTful 아키텍처 원칙을 따릅니다.
- **직관성과 가독성:** Endpoint는 자원과 수행할 작업을 명확하게 나타내어 직관적으로 이해할 수 있도록 합니다.
- **일관성:** 동일한 개념이나 유사한 자원에 대해서는 일관된 명명 규칙과 구조를 유지합니다.
- **하위 호환성:** 기존 Endpoint를 변경할 때는 하위 호환성을 고려하며, 불가피한 변경 시에는 명확한 버전 관리 전략을 따릅니다.

# 3. Endpoint 구조

API Endpoint의 URL은 다음과 같은 구조를 따르는 것을 권장합니다.
```
/{version}/{management\_service\_domain}/{work\_service\_domain}/{resource\_id}/{sub\_resource\_name}/{sub\_resource\_id}
```

- `{version}`**:** API 버전 (필수). `v1`, `v2`와 같이 명확하게 버전을 명시하여 API 변경에 대한 유연성을 확보합니다. 예: `/v1`, `/v2`
- `{management_service_domain}`**:** 언어별 서비스 도메인을 정의한다. 예 `/v1/agent`, `/v2/collector`

| **서비스 도메인** | Language | **비고** |
| --- | --- | --- |
| agent | go |  |
| collector | go |  |
| broker | go |  |
| finops | Java |  |
| aws | Java |  |
| vmware | Java |  |

- `{work_service_domain}`**:** 언어별 서비스 도메인을 정의한다. 예 `/v1/inventory/finops`, `/v1/finops/notification`
- `{resource_id}`**:** 특정 자원을 식별하는 ID (선택 사항). 자원의 고유 식별자를 나타냅니다. 예: `/v1/finops/users/123`.
- `{sub_resource_name}`**:** 하위 자원의 이름 (선택 사항). 복수형 명사를 사용합니다. 예: `/v1/finops/users/123/orders`.
- `{sub_resource_id}`**:** 특정 하위 자원을 식별하는 ID (선택 사항). 예: `/v1/finops/users/123/orders/456`.

- 모든 사용자 목록 조회: `/v1/finops/users`
- 특정 사용자 조회: `/v1/finops/users/{user_id}`
- 특정 사용자의 모든 주문 조회: `/v1/finops/users/{user_id}/orders`
- 특정 사용자의 특정 주문 조회: `/v1/finops/users/{user_id}/orders/{order_id}`

### 3. 명명 규칙

- **소문자 사용:** 모든 Endpoint 경로는 소문자를 사용합니다.
- **하이픈(**`-`**) 사용:** 단어 구분은 하이픈(`-`)을 사용합니다. 언더스코어(`_`)는 사용하지 않습니다.

  - **권장:** `/user-profiles`
  - **비권장:** `/user_profiles`
- **복수형 명사 사용:** 자원의 이름은 항상 복수형 명사를 사용합니다. 이는 컬렉션을 나타내기 위함입니다.

  - **권장:** `/products`, `/orders`
  - **비권장:** `/product`, `/order`
- **동사 사용 지양:** Endpoint 경로에 CRUD(Create, Read, Update, Delete) 작업을 나타내는 동사를 직접 사용하지 않습니다. HTTP 메서드를 통해 작업의 의미를 전달합니다.

  - **권장:** `GET /users` (사용자 목록 조회)
  - **비권장:** `GET /getUsers`, `POST /createUser`

### 4. HTTP 메소드 표준

|  |  |  |  |
| --- | --- | --- | --- |
| HTTP 메서드 | 작업 (의미) | 설명 | 예시 Endpoint |
| GET | 조회 (Read) | 자원을 조회합니다. 데이터 변경이 없습니다. | GET /v1/users (모든 사용자 조회)<br>GET /v1/users/{user\_id} (특정 사용자 조회) |
| POST | 생성 (Create) | 새로운 자원을 생성합니다. | POST /v1/users (새로운 사용자 생성) |
| PUT | 전체 업데이트 (Update/Replace) | 자원을 전체적으로 업데이트하거나, 없으면 생성합니다. | PUT /v1/users/{user\_id} (특정 사용자 정보 전체 업데이트) |
| PATCH | 부분 업데이트 (Partial Update) | 자원의 일부를 업데이트합니다. | PATCH /v1/users/{user\_id} (특정 사용자 정보 부분 업데이트) |
| DELETE | 삭제 (Delete) | 자원을 삭제합니다. | DELETE /v1/users/{user\_id} (특정 사용자 삭제) |
|  |  |  |  |

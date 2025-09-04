# MNRP-BE-10 : API Gateway 라우팅 표준 정책

**페이지 ID**: 2107244821  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244821/MNRP-BE-10+API+Gateway  
**최종 수정**: 2025-08-13T09:39:14.047Z  
**작성자**: 최두영  
**경로**: MNRP-BE-10 : API Gateway 라우팅 표준 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.08 | 초안 작성 |

none

---

# 1. 문서 목적 및 적용 범위

본 문서는 CMP 개발실의 개발자 대상으로 작성되었으며, API Gateway 라우팅 Endpoint 관련 요구사항을 충족하기 위한 가이드라인을 제공하며, 문서에서 다루는 내용은 다음과 같습니다.

# 2. 라우팅 엔드포인트 명명 규칙 (일반 원칙)

API Gateway 엔드포인트는 클라이언트가 직접 호출하는 지점이므로, 명확하고 일관성 있는 명명 규칙이 필수적입니다.

- **RESTful 원칙 준수:** 자원(Resource) 중심의 명명과 HTTP 메서드(GET, POST, PUT, DELETE 등)를 통한 행위 표현을 권장합니다.
- **소문자 사용:** 모든 엔드포인트 경로는 소문자로 작성합니다.
- **하이픈 (**`-`**) 사용:** 단어 구분은 하이픈을 사용합니다. (예: `/user-profile`, `/order-history`)
- **명확하고 간결하게:** 엔드포인트의 목적을 명확히 나타내면서 너무 길어지지 않도록 합니다.
- **복수형 사용:** 컬렉션(여러 개)의 자원을 나타낼 때는 복수형 명사를 사용합니다. (예: `/users`, `/products`, `/orders`)
- **단수형 사용:** 특정 단일 자원을 나타낼 때는 단수형 명사를 사용하고 Path Parameter를 활용합니다. (예: `/users/{id}`, `/products/{productId}`)

# 3. API Gateway 버전 관리 (Versioning) 규칙

- API Gateway 인증, 인가에 대한 스펙을 “**URL Path Versioning (경로 기반 버전)“으로 관리한다.**

**형식:** `/maestro/admin`, `/maestro/user`

- API Gateway의 업무도메인에 대한 Proxy는 Routing Path 기반으로 관리한다.

# 4. API Gateway Endpoint 규칙

- API Gateway Endpoint 구성 규칙 : /메인 업무도메인/서브 업무도메인 1/서브 업무도메인 2
- API Gateway Endpoint Method : GET, POST, PUT, DELETE
- API Gateway Endpoint 대상

|  |  |  |
| --- | --- | --- |
| 내부 업무 | 서버 | 서버 경로 |
| AWS | aws-user | /finale/user/aws/api |
| AWS | aws-admin | /finale/admin/aws/api |
| Cisco | cmp-data-aci-api | /aci/ |
| CMP | admin-finops | /maestro/finops/admin/api |
| CMP | admin-common | /maestro/admin |
| CMP | user-common | /maestro/user |
| CMP | cmp-data-common-api | /common/ |
| CMP | notification-service | /maestro/notification |
| Doublebass | user-vsphere | /vmware/user |
| Doublebass | user-nsx | /vmware/user |
| Doublebass | job-producer | /job-producer |
| Doublebass | admin-vsphere | /vmware/admin |
| Doublebass | admin-nsx | /vmware/admin |
| NCP | ncp-user | /finale/user/ncp/api |
| NCP | ncp-admin | /finale/admin/ncp/api |
| 인증 | gateway | /v1/authentication |
| 인가 | gateway | /v1/authorization |

# 4. API Gateway Endpoint 관리

- API Gateway Endpoint 관리 대장을 사용하여 CMP 버전별로 관리

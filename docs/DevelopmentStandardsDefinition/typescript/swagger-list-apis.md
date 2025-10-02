# 목록 조회 API

**설명**: 데이터 목록을 조회하는 API들
**총 API 수**: 129개

## 서버 환경

| 환경 | URL | 설명 |
|------|-----|------|
| DEV-admin | `https://dev.admin.okestro.cloud/v1/maestro/admin` | DEV-admin |
| STG-admin | `https://maestro-admin.okestro.cloud/v1/maestro/admin` | STG-admin |
| DEV-user | `https://dev.portal.okestro.cloud/v1/maestro/admin` | DEV-user |
| STG-user | `https://maestro-user.okestro.cloud/v1/maestro/admin` | STG-user |
| LOCAL | `http://localhost:8080/v1/maestro/admin` | LOCAL |

## API 목록

### Management / Service-Desk-Template / Template

#### GET /service-desk-templates
**요약**: svd-서비스-템플릿 목록 조회
**Operation ID**: `findByFilter_7`

**설명**: svd-서비스-템플릿에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| categoryIdList | query | array | 아니오 |  |
| platformIdList | query | array | 아니오 |  |
| catalogResourceTypeCd | query | string | 아니오 |  |
| name | query | string | 아니오 |  |
| description | query | string | 아니오 |  |
| status | query | integer | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 조회 성공 | */*: `ResponseListServiceDeskTemplate` |
| 204 | 해당 필터에 대한 서비스-템플릿 없음 | */*: `ResponseListServiceDeskTemplate` |

---

#### GET /service-desk-templates/service-catalogs
**요약**: svd-서비스-템플릿 워크스페이스 그룹별 조회
**Operation ID**: `findByWorkspaceGroup`

**설명**: svd-서비스-템플릿 워크스페이스 그룹별 목록 조회에 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| orgId | query | string | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 워크스페이스 그룹별 조회 성공 | */*: `ResponseListServiceDeskCatalogResponse` |
| 204 | 해당 필터에 대한 서비스-템플릿 없음 | */*: `ResponseListServiceDeskCatalogResponse` |

---

#### GET /service-desk-templates/name-check
**요약**: svd-서비스-템플릿 이름 중복조회
**Operation ID**: `existByName`

**설명**: svd-서비스-템플릿 이름 중복조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceTemplateId | query | string | 아니오 |  |
| name | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 이름 중복조회 성공 | */*: `ResponseBoolean` |
| 204 | 해당 svd-서비스-템플릿 없음 | */*: `ResponseBoolean` |

---

### Management / Service-Catalog / Request-Of-Service

#### GET /service-approver/service-type-approver
**요약**: 서비스 타입 결재자 조회 API
**Operation ID**: `findApproversByServiceTypeId`

**설명**: 특정 서비스 타입에 매핑된 결재자 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceTypeId | query | string | 예 |  |
| orgId | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListServiceTypeApproverResponse` |

---

#### GET /service-objects/requests/logs
**요약**: 서비스 신청 로그 조회 API
**Operation ID**: `findServiceRequestLogs`

**설명**: 서비스 신청 로그 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| srStatuses | query | array | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 로그 목록 조회 성공 | */*: `ResponseListServiceRequestLog` |
| 204 | 서비스 신청 로그 없음 | */*: `ResponseListServiceRequestLog` |

---

#### GET /service-objects/requests/types
**요약**: 서비스-카탈로그 카테고리 목록 조회 API
**Operation ID**: `findRequestOfServiceCategories`

**설명**: 서비스 요청 타입의 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| status | query | integer | 아니오 |  |
| name | query | string | 아니오 |  |
| categoryId | query | string | 아니오 |  |
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-요청 타입 목록 조회 성공 | */*: `ResponseListReadRequestOfServiceTypeListResponse` |
| 204 | 서비스-요청 타입 없음 | */*: `ResponseListReadRequestOfServiceTypeListResponse` |

---

#### GET /service-objects/requests/types/detail
**요약**: 서비스-카탈로그 카테고리 상세 조회 API
**Operation ID**: `findRequestOfServiceCategoryDetail`

**설명**: 서비스 요청 타입의 상세 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| typeId | query | string | 예 |  |
| name | query | string | 아니오 |  |
| categoryId | query | string | 아니오 |  |
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-요청 타입 상세 조회 성공 | */*: `ResponseListReadRequestOfServiceTypeDetailResponse` |
| 204 | 서비스-요청 타입 없음 | */*: `ResponseListReadRequestOfServiceTypeDetailResponse` |

---

#### GET /service-objects/requests/categories
**요약**: 서비스-카탈로그 카테고리 목록 조회 API#white-api
**Operation ID**: `findRequestOfServiceCategories_1`

**설명**: 서비스 요청 타입의 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-요청 타입 목록 조회 성공 | */*: `ResponseListReadRequestOfServiceCategoryResponse` |
| 204 | 서비스-요청 타입 없음 | */*: `ResponseListReadRequestOfServiceCategoryResponse` |

---

### Management / Service-Catalog / Object

#### GET /service-approver/service-object-approver
**요약**: 서비스 오브젝트 결재자 조회 API
**Operation ID**: `findApproversByServiceObjectId`

**설명**: 특정 서비스 오브젝트에 매핑된 결재자 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceObjectId | query | string | 예 |  |
| orgId | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListServiceObjectApproverResponse` |

---

#### GET /service-objects
**요약**: 서비스-오브젝트 조회
**Operation ID**: `findByFilter_5`

**설명**: 서비스-오브젝트 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 |  |
| statuses | query | array | 아니오 |  |
| platforms | query | array | 아니오 |  |
| tags | query | array | 아니오 |  |
| category | query | string | 아니오 |  |
| serviceCatalog | query | string | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseListServiceObject` |
| 204 | 해당 필터에 대한 결과 없음 | */*: `ResponseListServiceObject` |

---

### Provider / Provider Navigator

#### GET /provider-navigator
**요약**: userId로 providerNavigator 조회#white-api
**Operation ID**: `getProviderNavigatorByUserId`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | gw에서 자동으로 넣어줌 api 끼리 통신에서는 직접 넣어줘야됩니다. |
| globalMenuId | query | string | 예 | globalMenuId |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | userId로 platform , solution 별 provider , providerSub 선택값 제공 | */*: `Response` |

---

#### GET /provider-navigator/bookmark
**Operation ID**: `getProviderNavigatorBookmarkByUserId`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| globalMenuId | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `object` |

---

#### GET /provider-navigator/validate
**요약**: userId, platformId, solutionId, providerId로 유효성 체크 
**Operation ID**: `validateProviderNavigator`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | gw에서 자동으로 넣어줌 api 끼리 통신에서는 직접 넣어줘야됩니다. |
| globalMenuId | query | string | 예 |  |
| providerId | query | string | 예 | 유효성 체크 할 providerId. |
| platformId | query | string | 아니오 | 유효성 체크 할 platformId |
| solutionId | query | string | 아니오 | 유효성 체크 할 solutionId |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 중복 없음 | */*: `Response` |

---

### Management / Org-Resource / Workspace

#### GET /workspaces
**요약**: 워크스페이스 조회
**Operation ID**: `findByFilter`

**설명**: 워크스페이스에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| orgId | query | string | 아니오 | 조회할 워크스페이스의 조직 id(쿼리 파라미터입니다) |
| folderId | query | string | 아니오 | 조회할 워크스페이스의 폴더 id(쿼리 파라미터입니다) |
| workspaceName | query | string | 아니오 | 조회할 워크스페이스의 이름(쿼리 파라미터입니다) |
| providerId | query | string | 아니오 | 조회할 워크스페이스와 연결된 공급자 id(쿼리 파라미터입니다) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 워크스페이스 조회 성공 | */*: `ResponseListWorkspace` |
| 204 | 해당 필터에 대한 워크스페이스 없음 | */*: `ResponseListWorkspace` |

---

#### GET /workspaces/check-exists-workspace-name
**요약**: 워크스페이스 이름 중복 확인
**Operation ID**: `checkExistsWorkspaceNameInOrg`

**설명**: 조직 내 워크스페이스 이름 중복 검사

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| orgId | query | string | 아니오 | 조회할 워크스페이스의 조직 id(쿼리 파라미터입니다) |
| workspaceName | query | string | 아니오 | 조회할 워크스페이스의 이름(쿼리 파라미터입니다) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 중복 아님 | */*: `ResponseWorkspace` |
| 409 | 중복임 | */*: `ResponseWorkspace` |

---

### Management / Workflow

#### GET /workflows
**요약**: 워크플로우 조회
**Operation ID**: `findByFilter_1`

**설명**: 워크플로우 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 | 조회할 워크플로우의 이름 |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseListWorkflow` |
| 204 | 해당 필터에 대한 결과 없음 | */*: `ResponseListWorkflow` |

---

### User / Management

#### GET /user
**요약**: 사용자 검색
**Operation ID**: `getUserBySearch`

**설명**: 이 API는 사용자 목록을 검색하기 위한 엔드포인트입니다.<br/>검색어를 통해 사용자 이름, 이메일 등으로 사용자를 검색할 수 있습니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| search | query | string | 아니오 | 검색어 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용자 검색 성공 | */*: `ResponseListUserResponse` |

---

#### GET /user/check-email
**요약**: 사용자 메일 체크
**Operation ID**: `checkEmail`

**설명**: true / status 200 : 사용할 수 있는 메일  false / status 409 : 이미 사용중인 메일

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| email | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0005 : 사용할 수 있는 이름입니다. | */*: `ResponseBoolean` |
| 409 | MSTR-V1-0006 : 이미 사용중인 이름입니다. | */*: `ResponseBoolean` |

---

#### GET /user/approver
**요약**: 특정 폴더(혹은 조직) / 워크스페이스에서 승인 권한 가진 사용자 검색#white-api
**Operation ID**: `findApproverByFolderOrWorkspace`

**설명**: 폴더와 워크스페이스 둘 다 입력되면 폴더가 우선순위임. 둘중 하나는 입력 되어야 함

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| folderId | query | string | 아니오 |  |
| workspaceId | query | string | 아니오 |  |
| search | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListUserResponse` |

---

### User / Group

#### GET /user/group
**요약**: 그룹 목록 조회
**Operation ID**: `getUserGroups`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupEmail | query | string | 아니오 |  |
| name | query | string | 아니오 |  |
| orgId | query | string | 아니오 |  |
| status | query | string | 아니오 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 성공 | */*: `ResponseListUserGroup` |

---

#### GET /user/group/check-group-email
**요약**: 그룹 생성시 메일 중복 확인
**Operation ID**: `checkGroupEmail`

**설명**: 메일 중복은 모든 조직에서 유효함.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupEmail | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 이름 | */*: `ResponseBoolean` |
| 409 | 이미 존재하는 이름 | */*: `ResponseBoolean` |

---

### Management / Service-Catalog / Tag

#### GET /tags
**요약**: 카테고리 조회
**Operation ID**: `findByFilter_2`

**설명**: 카테고리에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 |  |
| status | query | array | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 카테고리 조회 성공 | */*: `ResponseListTag` |
| 204 | 해당 필터에 대한 카테고리 없음 | */*: `ResponseListTag` |

---

### Management / Service-Preset / Presets

#### GET /service-presets
**요약**: 서비스-프리셋 목록조회
**Operation ID**: `findByFilter_4`

**설명**: 서비스-프리셋에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 |  |
| platformId | query | string | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-프리셋 목록조회 성공 | */*: `ResponseListServicePresetResponse` |
| 204 | 해당 필터에 대한 서비스-템플릿 없음 | */*: `ResponseListServicePresetResponse` |

---

### Management / Service-Catalog / Request-Of-Service-Object

#### GET /service-objects/requests
**요약**: 서비스-카탈로그-요청 조회
**Operation ID**: `findByFilter_6`

**설명**: 서비스-카탈로그-요청에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 | 조회할 서비스-카탈로그-요청의 이름(쿼리 파라미터입니다) |
| serviceObjectId | query | string | 아니오 |  |
| serviceDeskTemplateId | query | string | 아니오 |  |
| requestUserId | query | string | 아니오 |  |
| managerId | query | string | 아니오 |  |
| providerId | query | string | 아니오 |  |
| tenantId | query | string | 아니오 |  |
| content | query | string | 아니오 |  |
| requestTypeId | query | string | 아니오 |  |
| type | query | integer | 아니오 |  |
| statuses | query | array | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그-요청 조회 성공 | */*: `ResponseListRequestOfServiceObject` |
| 204 | 해당 필터에 대한 서비스-카탈로그-요청 없음 | */*: `ResponseListRequestOfServiceObject` |

---

#### GET /service-objects/requests/self
**요약**: 셀프 프로비저닝 기록 조회
**Operation ID**: `findSelfProvisionHistories`

**설명**: 관리자가 직접 실행한 셀프 프로비저닝 기록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListRequestOfServiceObject` |

---

### Management / Service-Catalog / Catalog

#### GET /service-catalogs
**요약**: 서비스-카탈로그 조회
**Operation ID**: `findByFilter_8`

**설명**: 서비스-카탈로그에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 |  |
| statuses | query | array | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 조회 성공 | */*: `ResponseListServiceCatalog` |
| 204 | 해당 필터에 대한 서비스-카탈로그 없음 | */*: `ResponseListServiceCatalog` |

---

#### GET /categories
**요약**: 카테고리 조회#white-api
**Operation ID**: `findByFilter_11`

**설명**: 카테고리 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseListCategory` |
| 204 | 해당 필터에 대한 결과 없음 | */*: `ResponseListCategory` |

---

### Policy / Role

#### GET /roles
**요약**: 역할 조회
**Operation ID**: `findByFilter_9`

**설명**: 역할에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 | %25value%25 형태로 보내면 포함되는 이름 검색 가능. |
| categoryId | query | string | 아니오 |  |
| roleTypeId | query | string | 아니오 |  |
| status | query | integer | 아니오 |  |
| selector | query | string | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 조회 성공 | */*: `ResponseListRole` |
| 204 | 해당 필터에 대한 역할 없음 | */*: `ResponseListRole` |

---

#### GET /roles/types
**요약**: 역할 타입 조회 API (카테고리 포함)
**Operation ID**: `getRoleTypes`

**설명**: 역할 타입에 대한 검색

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 타입 조회 성공 | */*: `ResponseListRoleType` |
| 204 | 역할 타입 없음 | */*: `ResponseListRoleType` |

---

#### GET /roles/type/user/category
**요약**: 유저 역할 타입과 조직에 배포된 역할 조회 API
**Operation ID**: `getUserRoleTypesAndDeployRoles`

**설명**: 유저 역할 타입과 조직에 배포된 해당 타입 역할에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| workspaceId | query | string | 아니오 |  |
| folderId | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseRoleTypeDeployRoleResponse` |
| 204 | 역할 타입 없음 | */*: `ResponseRoleTypeDeployRoleResponse` |

---

#### GET /roles/type/admin/category
**요약**: 관리자 역할 타입과 조직에 배포된 역할 조회 API
**Operation ID**: `getAdminRoleTypesAndDeployRoles`

**설명**: 관리자 역할 타입과 조직에 배포된 해당 타입 역할에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| folderId | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseRoleTypeDeployRoleResponse` |
| 204 | 역할 타입 없음 | */*: `ResponseRoleTypeDeployRoleResponse` |

---

#### GET /roles/deployed
**요약**: 조직 리소스에 배포된 역할 조회
**Operation ID**: `getDeployedRoles`

**설명**: workspace / folder 둘 중 하나의 id만 입력해야함. 둘 다 입력할 경우 folder만 적용됨. 카테고리 id 미입력시 전체 카테고리 조회. 현재, 배포가 조직 기준으로만 동작하기 때문에, 같은 조직이면 결과는 같음.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| workspaceId | query | string | 아니오 |  |
| folderId | query | string | 아니오 |  |
| categoryId | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 식별자 | */*: `ResponseListDeployedRole` |
| 409 | 이미 존재하는 식별자 | */*: `ResponseListDeployedRole` |

---

#### GET /roles/check-selector
**요약**: 역할 식별자 중복 체크
**Operation ID**: `checkSelector`

**설명**: 역할 식별자 중복 체크

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| selector | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 식별자 | */*: `ResponseBoolean` |
| 409 | 이미 존재하는 식별자 | */*: `ResponseBoolean` |

---

#### GET /roles/check-name
**요약**: 역할 이름 중복 체크
**Operation ID**: `checkName`

**설명**: 역할 이름 중복 체크

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| categoryId | query | string | 예 |  |
| name | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 이름 | */*: `ResponseBoolean` |
| 409 | 이미 존재하는 이름 | */*: `ResponseBoolean` |

---

### Policy / Role-Deploy

#### GET /roles/deploy
**요약**: 역할 배포 목록 조회
**Operation ID**: `findRoleDeploys`

**설명**: 역할 배포 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 목록 조회 성공 | */*: `ResponseListRoleDeploy` |

---

#### GET /roles/deploy/check-name
**요약**: 역할 이름 중복 체크
**Operation ID**: `checkRoleDeployName`

**설명**: 역할 이름 중복 체크

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 이름 | */*: `ResponseBoolean` |
| 409 | 이미 존재하는 이름 | */*: `ResponseBoolean` |

---

### KTC / BOARD-API

#### GET /ppp/api/qna
**요약**: 일대일 문의 목록 조회 API
**Operation ID**: `getRequestBoardList`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| request | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListRequestBoardResponse` |

---

### Management / Platform

#### GET /platforms
**요약**: 플렛폼 조회#white-api
**Operation ID**: `findByFilter_10`

**설명**: 플렛폼에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| solution-name | query | string | 아니오 |  |
| name | query | string | 아니오 | 조회할 플렛폼의 이름(쿼리 파라미터입니다) |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 플렛폼 조회 성공 | */*: `ResponseListPlatform` |
| 204 | 해당 필터에 대한 플렛폼 없음 | */*: `ResponseListPlatform` |

---

### Management / Org-Resource / Org

#### GET /org
**요약**: 조직 이름 중복 조회
**Operation ID**: `findFolderAll_1`

**설명**: 이미 해당 이름의 조직이 존재하는지 확인한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| status | query | integer | 아니오 | 기본적으로 1만 취급함. 추후 상태 및 삭제에 대한 정의가 되고나면 달라질 수 있음. |
| workspaceName | query | string | 아니오 | 조회할 조직의 워크스페이스 이름. 미입력시 공백과 같다. |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |
| name | query | string | 예 | 중복 체크할 이름 |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 이름 중복 조회 완료 |  |

---

#### GET /org/simple
**요약**: 모든 관리자 조직 조회 API #white-api
**Operation ID**: `readAdminOrgAllOnlyIdAndName`

**설명**: 모든 관리자 조직의 ID와 이름을 조회한다.

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 조회 완료 | */*: `ResponseListReadAdminOrgAllResponse` |

---

#### GET /org/find
**요약**: 조직 검색
**Operation ID**: `findOrgListByNameSimilarity`

**설명**: 문자열로, 그 문자열이 '포함'되는 이름을 가진 조직 리스트를 조회.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 예 | 중복 체크할 이름 |
| pageable | query | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 이름 중복 조회 완료 | */*: `ResponseListFolderResponse` |

---

#### GET /directory
**요약**: 디렉토리 리소스 전체 조회 #Internal
**Operation ID**: `findAllDirectoryResources`

**설명**: 조직과, 조직이 가진 모든 폴더들을 조회한다.

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 조회 완료 | */*: `ResponseListDirectoryResource` |

---

### Management / Ip-Pool

#### GET /ip-pool
**요약**: IP Pool 조회
**Operation ID**: `findAllIpPool`

**설명**: IP Pool리스트를 을 조회 한다.

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | IP Pool 조회 성공 | */*: `ResponseListIP Pool` |

---

#### GET /ip-pool/exists
**요약**: IP Pool name 중복체크
**Operation ID**: `checkNameDuplicate`

**설명**: IP Pool name에 대해서 중복체크를 한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | IP Pool 중복체크 성공 | */*: `ResponseBoolean` |

---

### interface-hub-test / admin

#### GET /interface/hub/admin
**요약**: 운영자 전체 목록 #internal
**Operation ID**: `getUserBySearch_1`

**설명**: 운영자 목록 조회 허브 API

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 운영자 전체 조회 성공 | */*: `ResponseListUserResponse` |

---

### Infra / Provider

#### GET /infra
**요약**: 루트 인프라 전체 조회.(default : 하위 포함)
**Operation ID**: `findAll_1`

**설명**: 루트 인프라 조회 API. 파라미터 추가입력에 따라 하위 인프라가 나오지 않게 할 수 있다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| status | query | integer | 아니오 | 조회할 인프라 폴더의 상태. 1 : active / 0 : inactive / -1 : 삭제 |
| option | query | string | 아니오 | 하위 인프라 조회 옵션. no-child : 루프인트라만 전체 조회(status 적용됨). with-child : 자식 포함 조회(하위 자식에 status 포함) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListInfraFolder` |
| 400 | MSTR-V1-0014 : 올바르지 않은 option값 입력. | */*: `ResponseListInfraFolder` |

---

#### GET /infra/provider
**요약**: 모든 공급자 조회
**Operation ID**: `findProviders`

**설명**: 모든 공급자를 조회함. 현재는 private, public만 구분 있음.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | integer | 아니오 | 페이지 번호 |
| size | query | integer | 아니오 |  |
| sort | query | string | 아니오 |  |
| direction | query | string | 아니오 |  |
| isPublic | query | boolean | 아니오 |  |
| status | query | integer | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListProvider` |
| 400 | MSTR-V1-0014 : 존재하지 않는 인프라 폴더 조회 시도 | */*: `ResponseListProvider` |

---

#### GET /infra/tenants
**요약**: 테넌트 목록
**Operation ID**: `getTenantList`

**설명**: 테넌트 목록을 제품 별로 조회한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| platformType | query | string | 예 | 플랫폼 타입 |
| providerId | query | string | 예 | 공급자 아이디 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | COMMON_OK | */*: `ResponseListTenant` |

---

#### GET /infra/provider/with-tenants
**요약**: 하위 테넌트와 공급자 함께 검색
**Operation ID**: `searchProviderByName`

**설명**: 이름이 포함되는 공급자 검색. 타입도 입력해야함. isPublic이 아니라, 타입으로 입력받음.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 아니오 | 공급자 이름, 입력안해도 됨. |
| type | query | string | 아니오 | 공급자 타입. 입력 필수 |
| platformType | query | string | 아니오 | 입력 필수 |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListProviderWithTenantResponse` |
| 400 | MSTR-V1-4000 : name 미삽입 | */*: `ResponseListProviderWithTenantResponse` |

---

#### GET /infra/provider/type
**요약**: 공급자 타입(이름만) 검색(deprecated)
**Operation ID**: `getProviderTypes`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 |  |

---

#### GET /infra/provider/types
**요약**: 공급자 타입 검색
**Operation ID**: `getProviderTypesForDetail`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListProviderTypeForResponse` |

---

#### GET /infra/provider/search
**요약**: 이름으로 공급자 검색
**Operation ID**: `searchProviderByName_1`

**설명**: 이름이 포함되는 공급자 검색. 타입도 입력해야함. isPublic이 아니라, 타입으로 입력받음.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 아니오 | 공급자 이름, 입력안해도 됨. |
| type | query | string | 아니오 | 공급자 타입. 대소문자 상관 없음. 미입력시 모든 공급자 조회 |
| platformType | query | string | 아니오 | 플랫폼 타입(비올라의 쿠버네티스, 오픈시프트를 대응하기 위한 파라미터이므로 전덜하지 않아도 됨. |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 |  |
| 400 | MSTR-V1-4000 : name 미삽입 | */*: `ResponseListProvider` |

---

#### GET /infra/provider/check-name
**요약**: 공급자 이름 중복 체크
**Operation ID**: `checkProviderName`

**설명**: 모든 공급자를 조회함. 현재는 private, public만 구분 있음.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0005 : 사용할 수 있는 이름 |  |
| 409 | MSTR-V1-0006 : 사용할 수 없는 이름 | */*: `ResponseBoolean` |

---

#### GET /infra/connection
**요약**: 워크스페이스 연결 목록 조회(타입별 / 전체)
**Operation ID**: `getConnections`

**설명**: 타입을 입력하지 않거나, all로 입력시 전체조회.  혹시, 여러개로 정렬 조건을 걸고싶으면 sort=create_time,desc&sort=pv_name,asc 이런식으로 넣으면 됨.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| type | query | string | 아니오 | 공급자 타입. 대소문자 상관 없음. 미입력시 전체 조회 |
| page | query | string | 아니오 | 페이지 번호 |
| size | query | string | 아니오 | 페이지 사이즈 |
| sort | query | string | 아니오 | 정렬 기준 컬럼 / 정렬 방향. create_time,desc / ws_name,desc / pv_name,desc / pv_place,desc |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListWorkspaceConnection` |

---

#### GET /infra/connectable
**요약**: 연결 가능한 인프라 폴더 조회
**Operation ID**: `findInfraConnectable`

**설명**: 연결 가능한 인프라 폴더 조회

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListInfraFolder` |

---

#### GET /infra/ci-cd/workspace
**요약**: cicd 프로젝트에 연결된 워크스페이스 목록 검색
**Operation ID**: `findWorkspaceConnectedToCiCd`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 이름 | */*: `ResponseListWorkspace` |

---

#### GET /infra/ci-cd/check-exist-project-name
**요약**: cicd 프로젝트 이름 중복 체크
**Operation ID**: `checkCicdProjectName`

**설명**: cicd 프로젝트 이름 중복 체크

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| projectName | query | string | 예 |  |
| cicdProjectName | query | string | 예 | 프로젝트 이름 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 이름 | */*: `ResponseBoolean` |
| 409 | 이미 존재하는 이름 | */*: `ResponseBoolean` |

---

#### GET /infra/check-exist-infra-name
**요약**: 이름 중복 체크 - Root Infra 생성시
**Operation ID**: `isDuplicatedNameForRootInfra`

**설명**: 루트 인프라 생성시 이름 중복 체크. 루트 인프라는 같은 이름을 가질 수 없다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 예 | 중복 체크할 이름 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0005 : 사용 가능한 이름입니다. | */*: `ResponseBoolean` |
| 409 | MSTR-V1-0006 : 이미 사용중인 이름입니다. | */*: `ResponseBoolean` |

---

### Policy / Endpoint

#### GET /endpoints
**요약**: 엔드포인트 조회
**Operation ID**: `readEndpointListByFilter`

**설명**: 엔드포인트에 대하여 필터를 통한 검색 지원(white_api는 검색하지 않는다.)

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| filter | query | string | 예 |  |
| name | query | string | 아니오 | 조회할 엔드포인트의 이름(쿼리 파라미터입니다) |
| service | query | string | 아니오 | 조회할 엔드포인트의 서비스(쿼리 파라미터입니다) |
| type | query | string | 아니오 | 조회할 엔드포인트의 타입(쿼리 파라미터입니다) |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 조회 성공 | */*: `ResponseListReadEndpointListByFilterResponse` |
| 204 | 해당 필터에 대한 엔드포인트 없음 | */*: `ResponseListReadEndpointListByFilterResponse` |

---

#### GET /endpoints/type
**요약**: 유형 전체 목록 조회
**Operation ID**: `readTypes`

**설명**: 유형 = 리소스 타입

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| service | query | string | 아니오 |  |
| solution | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 조회 성공 | */*: `ResponseListReadTypesResponse` |

---

#### GET /endpoints/service
**요약**: 서비스 목록 조회
**Operation ID**: `readServices`

**설명**: solution 입력시 해당 플랫폼에서 사용하는 서비스 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| solution | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 조회 성공 | */*: `ResponseListReadServiceResponse` |

---

### Board / Board

#### GET /boards
**요약**: 커뮤니티 게시글 목록 조회
**Operation ID**: `getBoardList`

**설명**: 커뮤니티 게시글 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| categoryId | query | string | 아니오 |  |
| subCategoryId | query | string | 아니오 |  |
| orgId | query | string | 아니오 |  |
| status | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListBoardResponse` |

---

### Board / Request Board

#### GET /boards/requests
**요약**: 일대일 문의 목록 조회
**Operation ID**: `getRequestBoardList_1`

**설명**: 일대일 문의 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| readRequestBoardCommand | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListRequestBoardResponse` |

---

### Board / Category

#### GET /boards/categories
**요약**: 커뮤니티 게시글 카테고리 목록 조회
**Operation ID**: `getAllCategory`

**설명**: 커뮤니티 게시글 카테고리 목록 조회

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListBoardCategoryWithoutBoardResponse` |

---

#### GET /boards/categories/validate
**요약**: 커뮤니티 게시글 카테고리명 중복 체크
**Operation ID**: `validateCategory`

**설명**: 커뮤니티 게시글 카테고리명 중복 체크

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| categoryName | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

### Board / Sub Category

#### GET /boards/categories/sub
**요약**: 커뮤니티 게시글 서브카테고리 목록 조회
**Operation ID**: `getAllCategory_1`

**설명**: 커뮤니티 게시글 서브카테고리 목록 조회

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListBoardSubCategoryWithoutBoardResponse` |

---

#### GET /boards/categories/sub/validate
**요약**: 커뮤니티 게시글 서브카테고리명 중복체크
**Operation ID**: `validateCategory_1`

**설명**: 커뮤니티 게시글 서브카테고리명 중복체크

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| categoryId | query | string | 예 |  |
| subCategoryName | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

### Policy / Authority / Authority

#### GET /authorities
**요약**: 권한 검색
**Operation ID**: `findByFilter_12`

**설명**: 권한에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| filter | query | string | 예 |  |
| name | query | string | 아니오 | 조회할 권한의 이름 |
| solution | query | string | 아니오 | 조회할 권한의 솔루션 이름. id가 아니라 이름으로 검색. |
| type | query | string | 아니오 | 조회할 권한의 분류 (admin / user) |
| category | query | string | 아니오 | 조회할 권한의 카테고리명 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 권한 조회 성공 | */*: `ResponseListAuthority` |
| 204 | 해당 필터에 대한 권한 없음 | */*: `ResponseListAuthority` |

---

#### GET /authorities/types
**요약**: 권한 타입 조회
**Operation ID**: `readAuthorityTypes`

**설명**: 권한 타입을 조회할 수 있습니다. type은 portal(=user) / console(=admin) 두 가지가 있습니다.

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListAuthorityType` |

---

#### GET /authorities/check-selector
**요약**: 셀렉터 중복 확인
**Operation ID**: `checkSelector_1`

**설명**: Selector 중복 확인. Selector는 권한 생성시 자동으로 생성되는 값 + 사용자 지정값으로 정해지는 고유한 식별자이므로 중복될 수 없다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| selector | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0005 : 사용 가능한 이름입니다. | */*: `ResponseBoolean` |
| 409 | MSTR-V1-0006 : 이미 사용중인 이름입니다. | */*: `ResponseBoolean` |

---

#### GET /authorities/check-name
**요약**: 권한 생성 이름 중복 확인
**Operation ID**: `checkName_1`

**설명**: 제품 / 서비스 / 유형이 모두 같은 경우에,

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| solution | query | string | 예 |  |
| name | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0005 : 사용 가능한 이름입니다. | */*: `ResponseBoolean` |
| 409 | MSTR-V1-0006 : 이미 사용중인 이름입니다. | */*: `ResponseBoolean` |

---

#### GET /authorities/categories
**요약**: 권한 카테고리 조회
**Operation ID**: `readAuthorityCategories`

**설명**: 특정 솔루션의 권한에 존재하는 타입들을 조회할 수 있습니다. 만약, ?solution=all, 혹은 미입력할 경우 모두 조회할 수 있습니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| solution | query | string | 아니오 |  |
| type | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListReadAuthorityTypesResponse` |

---

### Admin / Management

#### GET /admin
**요약**: 관리자 검색
**Operation ID**: `getUserBySearch_3`

**설명**: 이 API는 관리자 목록을 검색하기 위한 엔드포인트입니다.<br/>조직별 필터링 및 검색어를 통한 관리자 검색이 가능하며, 페이징을 지원합니다.<br/>(페이징 가능, 정렬은 아직 불가능)

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | query | string | 아니오 | 조직 식별자(UUID) |
| search | query | string | 아니오 | 검색어 |
| page | query | integer | 아니오 |  |
| size | query | integer | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 관리자 목록 조회 성공 | */*: `ResponseListUserResponse` |

---

#### GET /profile/info
**요약**: 자신의 정보 조회#white-api
**Operation ID**: `getMyProfile`

**설명**: 사용자 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseUserResponse` |

---

#### GET /admin/profile/info
**요약**: 자신의 정보 조회#white-api
**Operation ID**: `getMyProfile_1`

**설명**: 이 API는 자신의 정보를 조회하기 위한 엔드포인트입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 관리자 식별자(UUID) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseUserResponse` |

---

#### GET /admin/folder
**요약**: Deprecated : 관리자 조직이 하나이므로 편의상 사용하는 api. 정책 변경시 미사용
**Operation ID**: `findAdminOneOrg`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseFolder` |

---

#### GET /admin/folder/org
**요약**: 관리자 조직 목록
**Operation ID**: `findAdminOrg`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListFolder` |

---

#### GET /admin/check-email
**요약**: 관리자 메일 중복 체크
**Operation ID**: `checkEmail_1`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| email | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0005 : 사용 가능한 이름입니다. | */*: `ResponseBoolean` |
| 409 | MSTR-V1-0006 : 이미 사용중인 이름입니다. | */*: `ResponseBoolean` |

---

#### GET /admin/account-image
**요약**: 마이페이지 계정 정보 프로필 사진 조회#white-api
**Operation ID**: `getImage`

**설명**: 마이페이지 계정 정보 프로필 사진 조회 

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| path | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | image/png: `string` image/jpeg: `string` |

---

### Management / Org-Resource

#### GET /admin/org-mapping-status
**요약**: 관리자 조직 매핑 상태 조회 #white-api
**Operation ID**: `getOrgMappingStatus`

**설명**: 특정 사용자의 조직 매핑 상태 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| statuses | query | array | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListUserOrgMappingResponse` |

---

### Admin / Group

#### GET /admin/group
**요약**: 그룹 목록 조회
**Operation ID**: `getUserGroups_1`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupEmail | query | string | 아니오 |  |
| name | query | string | 아니오 |  |
| orgId | query | string | 아니오 |  |
| status | query | string | 아니오 |  |
| groupIds | query | array | 아니오 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 성공 | */*: `ResponseListAdminGroup` |

---

#### GET /admin/group/check-group-email
**요약**: 그룹 생성시 메일 중복 확인
**Operation ID**: `checkGroupEmail_1`

**설명**: 메일 중복은 모든 조직에서 유효함.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupEmail | query | string | 예 | 중복 확인할 그룹 이메일 |
| groupId | query | string | 아니오 | 만약, 특정 그룹은 제외하고싶다면 해당 그룹 아이디를 적용. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 이름 | */*: `ResponseBoolean` |
| 409 | 이미 존재하는 이름 | */*: `ResponseBoolean` |

---

### Access Control / Access Control

#### GET /acl
**요약**: Access Control CIDR 목록 조회
**Operation ID**: `getAccessControlList`

**설명**: 접근 허용 할 CIDR 목록을 조회합니다.</br>
데이터는 등록일시 기준 내림차순으로 정렬되어 있습니다. </br>


**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | CIDR 목록 조회 성공 |  |

---

### Management / Option

#### GET /option/mfa/enable
**요약**: mfa 사용 여부 조회#white-api
**Operation ID**: `readLoginMfaEnable`

**설명**: 로그인 시 2-factor mfa 사용 여부를 조회 합니다.

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseReadLoginPolicyResponse` |

---

#### GET /option/login-policy
**요약**: 로그인 설정 조회
**Operation ID**: `readLoginPolicy`

**설명**:  로그인 설정을 조회합니다.

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseReadLoginPolicyResponse` |

---

### User / Access-Control

#### GET /user/access-control/filter
**요약**: 사용자 및 그룹 조회(with email)
**Operation ID**: `getUserAndGroups`

**설명**: 사용자, 그룹을 합쳐서 email로 검색한다. group은 대표이메일을 의미한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| email | query | string | 아니오 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserResponseInAccessControl` |

---

### Management / Service-Catalog / Service-Catalog-Request

#### GET /svsr
**요약**: 서비스카탈로그 리퀘스트 리스트 요청
**Operation ID**: `getServiceCatalogRequestList`

**설명**: ex ) 1 0페이지에 대기 조회   page=0&status=0      ex ) 2 0페이지 진행 (승인/진행/실패) page=0&status=1&status=2&status=3      ex ) 3 0페이지 완료 반료 출력 page=0&status=4&status=5

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | integer | 아니오 |  |
| size | query | integer | 아니오 |  |
| sort | query | string | 아니오 |  |
| direction | query | string | 아니오 |  |
| status | query | array | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `PaginationResponseGetRequestServiceCatalogListResponse` |

---

### Management / Support-Center / Release-Note

#### GET /support/release-notes
**요약**: 릴리즈 노트 목록 조회
**Operation ID**: `getReleaseNotes`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListReleaseNote` |

---

### Management / Solution

#### GET /solutions
**요약**: 솔루션 검색
**Operation ID**: `findByFilter_3`

**설명**: 솔루션에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| name | query | string | 아니오 | 조회할 솔루션의 이름(쿼리 파라미터입니다) |
| status | query | string | 아니오 |  |
| type | query | string | 아니오 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 솔루션 조회 성공 | */*: `ResponseListSolution` |
| 204 | 해당 필터에 대한 솔루션 없음 | */*: `ResponseListSolution` |

---

#### GET /solutions/all
**요약**: 솔루션 전체 조회
**Operation ID**: `findAll`

**설명**: 전체 솔루션 검색. 비활성화된 솔루션도 포함한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 아니오 | 조회할 솔루션의 이름(쿼리 파라미터입니다) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 솔루션 조회 성공 | */*: `ResponseListSolution` |
| 204 | 해당 필터에 대한 솔루션 없음 | */*: `ResponseListSolution` |

---

### Management / Service / Request

#### GET /services/requests
**요약**: 서비스 신청 목록#white-api
**Operation ID**: `findServiceRequests`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceRequestStatuses | query | array | 예 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 목록 조회 성공 | */*: `ResponseListMyServiceRequestsResponse` |

---

#### GET /approvals/my-approvals
**요약**: 승인 처리 현황#white-api
**Operation ID**: `findMyApprovalRequests`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceRequestApprovalStatuses | query | array | 예 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 승인 처리 현황 조회 성공 | */*: `ResponseListMyApprovalRequestsResponse` |

---

### Management / Org-Resource / Org-Only

#### GET /org/org-only
**요약**: 모든 조직만 조회
**Operation ID**: `findOrgAll`

**설명**: 모든 조직만 모두 조회한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| status | query | integer | 아니오 | 기본적으로 1만 취급함. 추후 상태 및 삭제에 대한 정의가 되고나면 달라질 수 있음. |
| workspaceName | query | string | 아니오 | 조회할 조직의 워크스페이스 이름. 미입력시 공백과 같다. |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 조회 완료 | */*: `ResponseListOrg` |

---

### Management / Menu

#### GET /menu
**요약**: 메뉴 관리에서 메뉴 목록 조회
**Operation ID**: `findMenuByGlobalMenuId`

**설명**: LNB 메뉴 목록 조회 특정 네비게이션 메뉴 하나에 대한 LNB 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| globalMenuId | query | string | 예 | LLNB의 메뉴 아이디를 의미합니다. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListMenu` |

---

#### GET /menu/portal/global
**요약**: 관리자 포탈 GNB 메뉴 목록 조회#white-api
**Operation ID**: `findGlobalMenuForPortal`

**설명**: 관리자 포탈 LLNB 메뉴 목록 조회. 공개된 솔루션 하위 네비게이션 메뉴만 조회된다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| userName | header | string | 예 |  |
| hasChild | query | boolean | 아니오 |  |
| type | query | string | 아니오 | admin : 관리자용 메뉴  user : 사용자용 메뉴 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListGlobalMenuPortalResponse` |

---

#### GET /menu/global
**요약**: 메뉴 관리에서 관리자/사용자 네비게이션 메뉴 목록 조회
**Operation ID**: `findGlobalMenu`

**설명**: LLNB 메뉴 목록 조회. 비공개된 솔루션까지 조회한다. 사용자 GNB 검색시 워크스페이스 설정메뉴가 포함되나, 이 메뉴는 포탈 GNB 조회에서는 검색되지 않는다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| type | query | string | 아니오 | admin : 관리자용 메뉴 전체  user : 사용자용 메뉴  admin-platform : 관리자용 CMP 메뉴  admin-product : 관리자용 제품 메뉴 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListGlobalMenu` |

---

#### GET /menu/check-name
**요약**: 메뉴 이름 중복 확인
**Operation ID**: `checkMenuName`

**설명**: 메뉴 이름 중복 확인. 같은 네비게이션 메뉴 내의 메뉴간 이름 중복만 확인한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| globalMenuId | query | string | 예 | LLNB의 메뉴 아이디를 의미합니다. |
| name | query | string | 예 | 중복 확인할 메뉴 이름 |
| language | query | string | 아니오 | 중복 확인할 메뉴 이름 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용할 수 있는 이름 | */*: `ResponseBoolean` |
| 409 | 이미 존재하는 이름 | */*: `ResponseBoolean` |

---

### Management / Dashboard

#### GET /log/work/user
**요약**: 사용자 감사 로그 조회(관리자용)
**Operation ID**: `getUserApiUsage`

**설명**: 이 API는 사용자 감사로그 목록을 검색하기 위한 엔드포인트입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| include-get | query | boolean | 아니오 |  |
| day | query | integer | 아니오 |  |
| monthStart | query | string | 아니오 |  |
| monthEnd | query | string | 아니오 |  |
| solution | query | string | 아니오 |  |
| userId | header | string | 예 |  |
| userName | header | string | 예 |  |
| page | query | integer | 아니오 |  |
| size | query | integer | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 감사로그 검색 성공 | */*: `ResponseListWorkLog` |

---

#### GET /log/work/admin
**요약**: 관리자 감사 로그 조회(관리자용)
**Operation ID**: `getAdminApiUsage`

**설명**: 이 API는 관리자 감사로그 목록을 검색하기 위한 엔드포인트입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| include-get | query | boolean | 아니오 |  |
| day | query | integer | 아니오 |  |
| monthStart | query | string | 아니오 |  |
| monthEnd | query | string | 아니오 |  |
| solution | query | string | 아니오 |  |
| userId | header | string | 예 |  |
| userName | header | string | 예 |  |
| page | query | integer | 아니오 |  |
| size | query | integer | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 감사로그 검색 성공 | */*: `ResponseListWorkLog` |

---

#### GET /log/access/user
**요약**: 사용자 접속 로그 조회
**Operation ID**: `getAccessLogUser`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| day | query | integer | 예 | n일 간의 데이터 조회 |
| monthStart | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 지금으로부터 1년 전을 기본 값으로 함. |
| monthEnd | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 현재를 기본 값으로 함. |
| userId | header | string | 예 |  |
| username | header | string | 예 |  |
| page | query | string | 예 | 페이지 번호 |
| size | query | string | 예 | 페이지 사이즈 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListAccessLog` |

---

#### GET /log/access/admin
**요약**: 관리자 접속 로그 조회
**Operation ID**: `getAccessLogAdmin`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| day | query | integer | 예 | n일 간의 데이터 조회 |
| monthStart | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 지금으로부터 1년 전을 기본 값으로 함. |
| monthEnd | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 현재를 기본 값으로 함. |
| userId | header | string | 예 |  |
| username | header | string | 예 |  |
| page | query | string | 예 | 페이지 번호 |
| size | query | string | 예 | 페이지 사이즈 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListAccessLog` |

---

#### GET /log-mypage/access
**요약**: 마이페이지 계정 접속 로그 조회#white-api
**Operation ID**: `getAccountAccessLog`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | query | string | 예 | 계정의 UUID |
| day | query | integer | 예 | n일 간의 데이터 조회 |
| monthStart | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 지금으로부터 1년 전을 기본 값으로 함. |
| monthEnd | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 현재를 기본 값으로 함. |
| page | query | string | 예 | 페이지 번호 |
| size | query | string | 예 | 페이지 사이즈 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseListAccessLog` |
| 401 | 조회 실패 | */*: `ResponseListAccessLog` |

---

#### GET /dashboard/workspace-count
**요약**: 대시보드 조직별 워크스페이스 갯수 조회 #white-api
**Operation ID**: `getWorkspaceCount`

**설명**: ?sort=ws_count,desc로 설정할 경우 워크스페이스 갯수 내림차순 가능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | string | 예 | 페이지 번호 |
| size | query | string | 예 | 페이지 사이즈 |
| sort | query | string | 예 | 정렬 방식 기본값 : create_time,desc |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListDashWorkCount` |

---

#### GET /dashboard/user-count
**요약**: 대시보드 조직별 워크스페이스 갯수 조회 #white-api
**Operation ID**: `getUserCount`

**설명**: ?sort=user_count,desc로 설정할 경우 워크스페이스 갯수 내림차순 가능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | string | 아니오 | 페이지 번호 |
| size | query | string | 아니오 | 페이지 사이즈 |
| sort | query | string | 아니오 | 정렬 방식 기본값 : create_time,desc |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListDashUserCount` |

---

#### GET /dashboard/request-service
**요약**: 대시보드 서비스 신청 현황 #white-api
**Operation ID**: `getRequestService`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| startDate | query | string | 아니오 | 조회 시간 시작일 |
| endDate | query | string | 아니오 | 조회 시간 마지막일 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseDashRequestService` |

---

#### GET /dashboard/request-service/top5
**요약**: 대시보드 서비스 요청 TOP 5 #white-api
**Operation ID**: `getRequestServiceCount`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| startDate | query | string | 아니오 | 조회 시간 시작일 |
| endDate | query | string | 아니오 | 조회 시간 마지막일 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListDashRequestServiceCount` |

---

#### GET /dashboard/org
**요약**: 대시보드용 조직 목록 조회 api#white-api
**Operation ID**: `findFolderAll`

**설명**: 모든 조직, 그리고 각 조직이 가진 폴더들을 모두 조회한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| status | query | integer | 아니오 |  |
| workspaceName | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 조회 완료 | */*: `ResponseListFolderResponse` |

---

#### GET /dashboard/infra
**요약**: 대시보드  접근제어 #white-api
**Operation ID**: `getInfra`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseInfraFolder` |

---

#### GET /dashboard/connection/info
**요약**: 대시보드  연결정보 #white-api
**Operation ID**: `getConnectionInfo`

**설명**: 파라미터 orgId는 optional입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | query | string | 아니오 | 조직 ID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseDashConnectionInfoResponse` |

---

#### GET /dashboard/cloud/platform/connection
**요약**: 대시보드 클라우드 플랫폼 연결 현황 #white-api
**Operation ID**: `getCloudPlatformConnection`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListDashCloudPlatformConnectionResponse` |

---

#### GET /dashboard/cloud-service-usage
**요약**: 대시보드 조직별 서비스 이용 현황 #white-api
**Operation ID**: `getServiceUsage`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | string | 아니오 | 페이지 번호 |
| size | query | string | 아니오 | 페이지 사이즈 |
| sort | query | string | 아니오 | 정렬 방식 기본값 : create_time,desc |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListDashServiceUsage` |

---

#### GET /dashboard/access-control
**요약**: 대시보드  접근제어 #white-api
**Operation ID**: `getAccessControl`

**설명**: 파라미터 orgId는 optional입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | query | string | 아니오 | 조직 ID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseDashAdminAccessControlResponse` |

---

### KTC / IAM-API

#### GET /ktc/interface/ping
**요약**: Ping Check#internal
**Operation ID**: `ping`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `string` |

---

### read-connect-workspace-controller

#### GET /infra/connections
**Operation ID**: `getConnectionByTenantId`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseWorkspaceConnection` |

---

#### GET /infra/connection-info
**Operation ID**: `getProviderInformationToNcp`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| tenantIdList | query | array | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseTenantStatusResponse` |

---

### Management / Org-Resource / Folder

#### GET /folder/hier-search
**요약**: 폴더 / 워크스페이스 이름으로 계층 검색
**Operation ID**: `findFoldersByName`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| name | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 폴더 조회 성공 | */*: `Response` |
| 400 | 폴더와 path의 조직id 불일치 | */*: `Response` |
| 404 | 존재하지 않는 폴더 조회 시도 | */*: `Response` |

---

### Management / File / Download 

#### GET /download
**요약**: 파일 다운로드#white-api
**Operation ID**: `serviceImageDownload`

**설명**: 파일 패스를 통해 파일을 다운로드 합니다. 추후 권한 처리가 필요합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| path | query | string | 예 | 다운로드할 파일 패스 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 다운로드 성공 | */*: `string` |

---

### Board / Request Board / Category

#### GET /boards/requests/categories
**요약**: 일대일 문의 카테고리 목록 조회
**Operation ID**: `getAllRequestBoardCategories`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListRequestBoardCategoryResponse` |

---

#### GET /boards/requests/categories/by-code
**요약**: 특정 코드의 일대일 문의 카테고리 조회
**Operation ID**: `getRequestBoardCategoryByCode`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| code | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListRequestBoardCategoryResponse` |

---

### Baton / Resource

#### GET /baton/resources
**요약**: 바톤 리소스 조회
**Operation ID**: `findByCommand`

**설명**: 바톤의 리소스에 대한 검색 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| providerIds | query | array | 아니오 | baton의 provider_id와 매핑되어있습니다. baton.bt_resource |
| resourceTypeIds | query | array | 아니오 | baton의 resource_type과 매핑되어있습니다. baton.bt_resource_type |
| uuids | query | array | 아니오 | 고유한 id 값입니다. |
| names | query | array | 아니오 | 이름입니다. |
| delYN | query | array | 아니오 | 삭제 여부 입니다, Y, N 으로 구분합니다. 기본값은 N 입니다 |
| tenantIds | query | array | 아니오 | #TODO 테넌트 아이디 목록입니다. |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

#### GET /baton/resources/openstack/flavor
**요약**: 바톤 Openstack Flavor 리소스 조회
**Operation ID**: `findOpenstackFlavorByCommand`

**설명**: 바톤의 리소스 중 Openstack Flavor에 대한 검색 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| providerIds | query | array | 아니오 | baton의 provider_id와 매핑되어있습니다. baton.bt_resource |
| uuids | query | array | 아니오 | 고유한 id 값입니다. |
| names | query | array | 아니오 | 이름입니다. |
| delYN | query | array | 아니오 | 삭제 여부 입니다, Y, N 으로 구분합니다. 기본값은 N 입니다 |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonOpenstackFlavor` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonOpenstackFlavor` |

---

#### GET /baton/resources/inventories/storages
**요약**: 인벤토리 스토리지 조회 API
**Operation ID**: `findStorages`

**설명**: 인벤토리 중 스토리지에 대한 조회 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

#### GET /baton/resources/inventories/servers
**요약**: 인벤토리 서버 조회 API
**Operation ID**: `findServers`

**설명**: 인벤토리 중 서버에 대한 조회 기능. Bare metal의 경우에는 compute node만 조회해옴.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

#### GET /baton/resources/inventories/networks
**요약**: 인벤토리 네트워 조회 API
**Operation ID**: `findNetworks`

**설명**: 인벤토리 중 네트워크에 대한 조회 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

#### GET /baton/resources/inventories/load-balancers
**요약**: 인벤토리 LB 조회 API
**Operation ID**: `findLoadBalancers`

**설명**: 인벤토리 중 LB에 대한 조회 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

#### GET /baton/resources/inventories/bare-metals
**요약**: Bare Metal compute node 조회 API
**Operation ID**: `findBareMetals`

**설명**: Bare Metal compute node만 조회 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

#### GET /baton/resources/all
**요약**: 폴더 리소스 조회 API
**Operation ID**: `findAll_2`

**설명**: 해당 폴더의 리소스에 대한 조회 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

### auth-check-controller

#### GET /auth/check
**Operation ID**: `check`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `string` |

---

### Admin / Access-Control

#### GET /admin/access-control/filter
**요약**: 사용자 및 그룹 조회(with email)
**Operation ID**: `getAdminAndGroupsByEmail`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| email | query | string | 아니오 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserResponseInAccessControl` |

---

## 관련 데이터 모델

### ResponseListServiceDeskTemplate
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServiceTypeApproverResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServiceObjectApproverResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### Response
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | object | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListWorkspace
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListWorkflow
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListUserResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListUserGroup
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListTag
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServicePresetResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListRequestOfServiceObject
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServiceRequestLog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServiceObject
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServiceCatalog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListRole
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListRoleDeploy
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListRequestBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListPlatform
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListIP Pool
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListInfraFolder
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListProvider
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadEndpointListByFilterResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListCategory
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListBoardCategoryWithoutBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListBoardSubCategoryWithoutBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListAuthority
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListUserOrgMappingResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListAdminGroup
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseReadLoginPolicyResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ReadLoginPolicyResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseWorkspace
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Workspace` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseBoolean
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | boolean | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListUserResponseInAccessControl
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### PaginationResponseGetRequestServiceCatalogListResponse
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 아니오 |  |
| returnMessage | string | 아니오 |  |
| timestamp | string | 아니오 |  |
| data | `string[]` | 아니오 |  |
| currentPage | integer | 아니오 |  |
| totalPage | integer | 아니오 |  |
| totalCount | integer | 아니오 |  |
| pageSize | integer | 아니오 |  |

---

### ResponseListReleaseNote
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListSolution
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListMyServiceRequestsResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadRequestOfServiceTypeListResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadRequestOfServiceTypeDetailResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadRequestOfServiceCategoryResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServiceDeskCatalogResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListRoleType
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseRoleTypeDeployRoleResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RoleTypeDeployRoleResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDeployedRole
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseUserResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `UserResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadAdminOrgAllResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListOrg
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListFolderResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListMenu
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListGlobalMenuPortalResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListGlobalMenu
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListWorkLog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListAccessLog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListTenant
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListProviderWithTenantResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListProviderTypeForResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListWorkspaceConnection
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseWorkspaceConnection
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `WorkspaceConnection` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseTenantStatusResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `TenantStatusResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadTypesResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadServiceResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDirectoryResource
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDashWorkCount
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDashUserCount
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseDashRequestService
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `DashRequestService` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDashRequestServiceCount
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseInfraFolder
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `InfraFolder` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseDashConnectionInfoResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `DashConnectionInfoResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDashCloudPlatformConnectionResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDashServiceUsage
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseDashAdminAccessControlResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `DashAdminAccessControlResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListRequestBoardCategoryResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListBatonResource
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListBatonOpenstackFlavor
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListAuthorityType
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListReadAuthorityTypesResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListMyApprovalRequestsResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseFolder
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Folder` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListFolder
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `string[]` | 아니오 | DATA |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

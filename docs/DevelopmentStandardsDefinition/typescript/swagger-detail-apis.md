# 상세 조회 API

**설명**: 특정 데이터의 상세 정보를 조회하는 API들
**총 API 수**: 103개

## 서버 환경

| 환경 | URL | 설명 |
|------|-----|------|
| DEV-admin | `https://dev.admin.okestro.cloud/v1/maestro/admin` | DEV-admin |
| STG-admin | `https://maestro-admin.okestro.cloud/v1/maestro/admin` | STG-admin |
| DEV-user | `https://dev.portal.okestro.cloud/v1/maestro/admin` | DEV-user |
| STG-user | `https://maestro-user.okestro.cloud/v1/maestro/admin` | STG-user |
| LOCAL | `http://localhost:8080/v1/maestro/admin` | LOCAL |

## API 목록

### Management / Org-Resource / Workspace

#### GET /workspaces/{workspaceId}
**요약**: 워크스페이스 조회
**Operation ID**: `findByWorkspaceId`

**설명**: 하나의 워크스페이스에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 | 조회할 워크스페이스의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 워크스페이스 조회 성공 | */*: `ResponseWorkspace` |
| 204 | 워크스페이스 없음 | */*: `ResponseWorkspace` |

---

#### GET /workspaces/{workspaceId}/roles
**요약**: 워크스페이스에 배포된 역할 목록 조회
**Operation ID**: `findRolesInWorkspace`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| workspaceId | path | string | 예 | 조회할 워크스페이스의 id |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListRoleDetailInOrgResponse` |

---

#### GET /workspaces/{workspaceId}/resources
**요약**: 워크스페이스에 연결된 자원(테넌트) 목록 조회
**Operation ID**: `findResourcesInWorkspace`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| workspaceId | path | string | 예 | 조회할 워크스페이스의 id |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListTenantDetailInWorkspaceResponse` |

---

#### GET /workspaces/{workspaceId}/access-member
**요약**: 워크스페이스내 접근가능 구성원 목록 조회
**Operation ID**: `findAccessibleMembersInWorkspace`

**설명**: 하나의 워크스페이스에 접근 가능한 구성원(유저,그룹)에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| workspaceId | path | string | 예 | 조회할 워크스페이스의 id |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 워크스페이스 및 구성원 조회 성공 | */*: `ResponseListUserHavingRoleWithLocationResponse` |
| 204 | 워크스페이스 없음 | */*: `ResponseListUserHavingRoleWithLocationResponse` |

---

### Management / Workflow

#### GET /workflows/{id}
**요약**: 워크플로우 조회
**Operation ID**: `findById`

**설명**: 하나의 워크플로우에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 조회할 워크플로우의 아이디 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseWorkflow` |
| 204 | 해당 필터에 대한 결과 없음 | */*: `ResponseWorkflow` |

---

### User / Management

#### GET /user/{targetId}
**요약**: 사용자 상세 조회
**Operation ID**: `getUserById`

**설명**: 이 API는 특정 사용자의 상세 정보를 조회하는 엔드포인트입니다.<br/>사용자 식별자(UUID)를 통해 개인정보, 조직정보, 역할 등 모든 사용자 정보를 조회합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| targetId | path | string | 예 | 조회할 사용자 식별자(UUID) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용자 상세 조회 성공 | */*: `ResponseUserDetailResponse` |

---

#### GET /user/workspace/{workspaceId}
**요약**: 계층 워크스페이스 속 사용자 목록 조회
**Operation ID**: `getUsersByWorkspaceId`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| workspaceId | path | string | 예 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserResponse` |

---

#### GET /user/folder/{folderId}
**요약**: 계층 폴더 속 사용자 목록 조회
**Operation ID**: `getUsersByFolderId`

**설명**: 조직도 그냥 이거 쓰면 됨. 만약, 조직이 없는 user를 조회하고 싶다면, folderId에 'without-org'를 넣으면 됨.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| folderId | path | string | 예 |  |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserResponse` |

---

### User / Group

#### GET /user/group/{groupId}
**요약**: 그룹 상세 조회
**Operation ID**: `getUserGroupById`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 성공 | */*: `ResponseUserGroup` |

---

#### GET /user/group/{userId}/groups
**요약**: 사용자가 속한 그룹 목록 조회
**Operation ID**: `readUserGroupByUserId`

**설명**: 이 API는 사용자가 속한 그룹의 목록을 조회하는 엔드포인트입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | path | string | 예 | 사용자 식별자(UUID) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 성공 | */*: `ResponseListReadUserGroupByUserIdResponse` |

---

### Management / Service-Catalog / Tag

#### GET /tags/{id}
**요약**: 카테고리 조회
**Operation ID**: `findById_1`

**설명**: 하나의 카테고리에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 카테고리 조회 성공 | */*: `ResponseTag` |
| 204 | 카테고리 없음 | */*: `ResponseTag` |

---

### Management / Support-Center / Release-Note

#### GET /support/release-note/{id}
**요약**: 릴리즈 노트 상세 조회
**Operation ID**: `getReleaseNote`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseReleaseNote` |

---

### Management / Service-Preset / Presets

#### GET /service-presets/{servicePresetId}
**요약**: 서비스-프리셋 상세조회
**Operation ID**: `detail`

**설명**: 서비스-프리셋 상세정보 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| servicePresetId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-프리셋 조회 성공 | */*: `ResponseServicePreset` |
| 204 | 해당 필터에 대한 서비스-템플릿 없음 | */*: `ResponseServicePreset` |

---

### Management / Service-Catalog / Object

#### GET /service-objects/{id}
**요약**: 서비스-오브젝트 조회
**Operation ID**: `findById_2`

**설명**: 하나의 서비스-오브젝트에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseServiceObject` |
| 204 | 해당 필터에 대한 결과 없음 | */*: `ResponseServiceObject` |

---

#### GET /service-objects/{id}/service-catalogs
**요약**: 서비스-카탈로그 조회
**Operation ID**: `findByServiceObjectId`

**설명**: 하나의 서비스-오브젝트에 속하는 서비스-카탈로그 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 조회 성공 | */*: `ResponseListServiceObjectInServiceCatalog` |
| 204 | 서비스-카탈로그 없음 | */*: `ResponseListServiceObjectInServiceCatalog` |

---

#### GET /service-objects/{id}/requests
**요약**: 서비스 오브젝트의 서비스 요청 목록 조회
**Operation ID**: `findByServiceObjectIdAndStatus`

**설명**: 특정 서비스 오브젝트의 서비스 요청 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |
| name | query | string | 아니오 |  |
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
| 200 | 서비스-오브젝트의 서비스 요청 목록 조회 성공 | */*: `ResponseListReadServiceObjectRecordResponse` |
| 204 | 서비스-오브젝트의 서비스 요청 목록 없음 | */*: `ResponseListReadServiceObjectRecordResponse` |

---

#### GET /service-objects/{id}/extract-variable
**요약**: 서비스-오브젝트 variable.tf 특정 Key 조회 API
**Operation ID**: `extractVariableFileData`

**설명**: 서비스-오브젝트 variable.tf 특정 Key 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| key | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트 Key 조회 성공 | */*: `ResponseMapStringString` |
| 204 | 서비스-오브젝트 Key 없음 | */*: `ResponseMapStringString` |

---

### Management / Service-Catalog / Request-Of-Service-Object

#### GET /service-objects/requests/{id}
**요약**: 서비스-카탈로그-요청 조회
**Operation ID**: `findById_3`

**설명**: 하나의 서비스-카탈로그-요청에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그-요청 조회 성공 | */*: `ResponseRequestOfServiceObject` |
| 204 | 서비스-카탈로그-요청 없음 | */*: `ResponseRequestOfServiceObject` |

---

#### GET /service-objects/requests/{id}/comments
**요약**: 서비스-카탈로그-요청 댓글 조회 #white-api
**Operation ID**: `findCommentsByServiceRequestId`

**설명**: 하나의 서비스-카탈로그-요청에 대한 댓글 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListServiceRequestCommentResponse` |

---

### Management / Service-Catalog / Catalog

#### GET /service-catalogs/{id}
**요약**: 서비스-카탈로그 조회
**Operation ID**: `findById_4`

**설명**: 하나의 서비스-카탈로그에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 조회 성공 | */*: `ResponseServiceCatalog` |
| 204 | 서비스-카탈로그 없음 | */*: `ResponseServiceCatalog` |

---

#### GET /categories/{id}
**요약**: 카테고리 조회
**Operation ID**: `findById_6`

**설명**: 하나의 카테고리에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 | */*: `ResponseCategory` |
| 204 | 해당 필터에 대한 결과 없음 | */*: `ResponseCategory` |

---

#### GET /service-catalogs/{id}/service-objects
**요약**: 서비스-오브젝트 목록 조회
**Operation ID**: `findServiceObjectsByServiceCatalogId`

**설명**: 하나의 서비스-카탈로그에 속하는 서비스-오브젝트 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 조회 성공 | */*: `ResponseListServiceObject` |
| 204 | 서비스-카탈로그 없음 | */*: `ResponseListServiceObject` |

---

#### GET /service-catalogs/{id}/folders
**요약**: 폴더 조회 API(하나의 서비스 카탈로그에 연결된 폴더 목록 조회)
**Operation ID**: `findFolderByServiceCatalogId`

**설명**: 하나의 서비스-카탈로그에 연결된 폴더 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 조회할 서비스-카탈로그의 id |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 폴더 조회 성공 | */*: `ResponseListFolderInServiceCatalogResponse` |
| 204 | 폴더 없음 | */*: `ResponseListFolderInServiceCatalogResponse` |

---

### Policy / Role

#### GET /roles/{roleId}
**요약**: 역할 조회
**Operation ID**: `findByRoleId`

**설명**: 하나의 역할에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| roleId | path | string | 예 | 조회할 역할의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 조회 성공 | */*: `ResponseRole` |
| 204 | 역할 없음 | */*: `ResponseRole` |

---

#### GET /roles/user/{roleId}/apply/detail
**요약**: 사용자 역할 배포 상세 정보 조회 API
**Operation ID**: `getUserRoleApplyDetail`

**설명**: 사용자 역할의 배포된 사용자 정보, 조직 정보 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| roleId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 |  |

---

#### GET /roles/admin/{roleId}/apply/detail
**요약**: 관리자 역할 배포 상세 정보 조회 API
**Operation ID**: `getAdminRoleApplyDetail`

**설명**: 관리자 역할의 배포된 사용자 정보, 조직 정보 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| roleId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회 성공 |  |

---

### Management / Platform

#### GET /platforms/{id}
**요약**: 플렛폼 조회
**Operation ID**: `findById_5`

**설명**: 하나의 플렛폼에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 플렛폼 조회 성공 | */*: `ResponsePlatform` |
| 204 | 플렛폼 없음 | */*: `ResponsePlatform` |

---

#### GET /platforms/status/{status}
**요약**: 상태 별 플랫폼 목록 조회
**Operation ID**: `findByStatus`

**설명**: 상태 별 플랫폼 목록 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| status | path | integer | 예 | 조회할 플렛폼의 상태 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 플렛폼 조회 성공 | */*: `ResponseListPlatform` |
| 204 | 플렛폼 없음 | */*: `ResponseListPlatform` |

---

### Management / Org-Resource / Org

#### GET /org/{orgId}
**요약**: 조직 조회
**Operation ID**: `findFolderAndChildrenByFolderId`

**설명**: 조직과, 조직이 가진 모든 폴더들을 조회한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 | 조직 ID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 조회 완료 | */*: `ResponseFolderResponse` |

---

#### GET /org/{orgId}/workspaces
**요약**: 조직에 속한 워크스페이스 목록 조회
**Operation ID**: `findWorkspaceDetailsInOrg`

**설명**: 조직에 속한 워크스페이스 목록을 조회합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 내 워크스페이스 목록 조회 완료 | */*: `ResponseListWorkspaceDetailInOrgResponse` |

---

#### GET /org/{orgId}/users
**요약**: 조직에 속한 유저 목록 조회
**Operation ID**: `findUserDetailsInOrg`

**설명**: 조직에 속한 유저 목록을 조회합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 내 유저 목록 조회 완료 | */*: `ResponseListUserDetailInOrgResponse` |

---

#### GET /org/{orgId}/roles
**요약**: 조직에 속한 역할 목록 조회
**Operation ID**: `findRoleDetailsInOrg`

**설명**: 조직에 속한 역할 목록을 조회합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 내 그룹 목록 조회 완료 | */*: `ResponseListRoleDetailInOrgResponse` |

---

#### GET /org/{orgId}/groups
**요약**: 조직에 속한 그룹 목록 조회
**Operation ID**: `findGroupDetailsInOrg`

**설명**: 조직에 속한 그룹 목록을 그룹의 역할과 함께 조회합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 내 그룹 목록 조회 완료 | */*: `ResponseListUserGroupDetailInOrgResponse` |

---

#### GET /org/{id}/service-catalogs
**요약**: 조직에 배포된 서비스-카탈로그 목록 조회
**Operation ID**: `findFolderInServiceCatalog`

**설명**: 조직에 배포된 서비스-카탈로그 목록을 조회합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 목록 조회 완료 | */*: `ResponseListServiceCatalog` |

---

#### GET /org/tenant/{tenantId}/connected-org
**요약**: 테넌트가 연결된 조직 조회
**Operation ID**: `getOrgByConnectedTenant`

**설명**: 테넌트가 연결된 조직 정보를 조회한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| tenantId | path | string | 예 | 테넌트 ID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | COMMON_OK | */*: `ResponseFolderResponse` |

---

### Management / Org-Resource / Folder

#### GET /org/{orgId}/folder/{folderId}
**요약**: 폴더 조회
**Operation ID**: `findFolderByOrgId_1_1`

**설명**: 조직의 폴더와 휘하 자식들을 조회한다.  단, 폴더의 조직 id와 path의 조직 id가 일치하지 않으면 에러가 발생한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 | 조직 id |
| folderId | path | string | 예 | 조회할 폴더 id |
| option | query | string | 예 | no-child 입력시 자식 미조회 |
| name | query | string | 예 | 입력시 해당 폴더 자식과의 이름 중복 조회가 됨. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 폴더 조회 성공 |  |
| 400 | 폴더와 path의 조직id 불일치 |  |
| 404 | 존재하지 않는 폴더 조회 시도 |  |

---

### interface-hub-test / admin

#### GET /interface/hub/admin/{userId}
**요약**: 운영자 단일 검색 #internal
**Operation ID**: `getUserBySearch_2`

**설명**: 운영자 목록 조회 허브 API

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 운영자 단일 조회 성공 | */*: `ResponseUserResponse` |
| 404 | 운영자를 찾을 수 없음 | */*: `ResponseUserResponse` |

---

### Policy / Endpoint

#### GET /endpoints/{endpointId}
**요약**: 엔드포인트 조회 Endpoint
**Operation ID**: `readEndpointDetail`

**설명**: 엔드포인트에 대한 상세

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| endpointId | path | string | 예 | 조회할 엔드포인트의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 조회 성공 | */*: `ResponseReadEndpointDetailResponse` |
| 204 | 엔드포인트 없음 | */*: `ResponseReadEndpointDetailResponse` |

---

#### GET /endpoints/sync/log/{solution}
**요약**: 동기화 로그 조회 api#internal
**Operation ID**: `findLog`

**설명**: 권한에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| solution | path | string | 예 |  |
| size | query | string | 예 |  |
| containsSyncedApis | query | boolean | 아니오 |  |
| containsSyncedEvents | query | boolean | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListSyncEndpointLogResponse` |

---

### Policy / Authority / Authority

#### GET /authorities/{authorityId}
**요약**: 권한 단일 검색(by id)
**Operation ID**: `findByAuthorityId`

**설명**: 하나의 권한에 대한 검색

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| authorityId | path | string | 예 | 조회할 권한의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 권한 조회 성공 | */*: `ResponseAuthority` |
| 204 | 권한 없음 | */*: `ResponseAuthority` |

---

#### GET /authorities/connected-roles/{authorityId}
**요약**: 권한과 연결된 역할 목록 조회
**Operation ID**: `readConnectedRoles`

**설명**: 권한과 연결된 역할 목록을 조회할 수 있습니다..

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| authorityId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListReadConnectedRolesResponse` |

---

### Management / Approval-Line / Workspace

#### GET /approval-line/workspace/{workspaceId}
**요약**: 워크스페이스별 결제설정 조회
**Operation ID**: `findByWorkspace`

**설명**: 해당 워크스페이스의 결재설정을 조회한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 결재설정 조회 성공 | */*: `ResponseApprovalLine` |
| 204 | 해당 워크스페이스에 대한 결재설정 정보가 없음 | */*: `ResponseApprovalLine` |

---

### Admin / Management

#### GET /admin/{targetId}
**요약**: 관리자 상세 조회
**Operation ID**: `getUserById_1`

**설명**: 이 API는 특정 관리자의 상세 정보를 조회하는 엔드포인트입니다.<br/>관리자 식별자(UUID)를 통해 개인정보, 조직정보, 역할 등 모든 관리자 정보를 조회합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| targetId | path | string | 예 | 상세 조회할 관리자 UUID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 관리자 조회 성공 | */*: `ResponseUserResponse` |

---

#### GET /admin/folder/org/{orgId}
**요약**: 관리자 조직 상세 조회
**Operation ID**: `findAdminOrgById`

**설명**: 이 API는 관리자 조직 상세 정보를 조회하는 엔드포인트입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 | 조직 식별자(UUID) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseFolder` |

---

### Admin / Group

#### GET /admin/group/{groupId}
**요약**: 그룹 상세 조회
**Operation ID**: `getUserGroupById_1`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 성공 | */*: `ResponseAdminGroup` |

---

#### GET /admin/group/{adminId}/groups
**요약**: 관리자가 속한 그룹 목록 조회
**Operation ID**: `readAdminGroupByAdminId`

**설명**: 이 API는 관리자가 속한 그룹의 목록을 조회하는 엔드포인트입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| adminId | path | string | 예 | 관리자 식별자(UUID) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 성공 | */*: `ResponseListReadAdminGroupByAdminIdResponse` |

---

### Access Control / Access Control

#### GET /acl/{id}
**요약**: Access Control CIDR 단건 조회
**Operation ID**: `getAccessControlListById`

**설명**: 접근 허용 할 CIDR을 id로 단건 조회합니다.</br>


**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 | 조회 할 CIDR id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | CIDR 단건 조회 성공 |  |

---

### User / Access-Control

#### GET /user/access-control/{userId}/{resourceId}/roles
**요약**: 사용자 특정 조직/폴더/워크 스페이스  하위 포함 역할 조회
**Operation ID**: `readRolesWithSubLayersSpecificUser`

**설명**: 사용자 특정 조직/폴더/워크 스페이스  하위 포함 역할 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| resourceId | path | string | 예 | 조직/폴더/워크 스페이스 아이디 |
| userId | path | string | 예 | 사용자 아이디 |
| resourceType | query | string | 아니오 | 디렉토리(자원) 종류 :: org / folder / workspace |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListReadRolesWithSubLayersSpecificUserResponse` |

---

#### GET /user/access-control/{userGroupId}/group/{resourceId}/roles
**요약**: 사용자 그룹 특정 조직/폴더/워크 스페이스  하위 포함 역할 조회
**Operation ID**: `readRolesWithSubLayersSpecificUserGroup`

**설명**: 사용자 그룹 특정 조직/폴더/워크 스페이스  하위 포함 역할 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| resourceId | path | string | 예 | 조직/폴더/워크 스페이스 아이디 |
| userGroupId | path | string | 예 | 사용자 아이디 |
| resourceType | query | string | 아니오 | 디렉토리(자원) 종류 :: org / folder / workspace |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListReadRolesWithSubLayersSpecificUserGroupResponse` |

---

#### GET /user/access-control/resource/{resourceId}
**요약**: 특정 계층에서 역할 가진 사용자 검색
**Operation ID**: `getRoles`

**설명**: 파라미터 필독, 아직 정렬기능 안됨

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| resourceId | path | string | 예 | 자원 아이디 |
| resourceType | query | string | 아니오 | 자원 종류 :: workspace / folder |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserHavingRoleWithLocationResponse` |

---

#### GET /user/access-control/member/{memberId}
**요약**: 특정 멤버 상세 조회(계층 관계없이 가지는 역할 검색) 
**Operation ID**: `getRolesSpecificUser`

**설명**: 파라미터 필독

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| memberId | path | string | 예 | 사용자 아이디 / 그룹 아이디 |
| memberType | query | string | 아니오 | 멤버 종류 :: user / group |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseUserAccessControlResponse` |

---

#### GET /user/access-control/member/{memberId}/resource/{resourceId}
**요약**: 특정 멤버가 특정 계층에서 가지는 역할 검색
**Operation ID**: `getRolesSpecificUser_1`

**설명**: 파라미터 필독

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| resourceId | path | string | 예 | 자원 아이디 |
| resourceType | query | string | 아니오 | 자원 종류 :: workspace / folder |
| memberId | path | string | 예 | 사용자 아이디 / 그룹 아이디 |
| memberType | query | string | 아니오 | 사용자 종류 :: user / group |
| hasParents | query | boolean | 아니오 | 부모 계층까지 검색 여부 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserRoleWithLocation` |

---

### Management / Service-Catalog / Service-Catalog-Request

#### GET /svsr/{requestId}
**요약**: sr 진행 상태 조회 요청
**Operation ID**: `getRequestServiceCatalogDetail`

**설명**: requestId : 진행상황을 검색할 sr 아이디 name : 현재 진행 이름 , 
  progressTime : progress가 끝난 시간 
  step : 단계 
  

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| requestId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseGetRequestServiceCatalogDetailResponse` |

---

### Management / Solution

#### GET /solutions/{solutionId}
**요약**: 솔루션 조회 Solution
**Operation ID**: `findBySolutionId`

**설명**: 솔루션에 대한 상세

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| solutionId | path | string | 예 | 조회할 솔루션의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 솔루션 조회 성공 | */*: `ResponseSolution` |
| 204 | 솔루션 없음 | */*: `ResponseSolution` |

---

### Management / Service / Request

#### GET /services/requests/{serviceRequestId}
**요약**: 서비스 신청#white-api
**Operation ID**: `findServiceRequest`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceRequestId | path | integer | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 조회 성공 | */*: `ResponseServiceRequestResponse` |

---

#### GET /services/my-approvals/{serviceRequestId}
**요약**: 승인 처리 현황 상세#white-api
**Operation ID**: `findMyApprovalRequest`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceRequestId | path | integer | 예 | 서비스 신청 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 승인 처리 현황 상세 조회 성공 | */*: `ResponseMyApprovalRequestDetailResponse` |

---

### Management / Service-Catalog / Request-Of-Service

#### GET /service-objects/requests/{id}/logs
**요약**: 서비스 신청 로그 조회 API
**Operation ID**: `findServiceRequestLogsByRequestOfServiceObjectId`

**설명**: 서비스 신청 로그 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| srStatuses | query | array | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 로그 목록 조회 성공 | */*: `ResponseListServiceRequestLog` |
| 204 | 서비스 신청 로그 없음 | */*: `ResponseListServiceRequestLog` |

---

#### GET /service-objects/requests/type/{typeId}/folder/{folderId}/operation-codes/duplicates
**요약**: 서비스 신청 카테고리 중복 체크 API
**Operation ID**: `checkDuplicateOperationCode`

**설명**: 서비스 신청 타입을 조직과 연결 시에시 같은 신청 타입에 대한 중복 신청 체크

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| typeId | path | string | 예 |  |
| folderId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 타입 중복 신청 체크 성공 | */*: `ResponseBoolean` |

---

### Management / Service-Desk-Template / Template

#### GET /service-desk-templates/{serviceTemplateId}
**요약**: svd-서비스-템플릿 상세조회
**Operation ID**: `detail_1`

**설명**: svd-서비스-템플릿 상세조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| serviceTemplateId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 상세조회 성공 | */*: `ResponseServiceDeskTemplate` |
| 204 | 해당 svd-서비스-템플릿 없음 | */*: `ResponseServiceDeskTemplate` |

---

#### GET /service-desk-templates/{id}/requests
**요약**: svd-서비스-템플릿 카탈로그 배포 이력 조회
**Operation ID**: `findByServiceObjectIdAndStatus_1`

**설명**: svd-서비스-템플릿 카탈로그 배포 이력 조회 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |
| name | query | string | 아니오 |  |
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
| 200 | svd-서비스-템플릿 배포 이력 조회 성공 | */*: `ResponseListReadServiceObjectRecordResponse` |

---

#### GET /service-desk-templates/service-catalogs/{workspaceId}
**요약**: svd-서비스-템플릿 카탈로그 상세조회
**Operation ID**: `findCatalogDetail`

**설명**: svd-서비스-템플릿 카탈로그 상세조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 워크스페이스 그룹별 조회 성공 | */*: `ResponseServiceDeskCatalogDetailResponse` |
| 204 | 해당 필터에 대한 서비스-템플릿 없음 | */*: `ResponseServiceDeskCatalogDetailResponse` |

---

### Policy / Role-Deploy

#### GET /roles/deploy/{roleDeployId}
**요약**: 역할 배포 조회
**Operation ID**: `findRoleDeploy`

**설명**: 역할 배포 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| roleDeployId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 조회 성공 | */*: `ResponseRoleDeploy` |

---

#### GET /roles/deploy/{roleDeployId}/registrable-org
**요약**: 배포 가능한 조직 검색
**Operation ID**: `findConnectableOrgs`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| roleDeployId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListDeployConnectableOrg` |

---

### KTC / BOARD-API

#### GET /ppp/api/qna/{id}
**요약**: 일대일 문의 단건 조회 API
**Operation ID**: `getRequestBoardById`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseRequestBoardResponse` |

---

### Management / Menu

#### GET /menu/{id}
**요약**: 메뉴 상세 조회
**Operation ID**: `findMenuById`

**설명**: 메뉴 정보 상세 조회. 권한과 작업자가 검색된다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

#### GET /menu/portal/global/{globalMenuId}
**요약**: 관리자 포탈의 LNB 메뉴 조회#white-api
**Operation ID**: `findMenuBySolutionMenuAndUserId`

**설명**: 관리자 포탈 LNB 조회. 비공개인 메뉴나 사용자에게 허용되지 않은 메뉴는 제외한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 조회할 사용자의 아이디입니다. 게이트웨이에서 삽입됩니다. |
| globalMenuId | path | string | 예 | LLNB의 메뉴 아이디를 의미합니다. |
| userName | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListMenuForUserJson` |

---

#### GET /menu/global/{id}/check-selector
**요약**: 메뉴 식별자 중복 확인
**Operation ID**: `checkMenuSelector`

**설명**: 메뉴에서 사용될 수 있는 기능 목록 조회.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| selector | query | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

### Management / Dashboard

#### GET /log/work/{userId}
**요약**: 특정 계정 감사 로그 조회(관리자용)#white-api
**Operation ID**: `getApiUsageByUser`

**설명**: 특정 계정의 서비스 API 사용량을 조회한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | path | string | 예 |  |
| pageable | query | string | 예 |  |
| include-get | query | boolean | 아니오 |  |
| day | query | integer | 아니오 |  |
| monthStart | query | string | 아니오 |  |
| monthEnd | query | string | 아니오 |  |
| solution | query | string | 아니오 |  |
| tagIds | query | array | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListWorkLog` |

---

#### GET /log/access/{accountType}/{accountId}
**요약**: 특정 계정 접속 로그 조회
**Operation ID**: `getAccessLogByUser`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| accountType | path | string | 예 | 조회하고자 하는 사용자 유형. |
| accountId | path | string | 예 | 조회하고자 하는 userId. |
| day | query | integer | 예 | n일 간의 데이터 조회 |
| monthStart | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 지금으로부터 1년 전을 기본 값으로 함. |
| monthEnd | query | string | 아니오 | 시작 시간과 종료시간이 모두 비어있을 경우, 현재를 기본 값으로 함. |
| page | query | string | 예 | 페이지 번호 |
| size | query | string | 예 | 페이지 사이즈 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListAccessLog` |

---

#### GET /dashboard/org/cost/{orgId}
**요약**: 대시보드 조직 기준 비용 정보 조회 #white-api
**Operation ID**: `getOrgFinOpsCost`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 | 조직 ID |
| year | query | integer | 예 |  |
| month | query | integer | 예 |  |
| day | query | integer | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseDashOrgCostResponse` |

---

### KTC / HOME-API

#### GET /ktc/interface/service/{orgId}
**요약**: 조직 ID 기준 KTC Service 정보 조회i #white-api
**Operation ID**: `getKtcServiceOfOrgId`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseKtcRoot` |

---

### KTC / IAM-API

#### GET /ktc/interface/root/{ktcUniqueId}/iam/users
**요약**: KTC 전용 IAM 목록 제공 api#internal
**Operation ID**: `getIamUsers`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| ktcUniqueId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListKtcUser` |

---

### KTC / RESOURCE-API

#### GET /ktc/interface/root/{ktcUniqueId}/cancel-check
**요약**: Root 서비스 해지 가능 여부 조회. Third Party / Viola / Contrabass 통합 자원 조회로도 사용가능 #internal
**Operation ID**: `checkCancel`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| ktcUniqueId | path | string | 예 |  |
| containsDetail | query | boolean | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseKtcResourceResponse` |

---

### Management / IP Pool Physical

#### GET /ip-pool/{ipPoolId}/physicals
**요약**: IP Pool Physical 상세 조회
**Operation ID**: `findIpPoolByIpPoolId`

**설명**: IP Pool Physical 상세를 조회 한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| ipPoolId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | IP Pool Physical 상세 조회 성공 | */*: `ResponseIP Pool 상세 + 물리 IP 리스트` |

---

### Infra / Provider

#### GET /infra/{infraId}
**요약**: 루트 인프라 조회.(default : 하위 포함)
**Operation ID**: `findRootInfra`

**설명**: 루트 인프라 조회 API. 파라미터 추가입력에 따라 하위 인프라가 나오지 않게 할 수 있다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| infraId | path | string | 예 | root infra id |
| userId | header | string | 예 | gateway에서 입력된다. |
| status | query | integer | 아니오 | 조회할 인프라 폴더의 상태. 미입력시 1로 사용됨.  1 : active / 0 : inactive / -1 : 삭제 |
| option | query | string | 아니오 | 하위 인프라 조회 옵션. 미입력시 with-child로 사용됨.  no-child : 해당 루트 인프라만 조회(status 무시됨). with-child : 자식 포함 조회(하위 자식에 status 포함) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseInfraFolder` |
| 404 | MSTR-V1-0011 : 존재하지 않는 인프라 조회 시도 | */*: `ResponseInfraFolder` |
| 400 | MSTR-V1-0014 : 올바르지 않은 option값 입력. | */*: `ResponseInfraFolder` |

---

#### GET /infra/{infraId}/folder/{folderId}
**요약**: 인프라 폴더 상세 조회(=연결된 공급자들 조회)
**Operation ID**: `findInfraFolderResources`

**설명**: 특정 인프라 폴더의 리소스 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| infraId | path | string | 예 | root infra id |
| folderId | path | string | 예 | 조회할 폴더 id |
| page | query | integer | 예 | 페이지 번호 |
| size | query | integer | 예 | 페이지 사이즈 |
| sort | query | string | 예 | 정렬 기준 컬럼 |
| direction | query | string | 예 | 정렬 방향 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseInfraFolder` |
| 404 | MSTR-V1-0011 : 존재하지 않는 인프라 폴더 조회 시도 | */*: `ResponseInfraFolder` |

---

#### GET /infra/{infraId}/folder/{folderId}/check-exist-infra-name
**요약**: 이름 중복 체크 - Infra Folder 생성시 
**Operation ID**: `isDuplicatedName`

**설명**: 인프라 폴더 생성시 이름 중복 체크. 같은 부모 Id를 가지는 경우에만 중복 체크를 한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| infraId | path | string | 예 | root infra id |
| folderId | path | string | 예 | 부모의 id |
| name | query | string | 예 | 중복 체크할 이름 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0005 : 사용 가능한 이름입니다. | */*: `ResponseBoolean` |
| 409 | MSTR-V1-0006 : 이미 사용중인 이름입니다. | */*: `ResponseBoolean` |

---

#### GET /infra/provider/{providerId}
**요약**: 공급자 상세 조회
**Operation ID**: `findProvider`

**설명**: 공급자 상세 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 |  |
| 400 | MSTR-V1-0014 : 존재하지 않는 인프라 폴더 조회 시도 | */*: `ResponseProvider` |

---

#### GET /infra/provider/{providerId}/with-secret
**요약**: 공급자 상세 조회#internal
**Operation ID**: `findProviderWithSecret`

**설명**: 공급자 상세 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseProvider` |

---

#### GET /infra/provider/{providerId}/connections
**요약**: 공급자에 연결된 테넌트 목록 조회
**Operation ID**: `getConnectionsByProviderId`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 | 공급자 id |
| page | query | string | 예 | 페이지 번호 |
| size | query | string | 예 | 페이지 사이즈 |
| sort | query | string | 예 | 정렬 방식 기본값 : create_time,desc |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 |  |

---

#### GET /infra/connection/{connectionId}
**요약**: 특정 워크스페이스 연결 조회
**Operation ID**: `getConnection`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| connectionId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseWorkspaceConnection` |
| 404 | MSTR-V1-0011 : 해당 id의 연결이 존재하지 않음 | */*: `ResponseWorkspaceConnection` |

---

### Infra-Read

#### GET /infra/connections/{connectionIds}
**요약**: 워크스페이스 커넥션 목록 조회
**Operation ID**: `getConnectionsByIdList`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| connectionIds | path | array | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListWorkspaceConnection` |

---

### Board / Board

#### GET /boards/{id}
**요약**: 커뮤니티 게시글 상세 조회
**Operation ID**: `getBoardById`

**설명**: 커뮤니티 게시글 상세 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardResponse` |

---

#### GET /boards/{id}/download/{fileId}
**요약**: 커뮤니티 게시글 첨부파일 다운로드
**Operation ID**: `downloadBoardFile`

**설명**: 커뮤니티 게시글 첨부파일 다운로드

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| fileId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `string` |

---

### Board / Request Board

#### GET /boards/requests/{id}
**요약**: 일대일 문의 상세 조회
**Operation ID**: `getBoardById_1`

**설명**: 일대일 문의 상세 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseRequestBoardResponse` |

---

#### GET /boards/requests/{id}/download/{fileId}
**요약**: 일대일 문의 첨부파일 다운로드
**Operation ID**: `getRequestBoardFile`

**설명**: 일대일 문의 첨부파일 다운로드

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| fileId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `string` |

---

### Board / Request Board / Category

#### GET /boards/requests/categories/{id}
**요약**: 일대일 문의 카테고리 상세 조회
**Operation ID**: `getRequestBoardCategoryById`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseRequestBoardCategoryResponse` |

---

### Board / Category

#### GET /boards/categories/{id}
**요약**: 커뮤니티 게시글 카테고리 상세 조회
**Operation ID**: `getCategory`

**설명**: 커뮤니티 게시글 카테고리 상세 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardCategoryWithoutBoardResponse` |

---

### Board / Sub Category

#### GET /boards/categories/sub/{id}
**요약**: 커뮤니티 게시글 서브카테고리 상세 조회
**Operation ID**: `getCategory_1`

**설명**: 커뮤니티 게시글 서브카테고리 상세 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardSubCategoryWithoutBoardResponse` |

---

### Baton / Resource

#### GET /baton/resources/workspace/{workspaceId}
**요약**: 워크스페이스를 통한 바톤 리소스 조회
**Operation ID**: `findByWorkspaceId_1`

**설명**: 워크스페이스를 통한 바톤의 리소스에 대한 검색 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

#### GET /baton/resources/workspace/{workspaceId}/openstack/vm
**요약**: 워크스페이스 바톤 Openstack VM 리소스 조회
**Operation ID**: `findOpenstackVmByWorkspaceId`

**설명**: 해당 워크스페이스의 바톤의 리소스 중 Openstack VM에 대한 검색 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonOpenstackVm` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonOpenstackVm` |

---

#### GET /baton/resources/workspace/{workspaceId}/ncp/vm
**요약**: 워크스페이스 바톤 Ncp VM 리소스 조회
**Operation ID**: `findNcpVmByWorkspaceId`

**설명**: 해당 워크스페이스의 바톤의 리소스 중 Ncp VM에 대한 검색 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonNcpVm` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonNcpVm` |

---

#### GET /baton/resources/workspace/{workspaceId}/kubernetes/pods
**요약**: 워크스페이스 바톤 K8s pod 리소스 조회
**Operation ID**: `findKubernetesPodsByWorkspaceId`

**설명**: 해당 워크스페이스의 바톤의 리소스 중 K8s pod에 대한 검색 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonKubernetesPod` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonKubernetesPod` |

---

#### GET /baton/resources/folder/{folderId}
**요약**: 폴더 리소스 조회
**Operation ID**: `findByFolderId`

**설명**: 해당 폴더의 리소스에 대한 조회 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 아니오 |  |
| folderId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |
| includeSubFolder | query | boolean | 아니오 | 해당 폴더의 하위 폴더를 포함한 모든 폴더에 대한 자원 조회 여부. 미입력시 해당 폴더만 조회. provider ID와 함께 주어질시 합쳐져서 조회됨. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 바톤 리소스 조회 성공 | */*: `ResponseListBatonResource` |
| 204 | 바톤 리소스 없음 | */*: `ResponseListBatonResource` |

---

### Management / AI / Optimization

#### GET /ai/optimization/servers/{dayCount}
**요약**: 가상머신 별 최적화 가이드 조회
**Operation ID**: `findServers_1`

**설명**: 전체 가상머신에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| dayCount | path | integer | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 가상머신 별 최적화 가이드 조회 성공 | */*: `ResponseListAiVmOptimizationData` |
| 204 | 가상머신 별 최적화 가이드 없음 | */*: `ResponseListAiVmOptimizationData` |

---

### Management / AI / Optimization / MetricChart

#### GET /ai/optimization/servers/metric/{vmId}/{platformType}/{dayCount}
**요약**: 가상머신 별 최적화 가이드 메트릭 차트 조회
**Operation ID**: `findServerMetric`

**설명**: 메트릭 차트 데이터 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| vmId | path | string | 예 |  |
| platformType | path | string | 예 |  |
| dayCount | path | integer | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 메트릭 차트 데이터 조회 성공 | */*: `ResponseListMetricChartData` |
| 204 | 메트릭 차트 데이터 조회 없음 | */*: `ResponseListMetricChartData` |

---

### Management / AI / AnomalyDetection

#### GET /ai/anomaly-detection/servers/{dayCount}
**요약**: 가상머신 별 이상탐지 목록 조회
**Operation ID**: `findVmAnomalyDetectionList`

**설명**: 전체 가상머신에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| dayCount | path | integer | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 가상머신 별 이상탐지 목록 조회 성공 | */*: `ResponseListAiVmAnomalyDetectionData` |
| 204 | 가상머신 별 이상탐지 목록 없음 | */*: `ResponseListAiVmAnomalyDetectionData` |

---

### Management / AI / AnomalyDetection / Top5

#### GET /ai/anomaly-detection/servers/top5/{dayCount}
**요약**: 가상머신 별 이상탐지 Top5 조회
**Operation ID**: `findVmAnomalyDetectionTop5`

**설명**: 전체 가상머신에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| dayCount | path | integer | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 가상머신 별 이상탐지 Top5 조회 성공 | */*: `ResponseListAiVmAnomalyDetectionTop5Data` |
| 204 | 가상머신 별 이상탐지 Top5 없음 | */*: `ResponseListAiVmAnomalyDetectionTop5Data` |

---

### Management / AI / AnomalyDetection / AnomalyChart

#### GET /ai/anomaly-detection/servers/chart/{vmId}/{platformType}/{metricName}/{dayCount}/{intervalType}
**요약**: 가상머신 별 이상탐지 메트릭 차트 조회
**Operation ID**: `findVmAnomalyDetectionMetricChart`

**설명**: 가상머신 별 이상탐지 메트릭 차트 데이터 조회

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| vmId | path | string | 예 |  |
| platformType | path | string | 예 |  |
| metricName | path | string | 예 |  |
| dayCount | path | integer | 예 |  |
| intervalType | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 가상머신 별 이상탐지 메트릭 차트 데이터 조회 성공 | */*: `ResponseListAnomalyDetectionChartData` |
| 204 | 가상머신 별 이상탐지 메트릭 차트 데이터 조회 없음 | */*: `ResponseListAnomalyDetectionChartData` |

---

### Admin / Access-Control

#### GET /admin/access-control/{adminId}/roles
**요약**: 관리자가 가진 역할 목록 조회
**Operation ID**: `readAdminRolesByAdminId`

**설명**: 파라미터 필독, 아직 정렬기능 안됨

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| adminId | path | string | 예 | 관리자 아이디 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListReadAdminRolesByAdminIdResponse` |

---

#### GET /admin/access-control/{adminId}/group/roles
**요약**: 관리자 그룹이 가진 역할 목록 조회
**Operation ID**: `readAdminGroupRolesByAdminGroupId`

**설명**: 파라미터 필독, 아직 정렬기능 안됨

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| adminId | path | string | 예 | 관리자 아이디 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListReadAdminGroupRolesByAdminGroupIdResponse` |

---

#### GET /admin/access-control/resource/{resourceId}
**요약**: 특정 계층에서 역할 가진 관리자 검색
**Operation ID**: `getAdminRolesByFolderId`

**설명**: 파라미터 필독, 아직 정렬기능 안됨

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| resourceId | path | string | 예 | 자원 아이디(=folerId) |
| resourceType | query | string | 아니오 | 추후 추가될 수 있으나, 현재는 folder로 고정. 자원 종류 :: folder |
| pageable | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserHavingRoleWithLocationResponse` |

---

#### GET /admin/access-control/member/{memberId}/resource/{resourceId}
**요약**: 특정 멤버가 특정 계층에서 가지는 역할 검색
**Operation ID**: `getRoleWithLocationAndUser`

**설명**: 파라미터 필독

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| resourceId | path | string | 예 | 자원 아이디 |
| resourceType | query | string | 아니오 | 자원 종류 :: folder (현재는 folder로 고정) |
| memberId | path | string | 예 | 사용자 아이디 / 그룹 아이디 |
| memberType | query | string | 아니오 | 사용자 종류 :: user / group |
| hasParents | query | boolean | 아니오 | 부모 계층까지 검색 여부. 현재는 관리자 폴더는 0depth 1개 뿐이므로 관계없이 일정함. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseListUserRoleWithLocation` |

---

## 관련 데이터 모델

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

### ResponseWorkflow
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Workflow` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseUserDetailResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `UserDetailResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseUserGroup
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `UserGroup` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseTag
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Tag` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseReleaseNote
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ReleaseNote` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseServicePreset
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServicePreset` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseServiceObject
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceObject` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseRequestOfServiceObject
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RequestOfServiceObject` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseServiceCatalog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceCatalog` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseRole
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Role` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponsePlatform
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Platform` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseFolderResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `FolderResponse` | 아니오 |  |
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

### ResponseReadEndpointDetailResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ReadEndpointDetailResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseCategory
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Category` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseAuthority
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Authority` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseApprovalLine
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ApprovalLine` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseAdminGroup
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `AdminGroup` | 아니오 |  |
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

### ResponseListRoleDetailInOrgResponse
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

### ResponseListTenantDetailInWorkspaceResponse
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

### ResponseListUserHavingRoleWithLocationResponse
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

### ResponseListReadUserGroupByUserIdResponse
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

### ResponseListReadRolesWithSubLayersSpecificUserResponse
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

### ResponseListReadRolesWithSubLayersSpecificUserGroupResponse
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

### ResponseUserAccessControlResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `UserAccessControlResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListUserRoleWithLocation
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

### ResponseGetRequestServiceCatalogDetailResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `GetRequestServiceCatalogDetailResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseSolution
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Solution` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseServiceRequestResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceRequestResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseMyApprovalRequestDetailResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `MyApprovalRequestDetailResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServiceObjectInServiceCatalog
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

### ResponseListReadServiceObjectRecordResponse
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

### ResponseMapStringString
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

### ResponseListServiceRequestCommentResponse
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

### ResponseServiceDeskTemplate
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceDeskTemplate` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseServiceDeskCatalogDetailResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceDeskCatalogDetailResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListFolderInServiceCatalogResponse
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

### ResponseRoleDeploy
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RoleDeploy` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListDeployConnectableOrg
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

### ResponseRequestBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RequestBoardResponse` | 아니오 |  |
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

### ResponseListWorkspaceDetailInOrgResponse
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

### ResponseListUserDetailInOrgResponse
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

### ResponseListUserGroupDetailInOrgResponse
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

### ResponseMenu
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Menu` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListMenuForUserJson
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

### ResponseKtcRoot
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `KtcRoot` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListKtcUser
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

### ResponseKtcResourceResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `KtcResourceResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseIP Pool 상세 + 물리 IP 리스트
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `IP Pool 상세 + 물리 IP 리스트` | 아니오 |  |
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

### ResponseProvider
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Provider` | 아니오 |  |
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

### ResponseListSyncEndpointLogResponse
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

### ResponseDashOrgCostResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `DashOrgCostResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `BoardResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseRequestBoardCategoryResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RequestBoardCategoryResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseBoardCategoryWithoutBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `BoardCategoryWithoutBoardResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseBoardSubCategoryWithoutBoardResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `BoardSubCategoryWithoutBoardResponse` | 아니오 |  |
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

### ResponseListBatonOpenstackVm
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

### ResponseListBatonNcpVm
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

### ResponseListBatonKubernetesPod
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

### ResponseListReadConnectedRolesResponse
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

### ResponseListAiVmOptimizationData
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

### ResponseListMetricChartData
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

### ResponseListAiVmAnomalyDetectionData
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

### ResponseListAiVmAnomalyDetectionTop5Data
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

### ResponseListAnomalyDetectionChartData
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

### ResponseListReadAdminGroupByAdminIdResponse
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

### ResponseListReadAdminRolesByAdminIdResponse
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

### ResponseListReadAdminGroupRolesByAdminGroupIdResponse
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

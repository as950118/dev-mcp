# 삭제 API

**설명**: 데이터를 삭제하는 API들
**총 API 수**: 54개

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

#### DELETE /workspaces/{workspaceId}
**요약**: 워크스페이스 삭제
**Operation ID**: `deleteWorkspace`

**설명**: 워크스페이스 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0003 : 삭제 완료 | */*: `ResponseWorkspace` |
| 404 | MSTR-V1-0011 : 워크스페이스가 존재하지 않습니다. | */*: `ResponseWorkspace` |

---

### Management / Workflow

#### DELETE /workflows/{id}
**요약**: 워크플로우 삭제
**Operation ID**: `deleteWorkflow`

**설명**: 하나의 워크플로우에 대한 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 워크플로우의 아이디 |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 작업 성공 | */*: `ResponseWorkflow` |
| 204 | 해당 필터에 대한 결과 없음 | */*: `ResponseWorkflow` |

---

### User / Management

#### DELETE /user/{targetId}
**요약**: 사용자 삭제
**Operation ID**: `deleteUser`

**설명**: 이 API는 시스템에서 사용자를 삭제하기 위한 엔드포인트입니다.<br/>지정된 ID의 사용자 계정을 시스템에서 제거합니다.<br/>주의)<br/>1. 사용자 삭제 시 해당 계정과 관련된 모든 정보가 함께 삭제됩니다

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| targetId | path | string | 예 | 사용자 식별자(UUID) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용자 삭제 성공 | */*: `ResponseVoid` |
| 400 | 사용자 삭제 유효성 검사 실패(이메일, 전화번호, 비밀번호, 조직 등) | */*: `ResponseVoid` |

---

### User / Group

#### DELETE /user/group/{groupId}
**요약**: 사용자 그룹 삭제
**Operation ID**: `deleteUserGroup`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupId | path | string | 예 |  |
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 삭제 성공 | */*: `ResponseString` |

---

### Management / Service-Catalog / Tag

#### DELETE /tags/{id}
**요약**: tag 삭제
**Operation ID**: `deleteTag`

**설명**: tag에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 삭제할 tag의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | tag 삭제 성공 | */*: `ResponseTag` |
| 204 | 해당 필터에 대한 tag 없음 | */*: `ResponseTag` |

---

#### DELETE /tags/{tagId}/service-objects/{serviceObjectId}
**요약**: 서비스-오브젝트-tag 삭제
**Operation ID**: `deleteTagInServiceObject`

**설명**: 서비스-오브젝트-tag에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| tagId | path | string | 예 |  |
| serviceObjectId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트-tag 삭제 성공 | */*: `ResponseTagInServiceObject` |
| 204 | 해당 필터에 대한 서비스-오브젝트-tag 없음 | */*: `ResponseTagInServiceObject` |

---

### Management / Support-Center / Release-Note

#### DELETE /support/release-note/{id}
**요약**: 릴리즈 노트 삭제#internal
**Operation ID**: `reqDeleteReleaseNote`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseVoid` |

---

### Management / Service-Catalog / Service-Request-Comment

#### DELETE /service-request-comments/{id}
**요약**: 서비스 신청 댓글 삭제
**Operation ID**: `deleteComment`

**설명**: 서비스 신청 댓글 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

### Management / Service-Catalog / Object

#### DELETE /service-objects/{id}
**요약**: 서비스-오브젝트 삭제
**Operation ID**: `deleteServiceObject`

**설명**: 서비스-오브젝트에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 삭제할 서비스-오브젝트의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트 삭제 성공 | */*: `ResponseServiceObject` |
| 204 | 해당 필터에 대한 서비스-오브젝트 없음 | */*: `ResponseServiceObject` |

---

#### DELETE /service-approver/service-object-approver
**요약**: 서비스 오브젝트 결재자 삭제 API
**Operation ID**: `deleteApproverInServiceObjectApprover`

**설명**: 특정 서비스 오브젝트와 조직에 매핑된 결재자 전체 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceObjectId | query | string | 예 |  |
| orgId | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

#### DELETE /service-objects/{serviceObjectId}/tag/{tagId}
**요약**: 서비스-오브젝트-카테고리 삭제
**Operation ID**: `deleteTagInServiceObject_1`

**설명**: 서비스-오브젝트-카테고리 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| serviceObjectId | path | string | 예 |  |
| tagId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트-카테고리 삭제 성공 | */*: `ResponseTagInServiceObject` |
| 204 | 해당 필터에 대한 서비스-오브젝트-카테고리 없음 | */*: `ResponseTagInServiceObject` |

---

### Management / Service-Catalog / Request-Of-Service-Object

#### DELETE /service-objects/requests/{id}
**요약**: 서비스 신청 삭제
**Operation ID**: `deleteRequestOfServiceObject`

**설명**: 서비스 신청에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 삭제할 서비스 신청의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 삭제 성공 | */*: `ResponseRequestOfServiceObject` |
| 204 | 해당 필터에 대한 서비스 신청 없음 | */*: `ResponseRequestOfServiceObject` |

---

### Management / Service-Catalog / Request-Of-Service

#### DELETE /service-objects/requests/type/{id}
**요약**: 서비스 신청 카테고리 삭제 API
**Operation ID**: `deleteRequestOfServiceType`

**설명**: 서비스 신청 타입의 삭제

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
| 200 | 서비스 신청 타입 삭제 성공 | */*: `ResponseRequestOfServiceType` |

---

#### DELETE /service-approver/service-type-approver
**요약**: 서비스 타입 결재자 삭제 API
**Operation ID**: `deleteApproverInServiceTypeApprover`

**설명**: 특정 서비스 타입에 매핑된 결재자 전체 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceTypeId | query | string | 예 |  |
| orgId | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

### Management / Service-Desk-Template / Template

#### DELETE /service-desk-templates
**요약**: svd-서비스-템플릿 삭제
**Operation ID**: `deleteServiceTemplates`

**설명**: svd-서비스-템플릿 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 삭제 성공 | */*: `ResponseListServiceDeskTemplate` |
| 204 | 해당 svd-서비스-템플릿 없음 | */*: `ResponseListServiceDeskTemplate` |

---

### Management / Service-Catalog / Catalog

#### DELETE /service-catalogs/{id}
**요약**: 서비스-카탈로그 삭제
**Operation ID**: `deleteServiceCatalog`

**설명**: 서비스-카탈로그에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 삭제할 서비스-카탈로그의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 삭제 성공 | */*: `ResponseServiceCatalog` |
| 204 | 해당 필터에 대한 서비스-카탈로그 없음 | */*: `ResponseServiceCatalog` |

---

#### DELETE /categories/{id}
**요약**: 카테고리 삭제
**Operation ID**: `deleteCategory`

**설명**: 카테고리에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 카테고리 삭제 성공 | */*: `ResponseCategory` |
| 204 | 해당 필터에 대한 카테고리 없음 | */*: `ResponseCategory` |

---

#### DELETE /service-catalogs/{id}/service-objects/{serviceObjectId}
**요약**: 서비스-오브젝트와 서비스-카탈로그 관계 삭제
**Operation ID**: `deleteServiceObjectInServiceCatalog`

**설명**: 하나의 서비스-카탈로그에 속하는 하나의 서비스-오브젝트 관계 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 삭제할 서비스-카탈로그의 id |
| serviceObjectId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 삭제 성공 | */*: `ResponseServiceObjectInServiceCatalog` |
| 204 | 해당 필터에 대한 서비스-카탈로그 없음 | */*: `ResponseServiceObjectInServiceCatalog` |

---

### Policy / Role

#### DELETE /roles/{roleId}
**요약**: 역할 삭제
**Operation ID**: `deleteRole`

**설명**: 역할에 대한 삭제 기능. force 사용시 배포 여부에 관계없이 삭제. 추후 사용예정.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| roleId | path | string | 예 | 삭제할 역할의 id |
| force | query | boolean | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 삭제 성공 | */*: `ResponseRole` |
| 204 | 해당 필터에 대한 역할 없음 | */*: `ResponseRole` |

---

### Policy / Role-Deploy

#### DELETE /roles/deploy/{deployId}
**요약**: 역할 배포 삭제
**Operation ID**: `deleteRoleDeploy`

**설명**: 역할 배포 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| deployId | path | string | 예 |  |
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 삭제 성공 | */*: `ResponseRoleDeploy` |

---

### Provider / Provider Navigator

#### DELETE /provider-navigator
**요약**: 네비게이터 삭제 #white-api
**Operation ID**: `deleteProviderNavigator`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `object` |

---

#### DELETE /provider-navigator/bookmark
**요약**: 네비게이터 즐겨찾기 삭제2 #white-api
**Operation ID**: `deleteProviderNavigatorBookmark`

**설명**: 1. 기존처럼 id와 sub를 따로 보내서도 작동하나 , 같이 보내게 됬을경우 두조건에 모두 충족됬을때만 즐겨찾기가 해제가됩니다. 

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 삭제성공 | */*: `Response` |

---

#### DELETE /provider-navigator/bookmark/providerSub/{providerSubId}
**Operation ID**: `deleteProviderNavigatorBookmarkByProviderSub`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerSubId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

### Platform-Read

#### DELETE /platforms/{id}
**요약**: 플렛폼 삭제
**Operation ID**: `deletePlatform`

**설명**: 플렛폼에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 플렛폼 삭제 성공 | */*: `ResponsePlatform` |
| 204 | 해당 필터에 대한 플렛폼 없음 | */*: `ResponsePlatform` |

---

### Management / Org-Resource / Org

#### DELETE /org/{orgId}
**요약**: 조직 삭제
**Operation ID**: `deleteOrg`

**설명**: 조직을 삭제한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 사용자 ID. Gateway로부터 전달받는다. |
| orgId | path | string | 예 | 조직 ID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 폴더 삭제 완료 | */*: `ResponseFolderResponse` |
| 400 | 존재하지 않는 조직을 삭제시도함 | */*: `Response` |

---

#### DELETE /org/{id}/service-catalogs/{serviceCatalogId}
**요약**: 서비스-카탈로그 조직 배포 취소
**Operation ID**: `deleteServiceCatalogInFolder`

**설명**: 조직에 배포된 서비스-카탈로그를 배포 취소합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| serviceCatalogId | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 조직 배포 취소 완료 | */*: `ResponseFolderInServiceCatalog` |

---

### Management / Org-Resource / Folder

#### DELETE /org/{orgId}/folder/{folderId}
**요약**: 폴더 삭제
**Operation ID**: `deleteFolder`

**설명**: 폴더를 삭제한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| folderId | path | string | 예 | 폴더 ID |
| userId | header | string | 예 | 사용자 ID. Gateway로부터 전달받는다. |
| orgId | path | string | 예 | 조직 ID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 폴더 삭제 완료 | */*: `ResponseFolderResponse` |
| 400 | 존재하지 않는 폴더 | */*: `Response` |

---

### Management / Menu

#### DELETE /menu/{menuId}
**요약**: 메뉴 삭제
**Operation ID**: `deleteMenu`

**설명**: status는 비공개로 설정되며, 기본 동작 기능은 미입력시 기본 기능을 따른다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| menuId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

### interface-hub-test / admin

#### DELETE /interface/hub/admin/{userId}
**요약**: 운영자 삭제 #internal
**Operation ID**: `getUserBySearchDelete`

**설명**: 운영자 목록 조회 허브 API

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 운영자 삭제 성공 | */*: `ResponseString` |

---

### Infra / Provider

#### DELETE /infra/{rootInfraId}
**요약**: Root Infra 삭제
**Operation ID**: `deleteRootInfra`

**설명**: 루트 인프라를 삭제한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| rootInfraId | path | string | 예 | Root Infra의 ID |
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0003 : 삭제 완료 | */*: `ResponseInfraFolder` |
| 404 | MSTR-V1-0014 : 폴더를 찾을 수 없음 | */*: `Response` |
| 400 | MSTR-V1-0015 : 폴더에 하위 폴더가 존재함 | */*: `Response` |

---

#### DELETE /infra/{rootInfraId}/folder/{folderId}
**요약**: Infra FolderResponse 삭제
**Operation ID**: `deleteInfraFolder`

**설명**: 인프라 폴더를 삭제한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| rootInfraId | path | string | 예 | Root Infra의 ID |
| folderId | path | string | 예 | Infra Folder의 ID |
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0003 : 삭제 완료 | */*: `ResponseInfraFolder` |
| 404 | MSTR-V1-0014 : 폴더를 찾을 수 없음 | */*: `Response` |
| 400 | MSTR-V1-0015 : 폴더에 하위 폴더가 존재함 | */*: `Response` |

---

#### DELETE /infra/{rootInfraId}/folder/{folderId}/provider/{providerId}
**요약**: 공급자 연결 해제
**Operation ID**: `deleteProvider`

**설명**: 공급자를 연결 해제한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 | provider의 ID. 다른 path variable은 실제로 사용되는 값은 아니다. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0002 : 연결 해제 완료 | */*: `ResponseVoid` |
| 400 | MSTR-V1-0010 : 밸리데이션이 되지 않고 된 요청일 때 발생하는 예외입니다. | */*: `Response` |
| 404 | MSTR-V1-0011 : 삭제할 공급자가 없음 | */*: `Response` |

---

#### DELETE /infra/provider/{providerId}/tenant/{tenantId}
**요약**: 테넌트 연결 해제 #Internal
**Operation ID**: `deleteTenantConnection`

**설명**: ci/cd 등 각종 테넌트 연결 해제. 내부통신만 지원하는 api입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 |  |
| tenantId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 연결 해제 완료 | */*: `ResponseString` |

---

#### DELETE /infra/workspace-connection
**요약**: 워크스페이스 / 공급자 연결 해제(NCP용)
**Operation ID**: `deleteWorkspaceConnectionByTenantId`

**설명**: 테넌트 해지

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| tenantId | query | string | 예 |  |
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListWorkspaceConnection` |

---

#### DELETE /infra/workspace-connection/{workspaceConnectionId}
**요약**: 워크스페이스 / 공급자 연결 해제
**Operation ID**: `deleteWorkspaceConnection`

**설명**: 테넌트 해지

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| workspaceConnectionId | path | string | 예 |  |
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseWorkspaceConnection` |

---

### Policy / Endpoint

#### DELETE /endpoints/{endpointId}
**요약**: 엔드포인트 삭제
**Operation ID**: `deleteEndpoint`

**설명**: 엔드포인트에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| endpointId | path | string | 예 | 삭제할 엔드포인트의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 삭제 성공 | */*: `ResponseEndpoint` |
| 204 | 해당 필터에 대한 엔드포인트 없음 | */*: `ResponseEndpoint` |

---

### Board / Board

#### DELETE /boards/{boardId}
**요약**: 커뮤니티 게시글 삭제
**Operation ID**: `deleteBoard`

**설명**: 커뮤니티 게시글 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| boardId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

#### DELETE /boards/{boardId}/orgs
**요약**: 커뮤니티 게시글 조직 배포 정보 삭제
**Operation ID**: `deleteBoardInOrg`

**설명**: 커뮤니티 게시글 조직 배포 정보 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| boardId | path | string | 예 |  |
| orgIdList | query | array | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

#### DELETE /boards/orgs/{orgId}
**요약**: 조직 내 커뮤니티 게시글 삭제
**Operation ID**: `deleteByOrgId`

**설명**: 조직 내 커뮤니티 게시글 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| orgId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

### Board / Category

#### DELETE /boards/categories/{categoryId}
**요약**: 커뮤니티 게시글 카테고리 삭제
**Operation ID**: `deleteBoardCategory`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| categoryId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

### Board / Sub Category

#### DELETE /boards/categories/sub/{subCategoryId}
**요약**: 커뮤니티 게시글 서브 카테고리 삭제
**Operation ID**: `deleteBoardSubCategory`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| subCategoryId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoolean` |

---

### Policy / Authority / Authority

#### DELETE /authorities/{authorityId}
**요약**: 권한 삭제
**Operation ID**: `deleteAuthority`

**설명**: 권한에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| authorityId | path | string | 예 | 삭제할 ㄱ권한의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 권한 삭제 성공 | */*: `ResponseAuthority` |

---

### Admin / Management

#### DELETE /admin/{targetId}
**요약**: 관리자 삭제
**Operation ID**: `deleteAdmin`

**설명**: 이 API는 시스템에서 관리자 계정을 삭제할 때 사용하는 엔드포인트입니다.<br/>지정된 ID의 관리자 계정을 시스템에서 제거합니다.<br/>주의)<br/>1. 관리자 삭제 시 해당 계정과 관련된 모든 정보가 함께 삭제됩니다<br/>2. 필수 시스템 관리자는 삭제할 수 없습니다

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 요청한 관리자 식별자(UUID) |
| targetId | path | string | 예 | 삭제할 관리자 식별자(UUID) |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 관리자 삭제 성공 | */*: `ResponseVoid` |
| 400 | 관리자 삭제 유효성 검사 실패(이메일, 전화번호, 비밀번호, 조직 등) | */*: `ResponseVoid` |

---

### Admin / Group

#### DELETE /admin/group/{groupId}
**요약**: 사용자 그룹 삭제
**Operation ID**: `deleteUserGroup_1`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupId | path | string | 예 |  |
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 삭제 성공 | */*: `ResponseString` |

---

### Access Control / Access Control

#### DELETE /acl/{id}
**요약**: Access Control CIDR 삭제
**Operation ID**: `deleteAccessControl`

**설명**: 접근 허용 할 CIDR을 삭제합니다.</br>


**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 | 삭제 할 CIDR ID |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | CIDR 삭제 성공 |  |

---

#### DELETE /acl
**요약**: Access Control CIDR 다중 삭제
**Operation ID**: `deleteAccessControlList`

**설명**: 접근 허용 할 CIDR 다중 삭제합니다.</br>


**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | CIDR 다중 삭제 성공 |  |

---

### User / Access-Control

#### DELETE /user/access-control
**요약**: 사용자 / 그룹 접근제어 삭제
**Operation ID**: `takeRole`

**설명**: deployedRoleList는 (다중) 삭제에 사용된다. 단순 삭제만 하고싶을 때 사용한다. 주의사항 : 여기서 할당되는 역할은 조직에 배포된 역할을 의미함.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseString` |

---

### Management / Service-Preset / Presets

#### DELETE /service-presets
**요약**: 서비스-프리셋 삭제
**Operation ID**: `deleteServicePresets`

**설명**: 서비스-프리셋 삭제

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-프리셋과 프리셋 항목 삭제 성공 | */*: `ResponseListServicePreset` |
| 204 | 서비스-프리셋과 프리셋 항목 없음 | */*: `ResponseListServicePreset` |

---

### Management / Service-Catalog / Request-Of-Service-Object / Work-Flow

#### DELETE /service-objects/requests/{requestOfServiceObjectId}/workflow/{workflowId}
**요약**: 서비스-카탈로그-요청-워크플로우 삭제
**Operation ID**: `deleteWorkflowInRequestOfServiceObject`

**설명**: 서비스-카탈로그-요청-워크플로우에 대한 삭제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| requestOfServiceObjectId | path | string | 예 |  |
| workflowId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그-요청-워크플로우 삭제 성공 | */*: `ResponseWorkflowInRequestOfServiceObject` |
| 204 | 해당 필터에 대한 서비스-카탈로그-요청-워크플로우 없음 | */*: `ResponseWorkflowInRequestOfServiceObject` |

---

### Admin / Access-Control

#### DELETE /admin/access-control
**요약**: 관리자 / 관리자 그룹 접근제어 삭제
**Operation ID**: `takeRole_1`

**설명**: 사용자와는 달리, 역할을 직접적으로 할당받는다. (관리자에는 배포라는 개념이 없음)

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseString` |

---

### Management / IP Pool Physical

#### DELETE /ip-pool/physicals/{ipPoolPhysicalId}
**요약**: IP Pool Physical 삭제
**Operation ID**: `deleteById`

**설명**: IP Pool Physical 레코드를 삭제합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| ipPoolPhysicalId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 삭제 완료. | */*: `ResponseObject` |

---

### KTC / RESOURCE-API

#### DELETE /ktc/interface/root/{ktcUniqueId}/cancel
**요약**: Root 서비스 해지 #internal
**Operation ID**: `cancel`

**설명**: 계정은 keycloak에서 제거, 조직관련 데이터는 모두 삭제, 사용자 정보는 일정기간 보관, 

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| ktcUniqueId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

### Management / Ip-Pool

#### DELETE /ip-pool/{ipPoolId}
**요약**: IP Pool 삭제
**Operation ID**: `deleteIpPool`

**설명**: IP Pool 을 삭제한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| ipPoolId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | IP Pool 삭제 성공 | */*: `ResponseBoolean` |

---

#### DELETE /ip-pool/provider/{providerId}
**요약**: Provider ID 기준 IP Pool 삭제
**Operation ID**: `deleteIpPoolsByProviderId`

**설명**: 해당 Provider ID 기준으로 IP Pool들을 삭제한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 삭제 성공 | */*: `ResponseVoid` |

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

### ResponseVoid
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

### ResponseString
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | string | 아니오 | DATA |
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

### ResponseRequestOfServiceType
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RequestOfServiceType` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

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

### ResponseEndpoint
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `Endpoint` | 아니오 |  |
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

### AssignRoleCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| userId | string | 아니오 | 역할을 부여할 사용자 id. userGroupId와 동시 입력될 수 없음 |
| userGroupId | string | 아니오 | 역할을 부여할 사용자 그룹 id. userId와 동시 입력될 수 없음 |
| folderId | string | 아니오 | 역할을 부여할 folder id. workspace와 동시 입력될 수 없음 |
| workspaceId | string | 아니오 | 역할을 부여할 workspace id. folder와 동시 입력될 수 없음 |
| roleDeployedIds | `string[]` | 아니오 | 역할 id 목록. |

---

### ResponseTagInServiceObject
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `TagInServiceObject` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListServicePreset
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

### ResponseWorkflowInRequestOfServiceObject
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `WorkflowInRequestOfServiceObject` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseServiceObjectInServiceCatalog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceObjectInServiceCatalog` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### DeleteProviderNavigatorBookmarkRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| globalMenuId | string | 아니오 |  |
| providerId | string | 아니오 |  |
| providerSub | string | 아니오 |  |

---

### ResponseFolderInServiceCatalog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `FolderInServiceCatalog` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### AssignAdminRoleCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| adminId | string | 아니오 | 역할을 부여할 사용자 id. userGroupId와 동시 입력될 수 없음 |
| adminGroupId | string | 아니오 | 역할을 부여할 사용자 그룹 id. userId와 동시 입력될 수 없음 |
| folderId | string | 아니오 | 역할을 부여할 folder id (현재는 조직 id와 동의어이다.) |
| roleIds | `string[]` | 아니오 | 역할 id 목록. |

---

### ResponseObject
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

# 수정 API

**설명**: 기존 데이터를 수정하는 API들
**총 API 수**: 73개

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

#### PUT /workspaces/{workspaceId}
**요약**: 워크스페이스 수정
**Operation ID**: `putWorkspace`

**설명**: 워크스페이스 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `Workspace`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseWorkspace` |

---

### Management / Workflow

#### PUT /workflows/{id}
**요약**: 워크플로우 수정
**Operation ID**: `putWorkflow`

**설명**: 하나의 워크플로우에 대한 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 워크플로우의 아이디 |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `WorkflowCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 작업 성공 | */*: `ResponseWorkflow` |

---

### User / Management

#### PUT /user/{userId}/status
**요약**: 사용자 상태 변경
**Operation ID**: `updateStatus`

**설명**: 사용자 상태 변경. WAIT(승인 대기), ACTIVE(사용), LOCKED(잠김), DELETED(탈퇴), BLOCKED(차단)

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserStatusCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseVoid` |

---

#### PUT /user/{userId}/reset-password
**요약**: 사용자 비밀번호 변경
**Operation ID**: `updateUserPassword`

**설명**: 비밀번호 변경

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `PasswordWrapper`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseVoid` |

---

#### PUT /user/{targetId}
**요약**: 사용자 수정
**Operation ID**: `updateUser`

**설명**: 이 API는 기존 사용자의 정보를 수정하기 위한 엔드포인트입니다.<br/>이름, 이메일, 연락처 등의 사용자 정보를 업데이트할 수 있습니다.<br/>주의)<br/>1. 입력안된 서브 정보(팀,사번 등등)들은 null로 변경되므로 주의.<br/>2. 비밀번호, 조직은 수정불가

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| targetId | path | string | 예 | 수정될 사용자 식별자(UUID) |
| userId | header | string | 예 | 수정 요청한 사용자 식별자(UUID) |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용자 수정 성공 | */*: `ResponseUser` |
| 400 | 사용자 수정 유효성 검사 실패(이메일, 전화번호, 비밀번호, 조직 등) | */*: `ResponseUser` |

---

#### PUT /user/org/{userId}
**요약**: 사용자 최초 조직 할당
**Operation ID**: `insertOrg`

**설명**: 사용자 정보를 수정하지 않고, 오직 사용자 최초 조직을 할당하는 API입니다. 키클락 api 호출 하도록 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| userId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseVoid` |

---

#### PUT /admin/{id}/status
**요약**: 사용자 상태 변경
**Operation ID**: `updateStatus_1`

**설명**: 사용자 상태 변경. WAIT(승인 대기), ACTIVE(사용), LOCKED(잠김)

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserStatusCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseVoid` |

---

### User / Group

#### PUT /user/group/{groupId}
**요약**: 사용자 그룹 수정
**Operation ID**: `updateUserGroup`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupId | path | string | 예 |  |
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserUpdateGroupCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 수정 성공 | */*: `ResponseUserGroup` |

---

### Management / Service-Catalog / Tag

#### PUT /tags/{id}
**요약**: Tag 생성
**Operation ID**: `putTag`

**설명**: Tag에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 tag의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `TagCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | tag 수정 성공 | */*: `ResponseTag` |

---

### Management / Service-Catalog / Service-Catalog-Request

#### PUT /svsr/status/{id}
**요약**: 서비스카탈로그 sr 상태 변경 
**Operation ID**: `changeStatus`

**설명**: 0 = 대기 / wait

1= 승인 / request
2= 진행 / run
3= 실패 / fail

4= 완료 / success
5= 반려 / companion

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| status | query | integer | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseObject` |

---

### Management / Support-Center / Release-Note

#### PUT /support/release-note/{id}
**요약**: 릴리즈 노트 수정#internal
**Operation ID**: `reqModifyReleaseNote`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |
| releaseNote | query | string | 아니오 | 릴리즈 노트 정보 |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ReleaseNoteCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseReleaseNote` |

---

### management / Solution

#### PUT /solutions/{solutionId}/status
**요약**: 솔루션 수정
**Operation ID**: `putSolution`

**설명**: 솔루션에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| solutionId | path | string | 예 | 수정할 솔루션의 id |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 솔루션 수정 성공 | */*: `ResponseSolution` |

---

### Management / Service-Catalog / Service-Request-Comment

#### PUT /service-request-comments/{id}
**요약**: 서비스 신청 댓글 수정
**Operation ID**: `updateComment`

**설명**: 서비스 신청 댓글 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateServiceRequestCommentRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseServiceRequestCommentResponse` |

---

### Management / Service-Preset / Presets

#### PUT /service-presets/{servicePresetId}
**요약**: 서비스-프리셋 수정
**Operation ID**: `updateServicePreset`

**설명**: 서비스-프리셋 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| servicePresetId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `WriteServicePresetCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-프리셋과 프리셋 항목 수정 성공 | */*: `ResponseServicePreset` |
| 204 | 서비스-프리셋과 프리셋 항목 없음 | */*: `ResponseServicePreset` |

---

### Management / Service-Catalog / Object

#### PUT /service-objects/{id}
**요약**: 서비스-오브젝트 수정
**Operation ID**: `putServiceObject`

**설명**: 서비스-오브젝트에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 서비스-오브젝트의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceObjectCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트 수정 성공 | */*: `ResponseServiceObject` |

---

#### PUT /service-approver/service-object-approver
**요약**: 서비스 오브젝트 결재자 전체 수정 API
**Operation ID**: `replaceAllApproversInServiceObjectApprover`

**설명**: 특정 서비스 오브젝트에 매핑된 결재자 전체 교체

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceObjectApproverReplaceAllRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListString` |

---

#### PUT /service-approver/service-object-approver/{approverId}
**요약**: 서비스 오브젝트 결재자 수정 API
**Operation ID**: `updateApproverInServiceObjectApprover`

**설명**: 특정 서비스 오브젝트에 매핑된 결재자 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| approverId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceRequestApproverUpdateRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseServiceObjectApproverResponse` |

---

### Management / Service-Catalog / Request-Of-Service-Object

#### PUT /service-objects/requests/{id}
**요약**: 서비스 신청 수정
**Operation ID**: `putRequestOfServiceObject`

**설명**: 서비스 신청에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 서비스 신청의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `StatusCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 수정 성공 | */*: `ResponseRequestOfServiceObject` |

---

#### PUT /service-objects/requests/{id}/modify
**요약**: 서비스 신청 편집
**Operation ID**: `modifyRequestOfServiceObject`

**설명**: 서비스 신청 편집

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 서비스 신청의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceRequestModifyCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseRequestOfServiceObject` |

---

#### PUT /service-objects/requests/{id}/config-map
**요약**: 서비스 신청에 필요한 설정 값 수정
**Operation ID**: `updateConfigMapOfRequestOfServiceObject`

**설명**: 서비스 신청 컨피그맵 데이터 추가 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 서비스 신청의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 컨피그맵 수정 성공 | */*: `ResponseRequestOfServiceObject` |

---

### Management / Service-Catalog / Request-Of-Service

#### PUT /service-objects/requests/type/{id}
**요약**: 서비스 신청 카테고리 수정 API
**Operation ID**: `updateRequestOfServiceType`

**설명**: 서비스 신청 타입 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RequestOfServiceTypeCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 타입 수정 성공 | */*: `ResponseLong` |
| 204 | 서비스 신청 타입 없음 | */*: `ResponseLong` |

---

#### PUT /service-approver/service-type-approver
**요약**: 서비스 타입 결재자 전체 수정 API
**Operation ID**: `replaceAllApproversInServiceTypeApprover`

**설명**: 특정 서비스 타입에 매핑된 결재자 전체 교체

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceTypeApproverReplaceAllRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListString` |

---

#### PUT /service-approver/service-type-approver/{approverId}
**요약**: 서비스 타입 결재자 수정 API
**Operation ID**: `updateApproverInServiceTypeApprover`

**설명**: 특정 서비스 타입에 매핑된 결재자 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| approverId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceRequestApproverUpdateRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseServiceTypeApproverResponse` |

---

### Management / Service-Desk-Template / Template

#### PUT /service-desk-templates
**요약**: svd-서비스-템플릿 상태값 수정
**Operation ID**: `updateServiceTemplateStatus`

**설명**: svd-서비스-템플릿 상태값 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| status | query | integer | 아니오 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `array`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 상태값 수정 성공 | */*: `ResponseListServiceDeskTemplate` |
| 204 | 해당 svd-서비스-템플릿 없음 | */*: `ResponseListServiceDeskTemplate` |

---

#### PUT /service-desk-templates/info
**요약**: svd-서비스-템플릿 정보수정
**Operation ID**: `updateServiceTemplate`

**설명**: svd-서비스-템플릿 정보수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `WriteServiceDeskTemplateUpdateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 정보수정 성공 | */*: `ResponseServiceDeskTemplate` |
| 204 | 해당 svd-서비스-템플릿 없음 | */*: `ResponseServiceDeskTemplate` |

---

### Management / Service-Catalog / Catalog

#### PUT /service-catalogs/{id}
**요약**: 서비스-카탈로그 생성
**Operation ID**: `putServiceCatalog`

**설명**: 서비스-카탈로그에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 | 수정할 서비스-카탈로그의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceCatalogCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 수정 성공 | */*: `ResponseServiceCatalog` |

---

#### PUT /categories/{id}
**요약**: 카테고리 수정
**Operation ID**: `putCategory`

**설명**: 카테고리에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CategoryCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 카테고리 수정 성공 | */*: `ResponseCategory` |

---

### Policy / Role

#### PUT /roles/{roleId}
**요약**: 역할 수정
**Operation ID**: `putRole`

**설명**: 역할에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| roleId | path | string | 예 | 수정할 역할의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RoleCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 수정 성공 | */*: `ResponseRole` |

---

### Policy / Role-Deploy

#### PUT /roles/deploy/{deployId}
**요약**: 역할 배포 수정
**Operation ID**: `updateRoleDeploy`

**설명**: 역할 배포 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| deployId | path | string | 예 |  |
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RoleDeployUpdateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 생성 성공 | */*: `ResponseRoleDeploy` |

---

#### PUT /roles/deploy/{deployId}/take-back-org
**요약**: 조직 회수
**Operation ID**: `takeBackOrgRole`

**설명**: 역할 배포 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| deployId | path | string | 예 |  |
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RoleDeployRegisterOrgCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 생성 성공 | */*: `ResponseRoleDeploy` |

---

#### PUT /roles/deploy/{deployId}/register-org
**요약**: 조직 등록
**Operation ID**: `registerOrgRole`

**설명**: 조직 등록

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| deployId | path | string | 예 |  |
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RoleDeployRegisterOrgCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 생성 성공 | */*: `ResponseRoleDeploy` |

---

#### PUT /roles/deploy/{deployId}/default-option
**요약**: 기본 배포 여부 지정
**Operation ID**: `changeDefaultOption`

**설명**: 조직 등록

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| deployId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RoleDefaultDeployCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 생성 성공 | */*: `ResponseRoleDeploy` |

---

### Provider / Provider Navigator

#### PUT /provider-navigator
**요약**: 네비게이터 수정 #white-api
**Operation ID**: `modifyProviderNavigator`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | gw에서 자동으로 넣어줌 api 끼리 통신에서는 직접 넣어줘야됩니다. |
| platformId | query | string | 아니오 | 수정 할 platformId |
| solutionId | query | string | 아니오 | 수정 할 solutionId |
| providerId | query | string | 아니오 | providerId 값  |
| providerSub | query | string | 아니오 | providerSub 값. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ModifyProviderNavigatorRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 수정 완료 | */*: `Response` |

---

### Management / Profile

#### PUT /profile/reset-password
**요약**:  자신의 비밀번호 초기화#white-api
**Operation ID**: `selfResetPassword`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `PasswordWrapper`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseVoid` |

---

#### PUT /profile/account/info
**요약**: 마이페이지 관리자 계정 정보 수정(프로필 사진) #white-api
**Operation ID**: `updateAccountInfo`

**설명**: 주의사항) 입력안된 서브 정보(팀,사번 등등)들은 null로 변경되므로 주의. 비밀번호, 조직은 수정불가함. 조직이 할당되지 않은 사용자의 조직 등록은 이 api 이용한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `multipart/form-data`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 수정 성공 | application/json: `ResponseUser` |

---

### Management / Platform

#### PUT /platforms/{id}
**요약**: 플렛폼 생성
**Operation ID**: `putPlatform`

**설명**: 플렛폼에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `Platform`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 플렛폼 수정 성공 | */*: `ResponsePlatform` |

---

#### PUT /platforms/{id}/status
**요약**: 플렛폼 상태 수정
**Operation ID**: `putPlatformStatus`

**설명**: 플렛폼 상태 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 플렛폼 수정 성공 | */*: `ResponsePlatform` |

---

### Management / Org-Resource / Org

#### PUT /org/{orgId}
**요약**: 조직 수정
**Operation ID**: `updateOrg`

**설명**: 조직을 수정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 사용자 ID. Gateway로부터 전달받는다. |
| orgId | path | string | 예 | 조직 ID |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 수정 완료 | */*: `ResponseFolderResponse` |
| 400 | 같은 이름의 조직이 존재 | */*: `Response` |

---

### Management / Org-Resource / Folder

#### PUT /org/{orgId}/folder/{folderId}
**요약**: 폴더 수정
**Operation ID**: `updateFolder`

**설명**: 폴더를 수정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 사용자 ID. Gateway로부터 전달받는다. |
| orgId | path | string | 예 | 조직 ID |
| folderId | path | string | 예 | 폴더 ID |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 폴더 생성 완료 | */*: `ResponseFolderResponse` |
| 400 | 조직 내 같은 이름이 존재 | */*: `Response` |

---

### Management / Menu

#### PUT /menu/{menuId}
**요약**: 메뉴 정보 수정
**Operation ID**: `changeMenu`

**설명**: 아이콘, 국문,영문이름, 설명을 수정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| menuId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `MenuUpdateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

#### PUT /menu/{menuId}/status
**요약**: 메뉴 공개 상태 변경
**Operation ID**: `changeMenuStatus`

**설명**: 메뉴의 공개 여부만 변경하는 api. 현재 상태에 따라 동작이 다르다. 공개->비공개 비공개->공개

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 조회할 사용자의 아이디입니다. 게이트웨이에서 삽입됩니다. |
| menuId | path | string | 예 | LNB의 메뉴 아이디를 의미합니다. |
| status | query | string | 아니오 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

#### PUT /menu/{menuId}/platform
**요약**: 메뉴 권한 설정
**Operation ID**: `registerMenuPlatform`

**설명**: 메뉴에 권한을 설정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 조회할 사용자의 아이디입니다. 게이트웨이에서 삽입됩니다. |
| menuId | path | string | 예 | LNB의 메뉴 아이디를 의미합니다. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `MenuPlatformCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

#### PUT /menu/{menuId}/name
**요약**: 메뉴 이름 수정
**Operation ID**: `changeMenuName`

**설명**: 아이콘, 국문,영문이름, 설명을 수정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| menuId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `MenuUpdateNameCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

#### PUT /menu/{menuId}/authority
**요약**: 메뉴 권한 설정
**Operation ID**: `registerMenuAuthority`

**설명**: 메뉴에 권한을 설정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 조회할 사용자의 아이디입니다. 게이트웨이에서 삽입됩니다. |
| menuId | path | string | 예 | LNB의 메뉴 아이디를 의미합니다. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RegisterMenuAuthorityCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

#### PUT /menu/global/{globalMenuId}/layout
**요약**: 특정 네비게이션 메뉴 하위 LNB 배치 변경
**Operation ID**: `changeMenuLayout`

**설명**: 관리자 포탈 LNB 조회. 비공개인 메뉴나 사용자에게 허용되지 않은 메뉴는 제외한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 조회할 사용자의 아이디입니다. 게이트웨이에서 삽입됩니다. |
| globalMenuId | path | string | 예 | LNB의 메뉴 아이디를 의미합니다. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `MenuLayoutCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListMenu` |

---

### KTC / IAM-API

#### PUT /ktc/interface/root/{ktcUniqueId}
**요약**: 직권 정지 / 이용 정지 api#internal
**Operation ID**: `blockRoot`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| ktcUniqueId | path | string | 예 |  |
| type | query | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

### interface-hub-test / admin

#### PUT /interface/hub/admin/{userId}
**요약**: 운영자 수정 #internal
**Operation ID**: `getUserBySearchPut`

**설명**: 운영자 목록 조회 허브 API

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `SearchBody`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 운영자 수정 성공 | */*: `ResponseUserResponse` |

---

### Infra / Provider

#### PUT /infra/{rootInfraId}
**요약**: Root Infra 수정
**Operation ID**: `updateRootInfraFolder`

**설명**: 인프라 폴더를 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| rootInfraId | path | string | 예 | Root Infra의 ID |
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateInfraFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0004 : 수정 완료 | */*: `ResponseInfraFolder` |
| 400 | MSTR-V1-0010 : 이름 중복됨 | */*: `Response` |

---

#### PUT /infra/{rootInfraId}/folder/{folderId}
**요약**: Infra FolderResponse 수정
**Operation ID**: `updateInfraFolder`

**설명**: 인프라 폴더를 수정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| rootInfraId | path | string | 예 | Root Infra의 ID |
| folderId | path | string | 예 | Infra Folder의 ID |
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateInfraFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0004 : 수정 완료 | */*: `ResponseInfraFolder` |
| 400 | MSTR-V1-0012 : 최대 깊이를 초과한 생성 요청 | */*: `Response` |
| 404 | MSTR-V1-0014 : 폴더를 찾을 수 없음 | */*: `Response` |

---

#### PUT /infra/{rootInfraId}/folder/{folderId}/provider/{providerId}
**요약**: 공급자 수정
**Operation ID**: `updateProvider`

**설명**: 공급자를 수정한다. ***주의사항*** 수정할 경우, 반드시 정보가 업데이트 되기 때문에 제품별 정보는 반드시 다시 입력해야 한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 |  |
| rootInfraId | path | string | 예 | provider의 ID. 다른 path variable은 실제로 사용되는 값은 아니다. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ProviderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0004 : 수정 완료 | */*: `ResponseProvider` |
| 400 | MSTR-V1-0010 : 밸리데이션이 되지 않고 된 요청일 때 발생하는 예외입니다. | */*: `Response` |
| 404 | MSTR-V1-0011 : 수정할 공급자가 없음 | */*: `Response` |

---

#### PUT /infra/provider/{providerId}/tenant/{tenantId}
**요약**: 연결된 테넌트 정보 수정 #Internal
**Operation ID**: `changeTenantConnection`

**설명**: 연결된 테넌트 정보 수정. 내부통신만 지원하는 api입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerId | path | string | 예 |  |
| tenantId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `TenantTransactionUpdateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 테넌트 수정 완료 | */*: `ResponseString` |

---

### Policy / Endpoint

#### PUT /endpoints/{endpointId}
**요약**: 엔드포인트 수정
**Operation ID**: `putEndpoint`

**설명**: 엔드포인트에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| endpointId | path | string | 예 | 수정할 엔드포인트의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `Endpoint`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 수정 성공 | */*: `ResponseEndpoint` |

---

### Board / Board

#### PUT /boards/{boardId}
**요약**: 커뮤니티 게시글 수정
**Operation ID**: `updateBoard`

**설명**: 커뮤니티 게시글 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| boardId | path | string | 예 |  |
| toDelete | header | boolean | 아니오 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardEntity` |

---

#### PUT /boards/user/{boardId}
**요약**: 커뮤니티 게시글 수정한 사용자 정보 업데이트
**Operation ID**: `updateBoardStatus`

**설명**: 커뮤니티 게시글 수정한 사용자 정보 업데이트

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| boardId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardEntity` |

---

#### PUT /boards/status/{boardId}
**요약**: 커뮤니티 게시글 상태 수정
**Operation ID**: `updateBoardStatus_1`

**설명**: 커뮤니티 게시글 상태 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| status | query | integer | 예 |  |
| userId | header | string | 예 |  |
| boardId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardEntity` |

---

#### PUT /boards/pin/{boardId}
**요약**: 커뮤니티 게시글 조직 상단 고정
**Operation ID**: `pinBoard`

**설명**: 커뮤니티 게시글 조직 상단 고정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| pin | query | boolean | 예 |  |
| boardId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardEntity` |

---

#### PUT /boards/org/status/{boardId}
**요약**: 커뮤니티 게시글 조직 배포 목록 수정
**Operation ID**: `updateBoardOrgStatus`

**설명**: 커뮤니티 게시글 조직 배포 목록 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| boardId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateOrgBoardRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardEntity` |

---

### Board / Request Board

#### PUT /boards/requests/{boardId}
**요약**: 일대일 문의 상태 변경
**Operation ID**: `changeStatusRequestBoard`

**설명**: 일대일 문의 상태 변경

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| boardId | path | string | 예 |  |
| status | query | integer | 예 |  |
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseRequestBoardEntity` |

---

### Board / Category

#### PUT /boards/categories/{categoryId}
**요약**: 커뮤니티 게시글 카테고리 수정
**Operation ID**: `updateBoardCategory`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| categoryId | path | string | 예 |  |
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateBoardCategoryRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardCategoryEntity` |

---

### Board / Sub Category

#### PUT /boards/categories/sub/{subCategoryId}
**요약**: 커뮤니티 게시글 서브 카테고리 수정
**Operation ID**: `updateBoardSubCategory`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| subCategoryId | path | string | 예 |  |
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateBoardSubCategoryRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardSubCategoryEntity` |

---

### Policy / Authority / Authority

#### PUT /authorities/{authorityId}
**요약**: 권한 수정
**Operation ID**: `putAuthority`

**설명**: 권한에 대한 수정 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| authorityId | path | string | 예 | 수정할 권한의 id |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `AuthorityCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 권한 수정 성공 | */*: `ResponseAuthority` |

---

### Management / Service / Request

#### PUT /approvals/{approvalId}/reject
**요약**: 반려 처리#white-api
**Operation ID**: `rejectServiceRequestApproval`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| approvalId | path | integer | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 반려 처리 성공 | */*: `ResponseServiceRequestApprovalResponse` |

---

#### PUT /approvals/{approvalId}/approve
**요약**: 승인 처리#white-api
**Operation ID**: `approveServiceRequestApproval`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| approvalId | path | integer | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 승인 처리 성공 | */*: `ResponseServiceRequestApprovalResponse` |

---

### Management / Approval-Line / Workspace

#### PUT /approval-line/workspace/{workspaceId}
**요약**: 워크스페이스별 결제 설정정보 수정
**Operation ID**: `update`

**설명**: 해당 워크스페이스의 결재 설정정보를 수정한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| workspaceId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `WriteApprovalLineCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseApprovalLine` |

---

### Admin / Management

#### PUT /admin/{targetId}
**요약**: 관리자 수정
**Operation ID**: `updateAdmin`

**설명**: 이 API는 관리자 계정의 정보를 수정할 때 사용하는 엔드포인트입니다.<br/>이메일, 서브이메일, 전화번호 등의 계정 정보를 업데이트할 수 있습니다.<br/>주의)<br/>1. 입력안된 서브 정보(팀,사번 등등)들은 null로 변경되므로 주의.<br/>2. 비밀번호, 조직은 수정불가

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| targetId | path | string | 예 |  |
| userId | header | string | 예 | 요청한 관리자 식별자(UUID) |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 관리자 수정 성공 | */*: `ResponseUser` |
| 400 | 관리자 수정 유효성 검사 실패(이메일, 전화번호, 비밀번호, 조직 등) | */*: `ResponseUser` |

---

#### PUT /admin/{id}/reset-password
**요약**: 관리자 비밀번호 초기화
**Operation ID**: `resetPassword`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `PasswordWrapper`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseVoid` |

---

#### PUT /admin/org/{userId}
**요약**: 관리자 최초 조직 할당
**Operation ID**: `insertOrg_1`

**설명**: 관리자 정보를 수정하지 않고, 오직 관리자 최초 조직을 할당하는 API입니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| userId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseVoid` |

---

#### PUT /admin/account-info/{id}
**요약**: 마이페이지 관리자 계정 정보 수정(프로필 사진) #white-api
**Operation ID**: `updateAccountInfo_1`

**설명**: 주의사항) 입력안된 서브 정보(팀,사번 등등)들은 null로 변경되므로 주의. 비밀번호, 조직은 수정불가함. 조직이 할당되지 않은 사용자의 조직 등록은 이 api 이용한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `multipart/form-data`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 수정 성공 | application/json: `ResponseUser` |

---

### Admin / Group

#### PUT /admin/group/{groupId}
**요약**: 사용자 그룹 수정
**Operation ID**: `updateUserGroup_1`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| groupId | path | string | 예 |  |
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserUpdateGroupCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 수정 성공 | */*: `ResponseAdminGroup` |

---

### Access Control / Access Control

#### PUT /acl/{id}
**요약**: Access Control CIDR 수정
**Operation ID**: `updateAccessControl`

**설명**: 접근 허용 할 CIDR을 수정합니다.</br>


**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| id | path | string | 예 | 수정 할 CIDR ID |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `AccessControlCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | CIDR 수정 성공 |  |
| 409 | 동일한 CIDR이 존재하여 수정 실패 |  |
| 400 | CIDR 유효성 검사 실패 |  |

---

### Management / Option

#### PATCH /option/mfa/enable
**요약**: mfa 사용 여부 수정
**Operation ID**: `updateLoginMfaEnable`

**설명**:  로그인 시 2-factor mfa 사용 여부를 수정합니다.

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateLoginMfaEnableCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | mfa 사용 여부 수 성공 | */*: `ResponseString` |

---

#### PATCH /option/login-policy
**요약**: 로그인 설정 수정
**Operation ID**: `updateLoginPolicy`

**설명**: 로그인 설정을 수정합니다.

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateLoginPolicyCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

### Management / IP Pool Physical

#### PATCH /ip-pool/physicals/{ipPoolPhysicalId}
**요약**: IP Pool Physical 활성 여부 수정
**Operation ID**: `updateById`

**설명**: IP Pool Physical 활성 여부를 수정합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| ipPoolPhysicalId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UpdateIpPoolPhysicalCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 수정 완료. | */*: `ResponseObject` |

---

## 관련 데이터 모델

### Workspace
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| id | string | 아니오 | ID |
| name | string | 아니오 | NAME |
| createUserId | string | 아니오 | CREATE USER ID |
| createTime | string | 아니오 | CREATE TIME |
| updateUserId | string | 아니오 | UPDATE USER ID |
| updateTime | string | 아니오 | UPDATE TIME |
| description | string | 아니오 | DESCRIPTION |
| status | integer | 아니오 | STATUS.  임시 :  1 = 정상  0 = 휴면  -1 = 삭제대기? |
| type | string | 아니오 | TYPE |
| externalLink | integer | 아니오 | EXTERNAL LINK |
| key | string | 아니오 | key |
| orgId | string | 아니오 |  |
| folderId | string | 아니오 |  |
| org | `Folder` | 아니오 |  |
| parent | `Folder` | 아니오 |  |
| connection | `string[]` | 아니오 |  |
| cicdProjectName | string | 아니오 |  |
| bookmark | boolean | 아니오 |  |
| path | string | 아니오 |  |
| userCount | integer | 아니오 |  |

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

### WorkflowCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |
| nextWorkflowId | string | 아니오 |  |
| step | integer | 아니오 |  |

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

### UserStatusCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| status | string | 아니오 |  |
| reason | string | 아니오 |  |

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

### PasswordWrapper
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| password | string | 아니오 |  |

---

### UserCommand
*사용자 생성 커맨드*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| username | string | 예 | 로그인 아이디 |
| firstName | string | 예 | 이름 |
| lastName | string | 예 | 성 |
| email | string | 예 | 이메일 |
| enabled | boolean | 예 | 사용 가능 여부 (true: 로그인 가능, false : 로그인 불가능) |
| password | string | 예 | 비밀번호 |
| phone | string | 아니오 | 전화번호 |
| subEmail | string | 아니오 | 보조 이메일 |
| department | string | 아니오 | 부서 |
| team | string | 아니오 | 팀 |
| position | string | 아니오 | 직위 |
| orgId | string | 예 | 조직 식별자 |
| empNo | string | 아니오 | 사번 |
| type | string | 아니오 | 사용자 타입 |
| status | string | 아니오 | 사용자 상태 |
| reason | string | 아니오 | 상태 변경 이유 |

---

### ResponseUser
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `User` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### UserUpdateGroupCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | 그룹명 |
| description | string | 아니오 | 그룹 설명 |
| groupEmail | string | 아니오 | 그룹 대표 메일 |
| users | `string[]` | 아니오 | User id list |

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

### TagCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |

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

### ReleaseNoteCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| version | string | 아니오 | 릴리즈 버전 |
| releaseTime | string | 아니오 | 릴리즈 날짜 |
| title | string | 아니오 | 릴리즈 제목 |
| description | string | 아니오 | 릴리즈 소개 |
| whatsNew | `string[]` | 아니오 | What's New |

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

### UpdateServiceRequestCommentRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| content | string | 아니오 |  |

---

### ResponseServiceRequestCommentResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceRequestCommentResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### WriteServicePresetCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| id | string | 아니오 |  |
| platformId | string | 아니오 |  |
| presetResourceTypeCd | string | 아니오 |  |
| name | string | 아니오 |  |
| data | string | 아니오 |  |
| presetItemList | `string[]` | 아니오 |  |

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

### ServiceObjectCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |
| platformId | string | 아니오 |  |
| imagePath | string | 아니오 |  |
| filePath | string | 아니오 |  |
| categoryId | string | 아니오 |  |
| tags | `string[]` | 아니오 |  |
| yaml | string | 아니오 |  |
| readme | string | 아니오 |  |
| chartName | string | 아니오 |  |
| chartVersion | string | 아니오 |  |
| helmId | string | 아니오 |  |
| type | string | 아니오 |  |
| image | string | 아니오 |  |
| file | string | 아니오 |  |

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

### StatusCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| status | integer | 아니오 |  |
| reason | string | 아니오 |  |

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

### ServiceRequestModifyCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| configMap | object | 아니오 |  |
| yaml | string | 아니오 |  |
| needYaml | boolean | 아니오 |  |

---

### RequestOfServiceTypeCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| operation_code | string | 아니오 |  |
| category_id | string | 아니오 |  |

---

### ResponseLong
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | integer | 아니오 | DATA |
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

### WriteServiceDeskTemplateUpdateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| serviceDeskTemplateId | string | 아니오 |  |
| categoryId | string | 아니오 |  |
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| imageFile | string | 아니오 |  |
| imageFilePath | string | 아니오 |  |
| userId | string | 아니오 |  |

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

### ServiceCatalogCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |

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

### ServiceTypeApproverReplaceAllRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| approverList | `string[]` | 아니오 |  |
| serviceTypeId | string | 아니오 |  |
| orgId | string | 아니오 |  |

---

### ResponseListString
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

### ServiceRequestApproverUpdateRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| userId | string | 아니오 |  |
| step | integer | 아니오 |  |

---

### ResponseServiceTypeApproverResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceTypeApproverResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ServiceObjectApproverReplaceAllRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| approverList | `string[]` | 아니오 |  |
| serviceObjectId | string | 아니오 |  |
| orgId | string | 아니오 |  |

---

### ResponseServiceObjectApproverResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceObjectApproverResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### RoleCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | 역할명 |
| description | string | 아니오 | 역할 설명 |
| authorities | `string[]` | 아니오 | 권한 목록, id list. |
| selector | string | 아니오 | 역할 선택자(=식별자), prefix/type_selector.category_selector.user_custom_selector |
| status | string | 아니오 | 상태. 1이 정상, 0,-1은 공개되지않음. 생성때는 1로 고정됨. |
| categoryId | string | 아니오 | 카테고리 id |
| roleTypeId | string | 아니오 | 역할 유형 id |
| openOrg | boolean | 아니오 | 역할 노출 범위 : 조직 노출 |
| openFolder | boolean | 아니오 | 역할 노출 범위 : 폴더 노출 |
| openWorkspace | boolean | 아니오 | 역할 노출 범위 : 워크스페이스 노출 |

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

### RoleDeployUpdateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | 배포 명 |
| description | string | 아니오 | 배포 설명 |
| roleIds | `string[]` | 아니오 | 역할 목록, id list. 주의 : role id지, deployed role id가 아님. |
| status | integer | 아니오 | 배포 상태. null로 입력시 1로 입력됨. |
| forceUpdate | boolean | 아니오 | 강제 업데이트 여부. true일 경우, 사용중인 사용자가 있으면 해당 사용자의 역할을 회수함. |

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

### RoleDeployRegisterOrgCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| orgId | string | 아니오 |  |

---

### RoleDefaultDeployCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| defaultDeploy | boolean | 아니오 |  |

---

### ModifyProviderNavigatorRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| globalMenuId | string | 아니오 |  |
| providerId | string | 아니오 |  |
| providerSub | string | 아니오 |  |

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

### Platform
*플랫폼*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| id | string | 아니오 | ID |
| name | string | 아니오 | NAME |
| createUserId | string | 아니오 | CREATE USER ID |
| createTime | string | 아니오 | CREATE TIME |
| updateUserId | string | 아니오 | UPDATE USER ID |
| updateTime | string | 아니오 | UPDATE TIME |
| description | string | 아니오 | DESCRIPTION |
| status | integer | 아니오 | STATUS.  임시 :  1 = 정상  0 = 휴면  -1 = 삭제대기 |
| solutionId | string | 아니오 | 솔루션 식별자 |
| solution | `Solution` | 아니오 |  |
| versions | `string[]` | 아니오 | 버전 |
| type | string | 아니오 | 플랫폼 타입 |
| public | boolean | 아니오 |  |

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

### UpdateFolderCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | NAME |
| description | string | 아니오 | DESCRIPTION |
| status | integer | 아니오 | STATUS |
| folderId | string | 아니오 | FOLDER ID |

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

### MenuUpdateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| nameKo | string | 아니오 |  |
| nameEn | string | 아니오 |  |
| description | string | 아니오 |  |
| path | string | 아니오 |  |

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

### MenuPlatformCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| platformIds | `string[]` | 아니오 |  |

---

### MenuUpdateNameCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| nameKo | string | 아니오 |  |
| nameEn | string | 아니오 |  |

---

### RegisterMenuAuthorityCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| menuAuthorities | `string[]` | 아니오 |  |

---

### MenuLayoutCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| menuLayouts | `string[]` | 아니오 |  |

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

### SearchBody
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| email | string | 아니오 |  |
| phone | string | 아니오 |  |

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

### UpdateInfraFolderCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | NAME |
| description | string | 아니오 | DESCRIPTION |
| folderId | string | 아니오 | FOLDER ID |
| status | integer | 아니오 | STATUS |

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

### ProviderCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | NAME |
| description | string | 아니오 | DESCRIPTION |
| providerType | string | 아니오 | PROVIDER TYPE |
| platformType | string | 아니오 | PLATFORM TYPE |
| url | string | 아니오 | URL |
| attributes | object | 아니오 | 공통되지 않는 속성값들을 담아서 보내면 된다. contrabass : adminPw,domain,adminId / finale : accessKey,secretKey |
| updateAttributes | object | 아니오 |  |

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

### TenantTransactionUpdateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| tenantId | string | 아니오 |  |
| tenantName | string | 아니오 |  |

---

### Endpoint
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| id | string | 아니오 |  |
| name | string | 아니오 |  |
| createUserId | string | 아니오 |  |
| createTime | string | 아니오 |  |
| updateUserId | string | 아니오 |  |
| updateTime | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |
| uri | string | 아니오 | URL |
| service | string | 아니오 | 서비스 |
| type | string | 아니오 | 유형 |
| method | string | 아니오 | 메소드 |
| whiteApi | integer | 아니오 |  |
| solutionServerId | string | 아니오 |  |
| solutionServer | `SolutionServer` | 아니오 |  |
| solution | `Solution` | 아니오 |  |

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

### CategoryCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |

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

### ResponseBoardEntity
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `BoardEntity` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseRequestBoardEntity
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RequestBoardEntity` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### UpdateOrgBoardRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| orgIdList | `string[]` | 아니오 |  |

---

### UpdateBoardCategoryRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| status | integer | 아니오 |  |

---

### ResponseBoardCategoryEntity
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `BoardCategoryEntity` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### UpdateBoardSubCategoryRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| categoryId | string | 아니오 |  |
| status | integer | 아니오 |  |

---

### ResponseBoardSubCategoryEntity
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `BoardSubCategoryEntity` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### AuthorityCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| endpoints | `string[]` | 아니오 | List of api id |
| name | string | 아니오 | 권한명 |
| description | string | 아니오 | 권한 설명 |
| status | integer | 아니오 | 권한 상태 |
| solution | string | 아니오 | 대상 솔루션(제품) 이름 |
| selector | string | 아니오 | 식별자 |
| category | string | 아니오 | 권한 카테고리 |
| type | string | 아니오 | 권한 타입 |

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

### ResponseServiceRequestApprovalResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceRequestApprovalResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### WriteApprovalLineCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| id | string | 아니오 |  |
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| workspaceId | string | 아니오 |  |
| isActive | boolean | 아니오 |  |
| totalSteps | integer | 아니오 |  |
| updateUserId | string | 아니오 |  |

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

### AccessControlCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| ipAddress | string | 아니오 |  |
| cidr | integer | 아니오 |  |
| description | string | 아니오 |  |

---

### UpdateLoginMfaEnableCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| type | string | 아니오 |  |
| enabled | boolean | 아니오 |  |

---

### UpdateLoginPolicyCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| repeatEnable | boolean | 아니오 |  |
| repeatCount | integer | 아니오 |  |

---

### UpdateIpPoolPhysicalCommand
*물리 아이피 풀 활성 여부 수정 커맨드*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| machineName | string | 아니오 | 물리 장비 이름 |
| ipv4 | string | 아니오 | IPv4 주소 |
| description | string | 아니오 | 설명 |
| useYn | boolean | 아니오 | 활성 여부 |
| status | string | 아니오 | IP 상태 |

---

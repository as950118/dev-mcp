# 생성 API

**설명**: 새로운 데이터를 생성하는 API들
**총 API 수**: 78개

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

#### POST /service-desk-templates
**요약**: svd-서비스-템플릿 생성
**Operation ID**: `createServiceTemplate`

**설명**: svd-서비스-템플릿에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `multipart/form-data`
- **스키마**: `WriteServiceDeskTemplateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | svd-서비스-템플릿 생성 성공 | application/json: `ResponseServiceDeskTemplate` |

---

### Management / Service-Catalog / Request-Of-Service

#### POST /service-approver/service-type-approver
**요약**: 서비스 타입 결재자 생성 API
**Operation ID**: `saveAllServiceTypeApprovers`

**설명**: 특정 서비스 타입에 매핑된 결재자 목록 생성

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceTypeApproverSaveRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListString` |

---

#### POST /service-objects/requests/{id}/reservation
**요약**: 서비스 신청 예약 생성
**Operation ID**: `reserve`

**설명**: 서비스 신청 예약 생성

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceRequestReservationCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 예약 생성 성공 | */*: `ResponseServiceRequestReservation` |

---

#### POST /service-objects/requests/{id}/execute
**요약**: 서비스 신청 실행
**Operation ID**: `executeRequestOfService`

**설명**: 서비스 신청 실행

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 실행 성공 | */*: `ResponseRequestOfServiceObject` |

---

#### POST /service-objects/requests/type/{typeId}/folder/{folderId}
**요약**: 서비스 신청 카테고리 조직 연결 API
**Operation ID**: `copySRTypeAndConnectOrgWithSRType`

**설명**: 서비스 신청 타입 복제 후 서비스 신청 타입을 조직과 연결

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| typeId | path | string | 예 |  |
| folderId | path | string | 예 |  |
| command | query | string | 예 |  |
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 타입 복제 후 조직 연결 성공 | */*: `ResponseRequestOfServiceTypeInFolder` |
| 204 | 서비스 신청 타입 없음 | */*: `ResponseRequestOfServiceTypeInFolder` |

---

#### POST /service-objects/requests/logs
**요약**: 서비스 신청 로그 생성 API
**Operation ID**: `createServiceRequestLog`

**설명**: 서비스 신청 로그 생성

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateServiceRequestLogCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 로그 생성 성공 | */*: `ResponseServiceRequestLog` |

---

### Management / Service-Catalog / Object

#### POST /service-approver/service-object-approver
**요약**: 서비스 오브젝트 결재자 생성 API
**Operation ID**: `saveAllServiceObjectApprovers`

**설명**: 특정 서비스 오브젝트에 매핑된 결재자 목록 생성

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceObjectApproverSaveRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseListString` |

---

#### POST /service-objects/{serviceObjectId}/tag/{tagId}
**요약**: 서비스-오브젝트-카테고리 생성
**Operation ID**: `createTagInServiceObject_1`

**설명**: 서비스-오브젝트-카테고리에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| serviceObjectId | path | string | 예 |  |
| tagId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트-카테고리 생성 성공 | */*: `ResponseTagInServiceObject` |

---

#### POST /service-objects/{serviceObjectId}/copy
**요약**: 서비스-오브젝트 복제
**Operation ID**: `copyServiceObject`

**설명**: 서비스-오브젝트 복제 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceObjectId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseServiceObject` |

---

#### POST /service-objects
**요약**: 서비스-오브젝트 생성
**Operation ID**: `createServiceObject`

**설명**: 서비스-오브젝트에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `multipart/form-data`
- **스키마**: `WriteServiceObjectCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트 생성 성공 | application/json: `ResponseServiceObject` |

---

### Provider / Provider Navigator

#### POST /provider-navigator
**요약**: 네비게이터 저장 #white-api
**Operation ID**: `saveProviderNavigator`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | gw에서 자동으로 넣어줌 api 끼리 통신에서는 직접 넣어줘야됩니다. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `SaveProviderNavigatorRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 이미 등록 되있음 | */*: `Response` |

---

#### POST /provider-navigator/bookmark
**요약**: 네비게이터 즐겨찾기 저장 #white-api
**Operation ID**: `saveProviderNavigatorBookmark`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `SaveProviderNavigatorBookmarkRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `object` |

---

### Board / Request Board

#### POST /boards/requests/{boardId}
**요약**: 일대일 문의 수정
**Operation ID**: `updateRequestBoard`

**설명**: 일대일 문의 수정

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| boardId | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseRequestBoardEntity` |

---

#### POST /boards/requests
**요약**: 일대일 문의 등록
**Operation ID**: `saveRequestBoard`

**설명**: 일대일 문의 등록

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseRequestBoardEntity` |

---

### Management / Approval-Line / Workspace

#### POST /approval-line/workspace/{workspaceId}
**요약**: 워크스페이스별 결제 설정정보 등록
**Operation ID**: `create_1`

**설명**: 해당 워크스페이스의 결재 설정정보를 생성한다.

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

### Management / Org-Resource / Workspace

#### POST /workspaces
**요약**: 워크스페이스 생성
**Operation ID**: `createWorkspace`

**설명**: 워크스페이스 생성

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `Workspace`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseWorkspace` |

---

### Management / Workflow

#### POST /workflows
**요약**: 워크플로우 생성
**Operation ID**: `createWorkflow`

**설명**: 워크플로우 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `WorkflowCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 작업 성공 | */*: `ResponseWorkflow` |

---

### User / Management

#### POST /user
**요약**: 사용자 생성
**Operation ID**: `createUser`

**설명**: 이 API는 시스템에 새로운 사용자를 생성하기 위한 엔드포인트입니다.<br/>사용자 정보, 소속 조직, 연락처 등의 정보를 포함하여 새로운 계정을 등록합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | API 요청한 사용자 식별자(UUID) |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 사용자 생성 성공 | */*: `ResponseUser` |
| 400 | 사용자 생성 유효성 검사 실패(이메일, 전화번호, 비밀번호, 조직 등) | */*: `ResponseUser` |

---

### User / Group

#### POST /user/group
**요약**: 사용자 그룹 생성
**Operation ID**: `createUserGroup`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCreateGroupCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 생성 성공 | */*: `ResponseUserGroup` |

---

### User / Access-Control

#### POST /user/access-control
**요약**: 사용자 / 그룹 접근제어 설정
**Operation ID**: `assignRole`

**설명**: 주의사항 : 여기서 할당되는 역할은 조직에 배포된 역할을 의미함.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `AssignRoleCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseBoolean` |

---

### Management / Service-Catalog / Tag

#### POST /tags
**요약**: Tag 생성
**Operation ID**: `createTag`

**설명**: Tag에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `TagCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 카테고리 생성 성공 | */*: `ResponseTag` |

---

#### POST /tags/{tagId}/service-objects/{serviceObjectId}
**요약**: 서비스-오브젝트-tag 생성
**Operation ID**: `createTagInServiceObject`

**설명**: 서비스-오브젝트-tag에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| tagId | path | string | 예 |  |
| serviceObjectId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트-tag 생성 성공 | */*: `ResponseTagInServiceObject` |

---

### Management / Service-Catalog / Service-Catalog-Request

#### POST /svsr/{id}
**요약**: 하나의 Request-service-catalog 진행 요청
**Operation ID**: `proceedingRequestServiceCatalog`

**설명**: 하나의 Request-service-catalog 진행 요청

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | Request-service-catalog 진행 요청 성공 | */*: `ResponseObject` |
| 204 | 해당 Request-service-catalog 없음 | */*: `ResponseObject` |

---

### Management / Support-Center / Release-Note

#### POST /support/release-note
**요약**: 릴리즈 노트 등록#internal
**Operation ID**: `reqCreateReleaseNote`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| releaseNote | query | string | 아니오 | 릴리즈 노트 정보 |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ReleaseNoteCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseReleaseNote` |

---

### Management / Service / Request

#### POST /services/{serviceRequestId}/reject
**요약**: 서비스 신청 반려#white-api
**Operation ID**: `rejectServiceRequest`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceRequestId | path | integer | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RejectServiceRequestCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 반려 | */*: `ResponseServiceRequestResponse` |

---

#### POST /services/{serviceRequestId}/execute
**요약**: 서비스 신청 실행#white-api
**Operation ID**: `executeServiceRequest`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| serviceRequestId | path | integer | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 실행 성공 | */*: `ResponseServiceRequestResponse` |

---

### Management / Service-Catalog / Service-Request-Comment

#### POST /service-request-comments
**요약**: 서비스 신청 댓글 생성
**Operation ID**: `createComment`

**설명**: 서비스 신청 댓글 생성

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `SaveServiceRequestCommentRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseServiceRequestCommentResponse` |

---

### Management / Service-Preset / Presets

#### POST /service-presets
**요약**: 서비스-프리셋 생성
**Operation ID**: `createServicePreset`

**설명**: 서비스-프리셋을 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `WriteServicePresetCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseServicePresetResponse` |

---

### Management / Service-Catalog / Request-Of-Service-Object

#### POST /service-objects/requests
**요약**: 서비스 신청 생성
**Operation ID**: `createRequestOfServiceObject`

**설명**: 서비스 신청에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `WriteRequestOfServiceObjectCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 생성 성공 | */*: `ResponseRequestOfServiceObject` |

---

#### POST /service-objects/requests/{id}/provisions
**요약**: 서비스 신청 생성
**Operation ID**: `provisionRequestOfServiceObject`

**설명**: 서비스 신청에 대한 프로비저닝 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 프로비저닝 성공 | */*: `ResponseObject` |

---

#### POST /service-objects/requests/{id}/provisions/by-config-map
**요약**: 서비스 신청 실행
**Operation ID**: `provisionRequestOfServiceObjectByConfigMap`

**설명**: 서비스 신청 실행

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ProvisionWithConfigMapCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 프로비저닝 성공 | */*: `ResponseObject` |

---

#### POST /service-objects/requests/self-provisioning
**요약**: 셀프 프로비저닝 실행
**Operation ID**: `doSelfProvisioning`

**설명**: 셀프 프로비저닝 실행

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `AdminSelfProvisioningCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스 신청 프로비저닝 성공 | */*: `ResponseObject` |

---

#### POST /interface/service-objects/requests/provisions/by-config-map
**요약**: 서비스 신청#internal
**Operation ID**: `createRequestOfServiceObjectWithConfigMap`

**설명**: SR 생성, config-map을 이용해서 생성, 사용자 승인 단계 통합 API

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
| 200 | 서비스 신청 생성 성공 | application/json: `ResponseRequestOfServiceObject` |

---

### Management / Service-Catalog / Request-Of-Service-Object / Work-Flow

#### POST /service-objects/requests/{requestOfServiceObjectId}/workflow/{workflowId}
**요약**: 서비스-카탈로그-요청-워크플로우 생성
**Operation ID**: `createWorkflowInRequestOfServiceObject`

**설명**: 서비스-카탈로그-요청-워크플로우에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| requestOfServiceObjectId | path | string | 예 |  |
| workflowId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그-요청-워크플로우 생성 성공 | */*: `ResponseWorkflowInRequestOfServiceObject` |

---

### Management / Service-Catalog / Catalog

#### POST /service-catalogs
**요약**: 서비스-카탈로그 생성
**Operation ID**: `createServiceCatalog`

**설명**: 서비스-카탈로그에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceCatalogCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 생성 성공 | */*: `ResponseServiceCatalog` |

---

#### POST /service-catalogs/{id}/service-objects
**요약**: 서비스-오브젝트와 서비스-카탈로그 관계 생성
**Operation ID**: `createServiceObjectInServiceCatalog`

**설명**: 하나의 서비스-카탈로그에 속하는 다수의 서비스-오브젝트 관계 생성

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ServiceObjectsInServiceCatalogCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트와 서비스-카탈로그 관계 생성 성공 | */*: `ResponseListServiceObjectInServiceCatalog` |

---

#### POST /service-catalogs/{id}/service-objects/{serviceObjectId}
**요약**: 서비스-오브젝트와 서비스-카탈로그 관계 생성
**Operation ID**: `createServiceObjectInServiceCatalog_1`

**설명**: 하나의 서비스-카탈로그에 속하는 하나의 서비스-오브젝트 관계 생성

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| id | path | string | 예 |  |
| serviceObjectId | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-오브젝트와 서비스-카탈로그 관계 생성 성공 | */*: `ResponseServiceObjectInServiceCatalog` |

---

#### POST /categories
**요약**: 카테고리 생성
**Operation ID**: `createCategory`

**설명**: 카테고리에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CategoryCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 카테고리 생성 성공 | */*: `ResponseCategory` |

---

### Policy / Role

#### POST /roles
**요약**: 역할 생성
**Operation ID**: `createRole`

**설명**: 역할에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RoleCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 생성 성공 | */*: `ResponseRole` |

---

### Policy / Role-Deploy

#### POST /roles/deploy
**요약**: 역할 배포 생성
**Operation ID**: `createRoleDeploy`

**설명**: 역할 배포 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `RoleDeployCreateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 역할 배포 생성 성공 | */*: `ResponseRoleDeploy` |

---

### Admin / Management

#### POST /profile/verify-password
**요약**: 관리자 사이트 - 비밀번호 변경 전 현재 비밀번호 검증#white-api
**Operation ID**: `verifyCurrentPassword`

**설명**: 비밀번호를 변경하기 전에 현재 입력한 비밀번호가 기존에 관리자 계정이 설정한 비밀번호가 맞는지 검증하는 기능

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `PasswordWrapper`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | Valid Password | */*: `ResponseBoolean` |
| 401 | Invalid Password | */*: `ResponseBoolean` |

---

#### POST /admin
**요약**: 관리자 생성
**Operation ID**: `createAdmin`

**설명**: 이 API는 시스템에서 새로운 관리자 계정을 생성할 때 사용하는 엔드포인트입니다.<br/>사용자가 제출한 정보를 기반으로 새로운 관리자 계정을 생성합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 요청한 관리자 식별자(UUID) |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 201 | 관리자 생성 성공 | */*: `ResponseUser` |
| 400 | 관리자 생성 유효성 검사 실패(이메일, 전화번호, 비밀번호, 조직 등) | */*: `ResponseUser` |

---

#### POST /admin/verify-password
**요약**: 관리자 사이트 - 비밀번호 변경 전 현재 비밀번호 검증
**Operation ID**: `verifyCurrentPassword_1`

**설명**: 비밀번호를 변경하기 전에 현재 입력한 비밀번호가 기존에 관리자 계정이 설정한 비밀번호가 맞는지 검증하는 기능

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `PasswordWrapper`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | Valid Password | */*: `ResponseBoolean` |
| 401 | Invalid Password | */*: `ResponseBoolean` |

---

### KTC / BOARD-API

#### POST /ppp/api/qna
**요약**: CMP에서 일대일 문의 생성, 이후 KTC 전송 API
**Operation ID**: `createAndSendQnaToKtc`

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

#### POST /ppp/api/announce/cmp
**요약**: CMP 공지사항 등록 API
**Operation ID**: `createAnnounceFromCmp`

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardEntity` |

---

#### POST /ktc/interface/announce
**요약**: KTC에서 CMP로 공지사항 등록 API #white-api
**Operation ID**: `createAnnounceFromKtc`

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `KtcSendAnnounceRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseString` |

---

### Management / Platform

#### POST /platforms
**요약**: 플렛폼 생성
**Operation ID**: `createPlatform`

**설명**: 플렛폼에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `Platform`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 플렛폼 생성 성공 | */*: `ResponsePlatform` |

---

### Management / Org-Resource / Org

#### POST /org
**요약**: 조직 생성
**Operation ID**: `createFolder`

**설명**: 조직을 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 사용자 ID. Gateway로부터 전달받는다. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조직 생성 완료 | */*: `ResponseFolderResponse` |
| 400 | 같은 이름의 조직이 존재 | */*: `Response` |

---

#### POST /org/{id}/service-catalogs/{serviceCatalogId}
**요약**: 서비스-카탈로그 조직 배포
**Operation ID**: `createServiceCatalogInFolder`

**설명**: 서비스-카탈로그를 조직에 배포합니다.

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
| 200 | 서비스-카탈로그 조직 배포 완료 | */*: `ResponseFolderInServiceCatalog` |

---

#### POST /org/service-catalogs
**요약**: 서비스-카탈로그 조직 배포
**Operation ID**: `createServiceCatalogInFolder_1`

**설명**: 다수의 서비스-카탈로그를 하나의 조직에 배포합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| page | query | integer | 아니오 | Zero-based page index (0..N) |
| size | query | integer | 아니오 | The size of the page to be returned |
| sort | query | array | 아니오 | Sorting criteria in the format: property,(asc|desc). Default sort order is ascending. Multiple sort criteria are supported. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `FolderInServiceCatalogsCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 서비스-카탈로그 조직 배포 완료 | */*: `ResponseListFolderInServiceCatalog` |

---

### Management / Org-Resource / Folder

#### POST /org/{orgId}/folder
**요약**: 폴더 생성
**Operation ID**: `createFolder_1`

**설명**: 폴더를 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | 사용자 ID. Gateway로부터 전달받는다. |
| orgId | path | string | 예 | 조직 ID |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 폴더 생성 완료 | */*: `ResponseFolderResponse` |
| 400 | 최대 Depth를 초과했거나, 부모 폴더가 다른 조직이거나, 조직 내 같은 이름이 존재 | */*: `Response` |

---

### Management / Menu

#### POST /menu/parent
**요약**: 상위 메뉴 등록
**Operation ID**: `registerParentMenu`

**설명**: status는 비공개로 설정되며, 기본 동작 기능은 미입력시 기본 기능을 따른다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ParentMenuCreateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

#### POST /menu/child
**요약**: 자식 메뉴 등록
**Operation ID**: `registerChildMenu`

**설명**: status는 비공개로 설정되며, 기본 동작 기능은 미입력시 기본 기능을 따른다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ChildMenuCreateCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseMenu` |

---

### Management / Log

#### POST /log/tag/from-csv
**요약**: 로그 태그 추가(form csv)
**Operation ID**: `addLogTagFromCsv`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| tagName | query | string | 예 |  |

**요청 본문**:

- **Content-Type**: `multipart/form-data`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | application/json: `ResponseString` |

---

### KTC / IAM-API

#### POST /ktc/interface/root
**요약**: 최초 IAM-ADMIN 계정 생성#internal
**Operation ID**: `createRoot`

**설명**: 최초 IAM-ADMIN 계정 생성 api. 각 망별로 kt unique id당 최초 1번만 호출이 가능. 계정에 랜덤 Uri 가 발송된다.

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `KtcCreateRootCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 조회에 성공했습니다. | */*: `ResponseKtcRoot` |

---

### Management / Ip-Pool

#### POST /ip-pool
**요약**: IP Pool 생성
**Operation ID**: `createIpPool`

**설명**: IP Pool 을 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `IpPoolCreateRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 201 | IP Pool 생성 성공 | */*: `ResponseBoolean` |

---

### Management / IP Pool Physical

#### POST /ip-pool/physicals
**요약**: IP Pool Physical 생성
**Operation ID**: `create`

**설명**: IP Pool Physical 레코드를 생성합니다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateIpPoolPhysicalCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 생성 완료. | */*: `ResponseObject` |

---

### interface-hub-test / admin

#### POST /interface/hub/admin
**요약**: 운영자 목록 검색 #internal
**Operation ID**: `getUserSearch`

**설명**: 운영자 목록 조회 허브 API

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `SearchBody`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 운영자 검색 성공 | */*: `ResponseListUserResponse` |

---

### Infra / Provider

#### POST /infra
**요약**: Root Infra 생성
**Operation ID**: `createInfraRoot`

**설명**: 인프라 최상단 폴더(=root infra)를 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateInfraFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0002 : 생성 완료 | */*: `ResponseInfraFolder` |
| 400 | MSTR-V1-0010 : 같은 이름의 Root Infra 존재. | */*: `Response` |

---

#### POST /infra/{rootInfraId}/folder
**요약**: Infra FolderResponse 생성
**Operation ID**: `createInfraFolder`

**설명**: 인프라 폴더를 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |
| rootInfraId | path | string | 예 | Root Infra의 ID |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateInfraFolderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0002 : 생성 완료 | */*: `ResponseInfraFolder` |
| 400 | MSTR-V1-0012 : 최대 깊이를 초과한 생성 요청 | */*: `Response` |
| 404 | MSTR-V1-0013 : 폴더 경로가 잘못 입력됨(infra에 folder가 속해있지않음) | */*: `Response` |

---

#### POST /infra/{rootInfraId}/folder/{folderId}/provider
**요약**: 공급자 연결(private)
**Operation ID**: `createPrivateProvider`

**설명**: private 공급자를 연결한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| rootInfraId | path | string | 예 | Root Infra의 ID |
| folderId | path | string | 예 | Infra Folder의 ID |
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ProviderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0002 : 연결 완료 | */*: `ResponseProvider` |
| 400 | MSTR-V1-0010 : 밸리데이션이 되지 않고 된 요청일 때 발생하는 예외입니다. | */*: `Response` |

---

#### POST /infra/provider
**요약**: 공급자 연결(public)
**Operation ID**: `createPublicProvider`

**설명**: public 공급자를 연결한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 | Gateway로부터 전달받는다. 입력할 필요 없음. |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `ProviderCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0002 : 연결 완료 | */*: `ResponseProvider` |
| 400 | MSTR-V1-0010 : 밸리데이션이 되지 않고 된 요청일 때 발생하는 예외입니다. | */*: `Response` |

---

#### POST /infra/provider/storage/connect/check
**요약**: S3 Object 연결 확인
**Operation ID**: `storageConnectCheck`

**설명**: S3 Object 연결 확인

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| s3Type | query | string | 아니오 | S3 타입(SWIFT, NETAPP, AWS) |
| s3AccessKey | query | string | 아니오 | S3 액세스 키 |
| s3SecretAccessKey | query | string | 아니오 | S3 시크릿 키 |
| s3Region | query | string | 아니오 | S3 리전 |
| s3Url | query | string | 아니오 | S3 URL |
| mgmtIp | query | string | 아니오 | (netapp) 관리 IP |
| mgmtId | query | string | 아니오 | (netapp) 관리 ID |
| mgmtPw | query | string | 아니오 | (netapp) 관리 비밀번호 |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `S3ObjectConnectCheck`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | COMMON_OK | */*: `ResponseObject` |

---

#### POST /infra/provider/connect
**요약**: 워크스페이스 / 공급자 연결
**Operation ID**: `connectWorkspace`

**설명**: 테넌트 Id를 입력받는데, public은 별도로 입력하지 않아도 된다. private은 입력은 받지만, 밸리데이션은 하지 않는다.

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateConnectCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0002 : 생성 완료 | */*: `ResponseWorkspaceConnection` |
| 400 | MSTR-V1-0011 : workspace / provider가 존재하지 않음. | */*: `Response` |

---

#### POST /infra/provider/connect/check
**요약**: 공급자 연결 확인
**Operation ID**: `connectCheck`

**설명**: 공급자 생성 전 각 제품별로 공급자 연결 확인한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| providerType | query | string | 아니오 | 공급자 타입 - 공통 |
| url | query | string | 아니오 | url - 공통 |
| accessKey | query | string | 아니오 | 엑세스 키 - aws |
| secretKey | query | string | 아니오 | 시크릿 키 - aws |
| adminId | query | string | 아니오 | 어드민 아이디 - 콘트라베이스 |
| adminPassword | query | string | 아니오 | 어드민 패스워드 - 콘트라베이스 |
| domain | query | string | 아니오 | 도메인 - 콘트라베이스 |

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | COMMON_OK | */*: `ResponseObject` |

---

#### POST /infra/ci-cd/connect
**요약**: 워크스페이스 / cicd 연결
**Operation ID**: `connectCicd`

**설명**: ci/cd 연결

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateCicdConnectCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseWorkspace` |

---

### Policy / Endpoint

#### POST /endpoints
**요약**: 엔드포인트 생성
**Operation ID**: `createEndpoint`

**설명**: 엔드포인트에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `Endpoint`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 생성 성공 | */*: `ResponseEndpoint` |

---

#### POST /endpoints/sync/{solution}
**요약**: API Docs를 통한 Endpoint 추출(감사로그 수집 대상 동기화 포함)
**Operation ID**: `test`

**설명**: 권한에 대하여 필터를 통한 검색 지원

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| solution | path | string | 예 |  |
| userId | header | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseEndpointInSolutionDTOResponse` |

---

#### POST /endpoints/auto-collected-endpoints
**요약**: 자동 수집된 엔드포인트 조회
**Operation ID**: `getAutoAuthorityEndpoint`

**설명**: 권한 생성을 위해 자동 수집한 엔드포인트 정보 조회

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `array`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 엔드포인트 조회 성공 | */*: `ResponseListEndpointRegExpApiDto` |

---

### Board / Board

#### POST /boards
**요약**: 커뮤니티 게시글 등록
**Operation ID**: `saveBoard`

**설명**: 커뮤니티 게시글 등록

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **타입**: `object`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardEntity` |

---

### Board / Category

#### POST /boards/categories
**요약**: 커뮤니티 게시글 카테고리 생성
**Operation ID**: `saveBoardCategory`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `SaveBoardCategoryRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardCategoryEntity` |

---

### Board / Sub Category

#### POST /boards/categories/sub
**요약**: 커뮤니티 게시글 서브 카테고리 생성
**Operation ID**: `saveBoardSubCategory`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `SaveBoardSubCategoryRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseBoardSubCategoryEntity` |

---

### Policy / Authority / Authority

#### POST /authorities
**요약**: 권한 생성
**Operation ID**: `createAuthority`

**설명**: 권한에 대한 생성 기능

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `AuthorityCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 권한 생성 성공 | */*: `ResponseAuthority` |

---

#### POST /authorities/basic/{solutionName}
**요약**: 기초 권한 동기화
**Operation ID**: `createBasicAuthority`

**설명**: 해당 솔루션에 존재하는 모든 엔드포인트를 조회 / 작업 두가지 분류로 나누어 기초권한으로 생성한다.

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |
| solutionName | path | string | 예 |  |

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | 권한 생성 성공 | */*: `ResponseString` |

---

### Management / Org-Resource

#### POST /admin/org-mapping-status
**요약**: 관리자 조직 매핑 상태 생성 #white-api
**Operation ID**: `saveOrgMappingStatus`

**설명**: 관리자 조직 매핑 상태 생성

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `CreateOrgMappingRequest`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | OK | */*: `ResponseUserOrgMappingResponse` |

---

### Admin / Group

#### POST /admin/group
**요약**: 사용자 그룹 생성
**Operation ID**: `createUserGroup_1`

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `UserCreateGroupCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 생성 성공 | */*: `ResponseAdminGroup` |

---

### Admin / Access-Control

#### POST /admin/access-control
**요약**: 관리자 / 관리자 그룹 접근제어 설정
**Operation ID**: `assignRole_1`

**설명**: 사용자와는 달리, 역할을 직접적으로 할당받는다. (관리자에는 배포라는 개념이 없음)

**파라미터**:

| 이름 | 위치 | 타입 | 필수 | 설명 |
|------|------|------|------|------|
| userId | header | string | 예 |  |

**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `AssignAdminRoleCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | MSTR-V1-0001 : 조회 성공 | */*: `ResponseString` |

---

### Access Control / Access Control

#### POST /acl
**요약**: Access Control CIDR 등록
**Operation ID**: `registerAccessControl`

**설명**: 접근 허용 할 CIDR을 등록합니다.</br>


**요청 본문**:

- **Content-Type**: `application/json`
- **스키마**: `AccessControlCommand`

**응답**:

| 상태 코드 | 설명 | 스키마 |
|-----------|------|--------|
| 200 | IDR 등록 성공 |  |
| 409 | 동일한 CIDR이 존재하여 등록 실패 |  |
| 400 | CIDR 유효성 검사 실패 |  |

---

## 관련 데이터 모델

### WriteServiceDeskTemplateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| serviceTargetId | string | 아니오 |  |
| catalogResourceTypeCd | string | 아니오 |  |
| providerId | string | 아니오 |  |
| tenantId | string | 아니오 |  |
| categoryId | string | 아니오 |  |
| platformId | string | 아니오 |  |
| imageFile | string | 아니오 |  |
| imageFilePath | string | 아니오 |  |
| provisionFile | string | 아니오 |  |
| provisionFilePath | string | 아니오 |  |
| configMap | object | 아니오 |  |
| yaml | string | 아니오 |  |
| readme | string | 아니오 |  |
| chartName | string | 아니오 |  |
| chartVersion | string | 아니오 |  |
| helmId | string | 아니오 |  |
| isSelfService | boolean | 아니오 |  |
| name | string | 아니오 |  |
| createUserId | string | 아니오 |  |
| updateUserId | string | 아니오 |  |
| createTime | string | 아니오 |  |
| updateTime | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |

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

### ServiceTypeApproverSaveRequest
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

### ServiceObjectApproverSaveRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| approverList | `string[]` | 아니오 |  |
| serviceObjectId | string | 아니오 |  |
| orgId | string | 아니오 |  |

---

### SaveProviderNavigatorRequest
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

### UserCreateGroupCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | 그룹명 |
| description | string | 아니오 | 그룹 설명 |
| groupEmail | string | 아니오 | 그룹 대표 메일 |
| orgId | string | 아니오 | 조직 id |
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

### RejectServiceRequestCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| reason | string | 아니오 |  |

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

### SaveServiceRequestCommentRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| content | string | 아니오 |  |
| parentId | string | 아니오 |  |
| createUserId | string | 아니오 |  |
| serviceRequestId | string | 아니오 |  |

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

### ResponseServicePresetResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServicePresetResponse` | 아니오 |  |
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

### WriteRequestOfServiceObjectCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |
| serviceObjectId | string | 아니오 |  |
| serviceDeskTemplateId | string | 아니오 |  |
| requestUserId | string | 아니오 |  |
| managerId | string | 아니오 |  |
| providerId | string | 아니오 |  |
| tenantId | string | 아니오 |  |
| workspaceId | string | 아니오 |  |
| requestTime | string | 아니오 |  |
| desiredEndTime | string | 아니오 |  |
| content | string | 아니오 |  |
| type | integer | 아니오 |  |
| requestTypeId | string | 아니오 |  |
| file | string | 아니오 |  |
| variables | string | 아니오 |  |
| detail | string | 아니오 |  |
| yaml | string | 아니오 |  |
| approveTime | string | 아니오 |  |
| progressTime | string | 아니오 |  |
| endTime | string | 아니오 |  |
| adminSetting | boolean | 아니오 | 관리자가 설정해야하는게 있는지 여부 |
| configMap | object | 아니오 | 사용자, 관리자가 설정한 설정값 |
| reason | string | 아니오 |  |
| scheduledTime | string | 아니오 |  |
| returnTime | string | 아니오 |  |
| isUserSelfService | boolean | 아니오 |  |
| isAdminSelfService | boolean | 아니오 |  |
| workflows | `string[]` | 아니오 |  |
| assignerInWorkflows | `string[]` | 아니오 |  |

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

### ServiceRequestReservationCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| callbackPath | string | 아니오 |  |
| solution | string | 아니오 |  |
| method | string | 아니오 |  |
| originalHeader | object | 아니오 |  |
| originalBody | object | 아니오 |  |

---

### ResponseServiceRequestReservation
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceRequestReservation` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ProvisionWithConfigMapCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| configMap | object | 아니오 | terraform, yaml 등 template에 있는 variables를 치환하기 위한 값 입니다. |
| detail | string | 아니오 | AdminSetting true일 경우 , SR detail 필드를 update하기 위한 값 |

---

### ResponseRequestOfServiceTypeInFolder
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `RequestOfServiceTypeInFolder` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### AdminSelfProvisioningCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| content | string | 아니오 |  |
| status | integer | 아니오 |  |
| requestTypeId | string | 아니오 |  |
| providerId | string | 아니오 |  |
| tenantId | string | 아니오 |  |
| workspaceId | string | 아니오 |  |
| serviceObjectId | string | 아니오 |  |
| serviceDeskTemplateId | string | 아니오 |  |
| type | integer | 아니오 |  |
| file | string | 아니오 |  |
| configMap | object | 아니오 |  |
| detail | string | 아니오 |  |
| yaml | string | 아니오 |  |

---

### CreateServiceRequestLogCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| message | string | 아니오 |  |
| requestOfServiceObjectId | string | 아니오 |  |
| status | integer | 아니오 |  |

---

### ResponseServiceRequestLog
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `ServiceRequestLog` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### WriteServiceObjectCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| description | string | 아니오 |  |
| status | integer | 아니오 |  |
| platformId | string | 아니오 |  |
| categoryId | string | 아니오 |  |
| image | string | 아니오 |  |
| file | string | 아니오 |  |
| yaml | string | 아니오 |  |
| readme | string | 아니오 |  |
| chartName | string | 아니오 |  |
| chartVersion | string | 아니오 |  |
| helmId | string | 아니오 |  |
| type | string | 아니오 |  |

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

### ServiceObjectsInServiceCatalogCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| serviceObjectIds | `string[]` | 아니오 |  |
| serviceCatalogId | string | 아니오 |  |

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

### RoleDeployCreateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | 배포 명 |
| description | string | 아니오 | 배포 설명 |
| roleIds | `string[]` | 아니오 | 역할 목록, id list. 주의 : role id지, deployed role id가 아님. |
| status | integer | 아니오 | 배포 상태. null로 입력시 1로 입력됨. |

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

### SaveProviderNavigatorBookmarkRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| globalMenuId | string | 아니오 |  |
| providerId | string | 아니오 |  |
| providerSub | string | 아니오 |  |

---

### PasswordWrapper
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| password | string | 아니오 |  |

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

### CreateFolderCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | NAME |
| description | string | 아니오 | DESCRIPTION |
| orgId | string | 아니오 | ORG ID |
| parentId | string | 아니오 | PARENT ID |
| status | integer | 아니오 | STATUS |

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

### FolderInServiceCatalogsCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| folderId | string | 아니오 |  |
| serviceCatalogIds | `string[]` | 아니오 |  |

---

### ResponseListFolderInServiceCatalog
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

### ParentMenuCreateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| nameKo | string | 아니오 |  |
| nameEn | string | 아니오 |  |
| description | string | 아니오 |  |
| path | string | 아니오 |  |
| globalMenuId | string | 아니오 |  |
| selector | string | 아니오 |  |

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

### ChildMenuCreateCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| nameKo | string | 아니오 |  |
| nameEn | string | 아니오 |  |
| description | string | 아니오 |  |
| path | string | 아니오 |  |
| parentId | string | 아니오 |  |
| selector | string | 아니오 |  |

---

### KtcCreateRootCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| email | string | 아니오 |  |
| name | string | 아니오 |  |
| clibServiceNo | string | 아니오 |  |
| ktcUniqueId | string | 아니오 |  |
| description | string | 아니오 |  |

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

### KtcSendAnnounceRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| ktcUniqueId | `string[]` | 아니오 |  |
| title | string | 아니오 |  |
| contents | string | 아니오 |  |
| targetType | string | 아니오 |  |
| announceType | string | 아니오 |  |
| deliveryType | string | 아니오 |  |

---

### IpPoolCreateRequest
*IP Pool 생성 요청 DTO*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | IP Pool 이름 |
| machineType | string | 아니오 | 물리/가상 여부 |
| cidr | string | 아니오 | CIDR |
| providerId | string | 아니오 | 공급자 ID (nullable) |
| providerTypeId | integer | 아니오 | 공급자 타입 ID (nullable) |
| description | string | 아니오 | 설명 (nullable) |

---

### CreateIpPoolPhysicalCommand
*물리 아이피 풀 생성 커맨드*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| ipPoolId | string | 아니오 | 연결할 IP Pool ID |
| machineName | string | 아니오 | 물리 장비 이름 |
| ipv4 | string | 아니오 | IPv4 주소 |
| description | string | 아니오 | 설명 |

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

### CreateInfraFolderCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 | NAME |
| description | string | 아니오 | DESCRIPTION |
| parentId | string | 아니오 | PARENT ID, root infra 생성시에는 미입력 |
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

### S3ObjectConnectCheck
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| s3Type | string | 아니오 |  |
| s3AccessKey | string | 아니오 |  |
| s3SecretAccessKey | string | 아니오 |  |
| s3Region | string | 아니오 |  |
| s3Url | string | 아니오 |  |
| mgmtIp | string | 아니오 |  |
| mgmtId | string | 아니오 |  |
| mgmtPw | string | 아니오 |  |

---

### CreateConnectCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| workspaceId | string | 아니오 | WORKSPACE ID |
| tenantId | string | 아니오 | TENANT ID |
| tenantName | string | 아니오 | TENANT NAME |
| providerId | string | 아니오 | PROVIDER ID |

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

### CreateCicdConnectCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| workspaceId | string | 아니오 |  |
| cicdProjectName | string | 아니오 |  |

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

### ResponseEndpointInSolutionDTOResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `EndpointInSolutionDTOResponse` | 아니오 |  |
| totalPage | integer | 아니오 | TOTAL PAGES |
| currentPage | integer | 아니오 | CURRENT PAGE |
| totalCount | integer | 아니오 | TOTAL ELEMENTS |
| pageSize | integer | 아니오 | PAGE SIZE |

---

### ResponseListEndpointRegExpApiDto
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

### SaveBoardCategoryRequest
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

### SaveBoardSubCategoryRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| name | string | 아니오 |  |
| status | integer | 아니오 |  |
| categoryId | string | 아니오 |  |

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

### CreateOrgMappingRequest
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| orgId | string | 아니오 |  |
| mappingStatus | string | 아니오 |  |

---

### ResponseUserOrgMappingResponse
*공통 응답 결과*

**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| returnCode | string | 예 | CODE |
| returnMessage | string | 예 | MESSAGE |
| timestamp | string | 예 | TIMESTAMP |
| data | `UserOrgMappingResponse` | 아니오 |  |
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

### AccessControlCommand
**타입**: `object`

**프로퍼티**:

| 이름 | 타입 | 필수 | 설명 |
|------|------|------|------|
| ipAddress | string | 아니오 |  |
| cidr | integer | 아니오 |  |
| description | string | 아니오 |  |

---

# MNRP-GO-15: Table/Search/Paging 정책

**페이지 ID**: 2107310557  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310557/MNRP-GO-15+Table+Search+Paging  
**최종 수정**: 2025-08-13T10:26:47.028Z  
**작성자**: 최두영  
**경로**: MNRP-GO-15: Table/Search/Paging 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.22 | 초안 작성 |

### 목차

---

none

---

## 1. 테이블 구조 정책

### 1.1 테이블 설계 원칙

Maestro Integration Backend Agent의 테이블 구조는 다음 설계 원칙을 따름

| 원칙 | 설명 |
| --- | --- |
| 표준화된 네이밍 | 테이블 이름은 접두사와 스네이크 케이스 조합(`cm_resource`, `MSTR_WORKSPACE`)으로 도메인과 용도 식별 |
| 명시적 테이블 정의 | `TableName()` 메서드로 테이블 이름 명시. ORM 암묵적 네이밍 규칙 의존성 제거 |
| JSON 태그 일관성 | JSON 직렬화 태그(camelCase, `omitempty`)로 API 응답 포맷 일관성 및 null 값 제거 |

### 1.2 주요 테이블 구조

Maestro Integration Backend Agent 시스템에서는 크게 두 가지 스타일의 테이블 구조가 사용됨

#### 1.2.1 CM(Common Management) 테이블 구조

CM 테이블은 리소스 관리와 관련된 테이블로, 주로 `cm_` 접두사를 사용함

```go
// 리소스 기본 정보
type CmResource struct {
    ID             uint   `gorm:"column:id;primaryKey" json:"id"`
    ProviderID     uint   `gorm:"column:provider_id;not null" json:"providerId"`
    ResourceTypeID int    `gorm:"column:resource_type_id;not null" json:"resourceTypeId"`
    UUID           string `gorm:"column:uuid" json:"uuid,omitempty"`
    ResourceName   string            `gorm:"column:resource_name" json:"resourceName,omitempty"`
    ResourceDesc   string            `gorm:"column:resource_desc" json:"resourceDesc,omitempty"`
    Attrs          []CmResourceAttr  `gorm:"foreignKey:ResourceID;constraint:OnDelete:CASCADE" json:"attrs"` // 연관관계
}

func (CmResource) TableName() string {
    return "cm_resource"
}

// 리소스 속성 정보
type CmResourceAttr struct {
    ID          uint   `gorm:"column:id;primaryKey" json:"id"`
    ResourceID  uint   `gorm:"column:resource_id;not null;index" json:"resourceId"` // FK
    Key         string `gorm:"column:key" json:"key"`
    Value       string `gorm:"column:value" json:"value"`
    Description string `gorm:"column:description" json:"description,omitempty"`
    ValueType   string `gorm:"column:value_type" json:"valueType,omitempty"`
}

func (CmResourceAttr) TableName() string {
    return "cm_resource_attr"
}
```

#### 1.2.2 MSTR(Maestro) 테이블 구조

MSTR 테이블은 비즈니스 도메인 정보를 저장하는 테이블로, `MSTR_` 접두사를 사용함

```go
// 워크스페이스 정보
type Workspace struct {
    ID              string     `gorm:"column:id;primaryKey;type:varchar(36);default:uuid()" json:"id"`
    Name            string     `gorm:"column:name;type:varchar(127);not null" json:"name"`
    Description     *string    `gorm:"column:description;type:text" json:"description,omitempty"`
    FolderID        string     `gorm:"column:folder_id;type:varchar(36);not null" json:"folderId"`
    CreateUserID    *string    `gorm:"column:create_user_id;type:varchar(36)" json:"createUserId,omitempty"`
    CreateTime      *time.Time `gorm:"column:create_time" json:"createTime,omitempty"`
    UpdateUserID    *string    `gorm:"column:update_user_id;type:varchar(36)" json:"updateUserId,omitempty"`
    UpdateTime      *time.Time `gorm:"column:update_time" json:"updateTime,omitempty"`
    Status          int        `gorm:"column:status;default:0" json:"status"`
    OrgID           *string    `gorm:"column:org_id;type:varchar(36)" json:"orgId,omitempty"`
    CicdProjectName *string    `gorm:"column:cicd_project_name;type:varchar(500);unique" json:"cicdProjectName,omitempty"`
    Bookmark        *int8      `gorm:"column:bookmark;type:tinyint(4)" json:"bookmark,omitempty"`
}

func (Workspace) TableName() string {
    return "MSTR_WORKSPACE"
}

// 워크스페이스 연결 정보
type WorkspaceConnection struct {
    ID          string     `gorm:"column:id;primaryKey;type:varchar(36);default:uuid()" json:"id"`
    WorkspaceID string     `gorm:"column:workspace_id;type:varchar(36);not null" json:"workspaceId"`
    ProviderID  *string    `gorm:"column:provider_id;type:varchar(36)" json:"providerId,omitempty"`
    TenantName  string     `gorm:"column:tenant_name;type:varchar(127);not null;default:'Default'" json:"tenantName"`
    TenantID    *string    `gorm:"column:tenant_id;type:varchar(36)" json:"tenantId,omitempty"`
    CreateTime  *time.Time `gorm:"column:create_time;default:CURRENT_TIMESTAMP" json:"createTime"`

    // 관계 정의
    Workspace *Workspace `gorm:"foreignKey:WorkspaceID;references:ID;constraint:OnDelete:CASCADE" json:"-"`
    Provider  *Provider  `gorm:"foreignKey:ProviderID;references:ID;constraint:OnDelete:CASCADE" json:"-"`
}

func (WorkspaceConnection) TableName() string {
    return "MSTR_WORKSPACE_CONNECTION"
}
```

#### 1.2.3 미터링 관련 테이블 구조

미터링 및 데이터 수집과 관련된 테이블 구조도 정의되어 있음

```go
// 미터링 수집 데이터 관련 테이블
type MeteringFlavorSummary struct {
    ID           string    `gorm:"type:varchar(36);primaryKey" json:"id"` // UUID
    FlavorId     string    `gorm:"type:varchar(64);not null" json:"flavorId"`
    FlavorName   string    `gorm:"type:varchar(255);not null" json:"flavorName"`
    ProviderId   string    `gorm:"type:varchar(64);not null" json:"providerId"`
    ProviderType int       `gorm:"type:int(11);default:0" json:"providerType"`
    ResourceType string    `gorm:"type:varchar(100)" json:"resourceType"`
    Date         time.Time `gorm:"type:date;not null" json:"date"`
    CreatedAt    time.Time `gorm:"autoCreateTime;not null" json:"createdAt"`

    VmUsages      []MeteringVmUsage        `gorm:"foreignKey:FlavorSummaryID;constraint:OnDelete:CASCADE" json:"vmUsages"`
    NetworkUsages []MeteringVmNetworkUsage `gorm:"foreignKey:FlavorSummaryID;constraint:OnDelete:CASCADE" json:"networkUages"`
    DiskUsages    []MeteringVmDiskUsage    `gorm:"foreignKey:FlavorSummaryID;constraint:OnDelete:CASCADE" json:"diskUsages"`
}

func (MeteringFlavorSummary) TableName() string {
    return "metering_flavor_summary"
}

```

### 1.3 관계 정의 방식

Maestro Integration Backend Agent에서는 GORM을 활용하여 테이블 간 관계를 정의함

1. **일대다(One-to-Many) 관계**

```go
// 예: FlavorSummary와 VmUsage 간 일대다 관계
type MeteringFlavorSummary struct {
    ID           string    `gorm:"type:varchar(36);primaryKey" json:"id"`
    // 다른 필드들...
    
    VmUsages []MeteringVmUsage `gorm:"foreignKey:FlavorSummaryID;constraint:OnDelete:CASCADE" json:"vmUsages"`
}

type MeteringVmUsage struct {
    ID              string `gorm:"type:varchar(36);primaryKey" json:"id"`
    FlavorSummaryID string `gorm:"type:varchar(36);not null;index" json:"flavorSummaryId"`
    // 다른 필드들...
}

```

2. **다대일(Many-to-One) 관계**

```go
// 예: WorkspaceConnection과 Workspace/Provider 간 다대일 관계
type WorkspaceConnection struct {
    ID          string     `gorm:"column:id;primaryKey;type:varchar(36)" json:"id"`
    WorkspaceID string     `gorm:"column:workspace_id;type:varchar(36);not null" json:"workspaceId"`
    ProviderID  *string    `gorm:"column:provider_id;type:varchar(36)" json:"providerId,omitempty"`
    // 다른 필드들...

    // 관계 정의
    Workspace *Workspace `gorm:"foreignKey:WorkspaceID;references:ID;constraint:OnDelete:CASCADE" json:"-"`
    Provider  *Provider  `gorm:"foreignKey:ProviderID;references:ID;constraint:OnDelete:CASCADE" json:"-"`
}

```

3. **부모-자식 관계 처리**

```go
// 예: 리소스 간 부모-자식 관계
type CmResourceRelation struct {
    ID               uint `gorm:"column:id;primaryKey"`      // 관계 ID
    ResourceID       uint `gorm:"column:resource_id"`        // 리소스 ID
    ParentResourceID uint `gorm:"column:parent_resource_id"` // 부모 리소스 ID
}

func (CmResourceRelation) TableName() string {
    return "cm_resource_relation"
}

```

## 2. 검색 메커니즘

### 2.1 데이터베이스 쿼리 방식

Maestro Integration Backend Agent는 다음과 같은 데이터베이스 쿼리 방식 사용

#### 2.1.1 Raw SQL 쿼리

복잡한 조회나 성능이 중요한 경우 Raw SQL 활용. ORM 추상화 우회로 최적화된 쿼리 직접 작성하여 성능 병목 해소 및 복잡한 조인 처리

```go
// 프로바이더 UUID 조회 예시
func (r *repositoryImpl) GetProviderUuidsByResourceUuids(resourceUuids []string) (map[string]string, error) {
    type result struct {
        ResourceUuid string `gorm:"column:resource_uuid"`
        ProviderUuid string `gorm:"column:provider_uuid"`
    }

    var results []result
    sql := `SELECT DISTINCT cr.uuid AS resource_uuid, cp.uuid AS provider_uuid
            FROM cm_resource cr JOIN cm_provider cp on cr.provider_id = cp.id
            WHERE cr.uuid IN (?) 
                AND resource_type_id = 1004;`

    if err := r.db.Raw(sql, resourceUuids).Scan(&results).Error; err != nil {
        if errors.Is(err, gorm.ErrRecordNotFound) {
            return make(map[string]string), nil
        }
        return nil, err
    }

    providerMap := make(map[string]string, len(results))
    for _, r := range results {
        providerMap[r.ResourceUuid] = r.ProviderUuid
    }

    return providerMap, nil
}

```

#### 2.1.2 SQL 조건 생성 함수

동적 쿼리 생성을 위한 함수 정의. SQL 인젝션 방지 및 코드 재사용성 향상. 복잡한 WHERE 절 모듈화

```go
// 프로바이더 조건 SQL 생성
func MakeWhereSqlByProviders(providers []string) string {
    if len(providers) == 0 {
        return ""
    }
    return "AND cp.uuid IN ?"
}

// 테넌트 조건 SQL 생성
func MakeWhereSqlByTenants(tenants []string, resourceName string) string {
    var result string

    lower := strings.ToLower(resourceName)
    if len(tenants) == 0 {
        return ""
    }

    if strings.Contains(lower, "aws") {
        result = fmt.Sprintf("where SUBSTRING(result.availabilityZone,1,CHAR_LENGTH(result.availabilityZone) - 1) in ?")
    } else if strings.Contains(lower, "vsphere") {
        result = fmt.Sprintf("where result.tenantId in ?")
    }
    return result
}

```

#### 2.1.3 GORM 쿼리 빌더

GORM 체이닝 메서드 활용한 쿼리 빌드 패턴 적용. 타입 안전성 제공, SQL 인젝션 방지, 코드 가독성 향상

```go
// 예: K8s 클러스터 조회
func SelectCmProviderK8s(db *gorm.DB) ([]model.CmProvider, error) {
    var cmProviderList []model.CmProvider
    r := db.Select("id", "uuid", "name", "provider_type_id").Where("provider_type_id = ?", 2).Find(&cmProviderList)
    if r.Error != nil {
        return nil, r.Error
    }
    return cmProviderList, nil
}

// 예: 특정 조건에 맞는 리소스 조회
func SelectCmResource(db *gorm.DB, providerId int) []model.CmResource {
    var cmResource []model.CmResource
    db.Table("cm_resource").
        Select("id", "uuid", "resource_type_id", "provider_id").
        Where("provider_id = ? AND resource_type_id IN ?", providerId, []int{
            constants.K8S_CLUSTER, constants.K8S_NAMESPACE, constants.K8S_NODE,
            constants.K8S_CONTAINER, constants.K8S_POD, constants.K8S_SERVICE}).
        Find(&cmResource)
    return cmResource
}
```

### 2.2 OpenSearch 사용 정책

대용량 미터링 데이터와 로그 분석을 위해 OpenSearch 사용함. Elasticsearch 호환 검색 엔진으로 분산 아키텍처 통한 실시간 검색 및 분석 제공

#### 2.2.1 OpenSearch 클라이언트 초기화

```go
// OpenSearch 클라이언트 초기화
func InitOpensearch(config *config.OpensearchConfig) error {
    cfg := opensearch.Config{
        Addresses: config.Addresses,
        Username:  config.Username,
        Password:  config.Password,
        Transport: &http.Transport{
            TLSClientConfig: &tls.Config{
                InsecureSkipVerify: true,
            },
        },
    }

    var err error
    client, err = opensearch.NewClient(cfg)
    if err != nil {
        return fmt.Errorf("OpenSearch 클라이언트 생성 실패: %v", err)
    }

    // 연결 테스트
    info, err := client.Info()
    if err != nil {
        return fmt.Errorf("OpenSearch 연결 테스트 실패: %v", err)
    }
    defer info.Body.Close()

    if info.IsError() {
        return fmt.Errorf("OpenSearch 연결 에러: %s", info.String())
    }

    log.Info("OpenSearch 연결 성공")
    return nil
}
```

#### 2.2.2 벌크 API를 통한 데이터 저장

대용량 데이터 저장 시 벌크 API 사용함. 단일 HTTP 요청으로 다수 문서 인덱스화. 네트워크 오버헤드 감소, 인덱싱 속도 향상.

```go
// Bulk API를 사용한 저장
func (r *repositoryImpl) saveBulkAPI(client interface{}, indexName string, documents []map[string]interface{}) error {
    osClient := opensearch.GetClient()
    if osClient == nil {
        return fmt.Errorf("OpenSearch 클라이언트를 가져올 수 없습니다")
    }

    var bulkBody bytes.Buffer

    for _, doc := range documents {
        // Action 라인 (index action)
        action := map[string]interface{}{
            "index": map[string]interface{}{
                "_index": indexName,
            },
        }

        actionJSON, err := json.Marshal(action)
        if err != nil {
            log.Errorf("Action JSON 변환 실패: %v", err)
            continue
        }

        // Document 라인
        docJSON, err := json.Marshal(doc)
        if err != nil {
            log.Errorf("Document JSON 변환 실패: %v", err)
            continue
        }

        // Bulk 형식: action\ndocument\n
        bulkBody.Write(actionJSON)
        bulkBody.WriteString("\n")
        bulkBody.Write(docJSON)
        bulkBody.WriteString("\n")
    }

    // Bulk API 호출
    resp, err := osClient.Bulk(
        strings.NewReader(bulkBody.String()),
        osClient.Bulk.WithIndex(indexName),
        osClient.Bulk.WithRefresh("false"), // 성능 향상을 위해 refresh 비활성화
    )
    
    // 응답 처리...
    
    return nil
}
```

#### 2.2.3 서킷 브레이커 패턴 적용

서킷 브레이커 패턴으로 OpenSearch 부하 관리함. 분산 시스템의 장애 전파 방지 메커니즘. 메모리 한계 초과나 부하 상황에서 점진적 재시도로 시스템 안정성 확보

```go
// Circuit Breaker 오류 시 재시도하는 저장 함수
func (r *repositoryImpl) saveWithRetry(client interface{}, indexName string, documents []map[string]interface{},
    memConfig *config.MemoryOptimizationConfig, circuitConfig *config.CircuitBreakerConfig) error {

    var lastErr error

    for attempt := 0; attempt <= circuitConfig.MaxRetries; attempt++ {
        err := r.saveBulkDocuments(client, indexName, documents, memConfig.EnableBulkAPI)
        if err == nil {
            if attempt > 0 {
                log.Infof("재시도 %d번째에서 저장 성공", attempt)
            }
            return nil
        }

        lastErr = err

        // Circuit Breaker 오류인지 확인
        if strings.Contains(err.Error(), "circuit_breaking_exception") ||
            strings.Contains(err.Error(), "Too Many Requests") ||
            strings.Contains(err.Error(), "429") {
            if attempt < circuitConfig.MaxRetries {
                waitTime := time.Duration(circuitConfig.RetryDelay) * time.Second
                log.Warnf("Circuit Breaker 감지, %d초 후 재시도 (%d/%d)",
                    circuitConfig.RetryDelay, attempt+1, circuitConfig.MaxRetries)
                time.Sleep(waitTime)
                continue
            }
        }

        // Circuit Breaker가 아닌 다른 오류는 즉시 실패
        break
    }

    return fmt.Errorf("최대 재시도 횟수 초과: %v", lastErr)
}
```

### 2.3 비동기 작업 처리

장시간 실행 작업을 위한 비동기 처리 구조 구현함. 요청-응답 모델 분리로 클라이언트 블로킹 방지. 작업 상태 추적 및 재시도 메커니즘으로 데이터 처리 신뢰성 보장.

```go
// 비동기 작업 요청 구조체
type AsyncTaskRequest struct {
    ID                string            `gorm:"column:id;primaryKey;type:varchar(36)" json:"id,omitempty"`
    TaskID            string            `gorm:"column:task_id;unique;type:varchar(36)" json:"taskId,omitempty"`
    ProviderID        string            `gorm:"column:provider_id;type:varchar(64)" json:"providerId,omitempty"`
    QueueName         string            `gorm:"column:queue_name;type:varchar(128)" json:"queueName,omitempty"`
    TaskName          string            `gorm:"column:task_name;type:varchar(64)" json:"taskName,omitempty"`
    RequestedAt       *time.Time        `gorm:"column:requested_at;autoCreateTime" json:"requestedAt,omitempty"`
    RequestedAtMillis int64             `gorm:"column:requested_at_millis;" json:"requestedAtMillis,omitempty"`
    Results           []AsyncTaskResult `gorm:"foreignKey:TaskID;references:TaskID" json:"results,omitempty"`
}
```

```go
// 비동기 작업 결과 구조체
type AsyncTaskResult struct {
    ID               string     `gorm:"column:id;primaryKey;type:varchar(36)" json:"id,omitempty"`
    TaskID           string     `gorm:"column:task_id;type:varchar(36);index" json:"taskId,omitempty"`
    Status           string     `gorm:"column:status;type:varchar(32)" json:"status,omitempty"`
    StartedAt        *time.Time `gorm:"column:started_at" json:"startedAt,omitempty"`
    FinishedAt       *time.Time `gorm:"column:finished_at" json:"finishedAt,omitempty"`
    StartedAtMillis  int64      `gorm:"column:started_at_millis" json:"startedAtMillis,omitempty"`
    FinishedAtMillis int64      `gorm:"column:finished_at_millis" json:"finishedAtMillis,omitempty"`
    ErrorMessage     string     `gorm:"column:error_message;type:text" json:"errorMessage,omitempty"`
    RetryCount       uint       `gorm:"column:retry_count;default:0" json:"retryCount,omitempty"`
}
```

## 3. 데이터 조회 및 페이징 전략

현재 Maestro Integration Backend Agent 코드베이스에서 명시적 페이징 구현은 확인되지 않음. 그러나 데이터 조회 시 효율적 처리를 위한 다음 패턴 추론 가능함

### 3.1 데이터 필터링 방식

조건을 동적으로 적용하는 필터링 패턴 사용함. 단일 엔드포인트에서 다양한 필터링 요구사항 유연하게 처리. 코드 중복 최소화

```go
// 조건에 따른 데이터 필터링
func (r *repository) FindByConditions(conditions map[string]interface{}) ([]Entity, error) {
    var entities []Entity
    
    query := r.db.Model(&Entity{})
    
    // 조건 적용
    for field, value := range conditions {
        query = query.Where(field, value)
    }
    
    // 쿼리 실행
    if err := query.Find(&entities).Error; err != nil {
        return nil, err
    }
    
    return entities, nil
}
```

### 3.2 쿼리 최적화 전략

대량 데이터 조회 시 최적화 전략 적용하였으며 데이터베이스 부하 감소 및 응답 시간 개선에 중요

#### 3.2.1 필요한 필드만 선택

프로젝션 최적화로 필요 필드만 선택적 조회함. 네트워크 트래픽과 메모리 사용량 감소. 대용량 테이블에서 성능 향상 효과 큼

```go
// 필요한 필드만 선택하여 조회
db.Table("cm_resource").
    Select("id", "uuid", "resource_type_id", "provider_id").
    Where("provider_id = ?", providerId).
    Find(&result)
```

#### 3.2.2 복합 조건 사용

복합 WHERE 조건으로 인덱스 활용도 향상함. 적절한 인덱스와 함께 사용 시 대량 데이터 필터링 성능 개선

```go
// 복합 조건 활용
db.Where("provider_id = ? AND resource_type_id IN ?", providerId, []int{
    constants.K8S_CLUSTER, constants.K8S_NAMESPACE, constants.K8S_NODE,
    constants.K8S_CONTAINER, constants.K8S_POD, constants.K8S_SERVICE}).
    Find(&result)
```

#### 3.2.3 배치 처리

대량 데이터 처리 시 배치 기법 적용함. 메모리 사용량 제어, 데이터베이스 락 경합 감소. 대량 삭제/갱신 작업에서 트랜잭션 오버헤드 최소화

```go
// 배치 처리 예시
func DeleteCmResourceBySlice(db *gorm.DB, deletes []model.CmResource) {
    var providerUUIDs []struct {
        ProviderID int
        UUID       string
    }

    for _, res := range deletes {
        providerUUIDs = append(providerUUIDs, struct {
            ProviderID int
            UUID       string
        }{ProviderID: res.ProviderID, UUID: res.UUID})
    }

    db.Where(providerUUIDs).Delete(&model.CmResource{})
}
```

4.1 객체 패턴 활용

객체 지향 설계 원칙을 데이터 모델링에 적용하여 재사용성과 확장성을 높일 수 있음

# 4. GORM을 활용한 일반적인 페이징 처리

## 4.1 기본 페이징 구조체 정의

먼저 페이징 처리에 필요한 기본 구조체를 정의함

```go
package models

import "math"

// Pagination 은 페이징 처리에 필요한 정보를 담는 구조체입니다.
type Pagination struct {
    Page       int   `json:"page"`        // 현재 페이지 번호
    PageSize   int   `json:"page_size"`   // 페이지당 항목 수
    TotalRows  int64 `json:"total_rows"`  // 전체 데이터 수
    TotalPages int   `json:"total_pages"` // 전체 페이지 수
}

// NewPagination 은 새로운 Pagination 인스턴스를 생성합니다.
func NewPagination(page, pageSize int) *Pagination {
    // 페이지 번호는 최소 1
    if page < 1 {
        page = 1
    }
    
    // 페이지 크기는 최소 10, 최대 100
    if pageSize < 10 {
        pageSize = 10
    }
    if pageSize > 100 {
        pageSize = 100
    }
    
    return &Pagination{
        Page:     page,
        PageSize: pageSize,
    }
}

// GetOffset 은 SQL OFFSET 값을 계산합니다.
func (p *Pagination) GetOffset() int {
    return (p.Page - 1) * p.PageSize
}

// SetTotalRows 는 전체 데이터 수를 설정하고 전체 페이지 수를 계산합니다.
func (p *Pagination) SetTotalRows(totalRows int64) {
    p.TotalRows = totalRows
    p.TotalPages = int(math.Ceil(float64(totalRows) / float64(p.PageSize)))
}
```

## 4.2 기본 페이징 처리 함수 구현

다음은 GORM을 사용한 기본적인 페이징 처리 함수

```go
package repository

import (
    "your-project/models"
    "gorm.io/gorm"
)

// UserRepository는 사용자 데이터 접근을 위한 저장소입니다.
type UserRepository struct {
    db *gorm.DB
}

// NewUserRepository는 새로운 UserRepository 인스턴스를 생성합니다.
func NewUserRepository(db *gorm.DB) *UserRepository {
    return &UserRepository{db: db}
}

// FindAll은 페이징 처리된 사용자 목록을 반환합니다.
func (r *UserRepository) FindAll(pagination *models.Pagination) ([]models.User, error) {
    var users []models.User
    var totalRows int64
    
    // 전체 레코드 수 조회
    if err := r.db.Model(&models.User{}).Count(&totalRows).Error; err != nil {
        return nil, err
    }
    
    // 페이지네이션 정보 업데이트
    pagination.SetTotalRows(totalRows)
    
    // 페이징 처리된 데이터 조회
    if err := r.db.Offset(pagination.GetOffset()).
                  Limit(pagination.PageSize).
                  Find(&users).Error; err != nil {
        return nil, err
    }
    
    return users, nil
}
```

## 4.3 필터링과 정렬을 포함한 페이징 처리

보다 복잡한 쿼리에 페이징을 적용하는 방법

```go
// FindByDepartment는 특정 부서의 사용자를 페이징 처리하여 반환합니다.
func (r *UserRepository) FindByDepartment(departmentID uint, pagination *models.Pagination) ([]models.User, error) {
    var users []models.User
    var totalRows int64
    
    // 조건이 적용된 쿼리에서 전체 레코드 수 조회
    if err := r.db.Model(&models.User{}).
                   Where("department_id = ?", departmentID).
                   Count(&totalRows).Error; err != nil {
        return nil, err
    }
    
    // 페이지네이션 정보 업데이트
    pagination.SetTotalRows(totalRows)
    
    // 조건과 정렬이 적용된 페이징 처리 쿼리
    if err := r.db.Where("department_id = ?", departmentID).
                  Order("created_at desc").
                  Offset(pagination.GetOffset()).
                  Limit(pagination.PageSize).
                  Find(&users).Error; err != nil {
        return nil, err
    }
    
    return users, nil
}
```

## 4.4 다양한 조건을 가진 동적 쿼리의 페이징 처리

동적으로 조건이 추가되는 쿼리에 페이징을 적용하는 방법

```go
// UserFilter는 사용자 검색 필터입니다.
type UserFilter struct {
    Name       string
    Email      string
    Status     string
    Department uint
}

// FindWithFilter는 필터 조건에 맞는 사용자를 페이징 처리하여 반환합니다.
func (r *UserRepository) FindWithFilter(filter UserFilter, pagination *models.Pagination) ([]models.User, error) {
    var users []models.User
    var totalRows int64
    
    // 기본 쿼리 빌더
    query := r.db.Model(&models.User{})
    
    // 필터 조건 적용
    if filter.Name != "" {
        query = query.Where("name LIKE ?", "%"+filter.Name+"%")
    }
    
    if filter.Email != "" {
        query = query.Where("email LIKE ?", "%"+filter.Email+"%")
    }
    
    if filter.Status != "" {
        query = query.Where("status = ?", filter.Status)
    }
    
    if filter.Department != 0 {
        query = query.Where("department_id = ?", filter.Department)
    }
    
    // 전체 레코드 수 조회
    if err := query.Count(&totalRows).Error; err != nil {
        return nil, err
    }
    
    // 페이지네이션 정보 업데이트
    pagination.SetTotalRows(totalRows)
    
    // 페이징 처리된 데이터 조회
    if err := query.Order("id desc").
                  Offset(pagination.GetOffset()).
                  Limit(pagination.PageSize).
                  Find(&users).Error; err != nil {
        return nil, err
    }
    
    return users, nil
}
```

## 4.5 조인을 포함한 페이징 처리

다른 테이블과의 조인이 필요한 쿼리에 페이징을 적용하는 방법

```go
// UserWithDepartment는 부서 정보가 포함된 사용자 정보입니다.
type UserWithDepartment struct {
    ID           uint   `json:"id"`
    Name         string `json:"name"`
    Email        string `json:"email"`
    DepartmentID uint   `json:"department_id"`
    DeptName     string `json:"dept_name"`
}

// FindWithDepartment는 부서 정보가 포함된 사용자 목록을 페이징 처리하여 반환합니다.
func (r *UserRepository) FindWithDepartment(pagination *models.Pagination) ([]UserWithDepartment, error) {
    var users []UserWithDepartment
    var totalRows int64
    
    // 조인 쿼리를 사용한 전체 레코드 수 조회
    countQuery := r.db.Table("users u").
                    Joins("LEFT JOIN departments d ON u.department_id = d.id").
                    Where("u.deleted_at IS NULL")
    
    if err := countQuery.Count(&totalRows).Error; err != nil {
        return nil, err
    }
    
    // 페이지네이션 정보 업데이트
    pagination.SetTotalRows(totalRows)
    
    // 조인 쿼리를 사용한 페이징 처리 데이터 조회
    query := r.db.Table("users u").
               Select("u.id, u.name, u.email, u.department_id, d.name as dept_name").
               Joins("LEFT JOIN departments d ON u.department_id = d.id").
               Where("u.deleted_at IS NULL").
               Order("u.id desc").
               Offset(pagination.GetOffset()).
               Limit(pagination.PageSize)
    
    if err := query.Scan(&users).Error; err != nil {
        return nil, err
    }
    
    return users, nil
}
```

## 4.6 HTTP 핸들러에서의 페이징 처리

웹 애플리케이션에서 HTTP 요청에 페이징을 적용하는 방법

```go
package handlers

import (
    "net/http"
    "strconv"
    
    "your-project/models"
    "your-project/repository"
    
    "github.com/gin-gonic/gin"
)

type UserHandler struct {
    userRepo *repository.UserRepository
}

func NewUserHandler(userRepo *repository.UserRepository) *UserHandler {
    return &UserHandler{userRepo: userRepo}
}

// GetUsers는 페이징 처리된 사용자 목록을 반환하는 HTTP 핸들러입니다.
func (h *UserHandler) GetUsers(c *gin.Context) {
    // URL 쿼리 파라미터에서 페이지 정보 추출
    page, _ := strconv.Atoi(c.DefaultQuery("page", "1"))
    pageSize, _ := strconv.Atoi(c.DefaultQuery("page_size", "10"))
    
    // 페이지네이션 객체 생성
    pagination := models.NewPagination(page, pageSize)
    
    // 필터 파라미터 추출
    name := c.Query("name")
    email := c.Query("email")
    status := c.Query("status")
    departmentID, _ := strconv.Atoi(c.DefaultQuery("department_id", "0"))
    
    // 필터 객체 생성
    filter := repository.UserFilter{
        Name:       name,
        Email:      email,
        Status:     status,
        Department: uint(departmentID),
    }
    
    // 저장소에서 페이징 처리된 데이터 조회
    users, err := h.userRepo.FindWithFilter(filter, pagination)
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
        return
    }
    
    // 페이징 정보와 함께 응답
    c.JSON(http.StatusOK, gin.H{
        "data": users,
        "pagination": pagination,
    })
}
```

## 4.7 효율적인 페이징을 위한 방법

### 4.7.1 대용량 데이터 처리 시 커서 기반 페이징

```go
// CursorPagination은 커서 기반 페이징 정보를 담는 구조체입니다.
type CursorPagination struct {
    Cursor   string `json:"cursor"`    // 다음 페이지 커서
    PageSize int    `json:"page_size"` // 페이지당 항목 수
    HasMore  bool   `json:"has_more"`  // 더 많은 데이터 존재 여부
}

// FindUsersByCursor는 커서 기반 페이징을 사용하여 사용자 목록을 반환합니다.
func (r *UserRepository) FindUsersByCursor(cursor string, pageSize int) ([]models.User, *CursorPagination, error) {
    var users []models.User
    
    // 커서 ID 파싱
    cursorID := uint(0)
    if cursor != "" {
        id, err := strconv.ParseUint(cursor, 10, 32)
        if err != nil {
            return nil, nil, err
        }
        cursorID = uint(id)
    }
    
    // 요청한 크기보다 1개 더 가져와 다음 페이지 존재 여부 확인
    query := r.db.Limit(pageSize + 1)
    
    // 커서가 있는 경우 커서 이후의 레코드만 조회
    if cursorID > 0 {
        query = query.Where("id < ?", cursorID)
    }
    
    // ID 내림차순 정렬 (최신순)
    if err := query.Order("id desc").Find(&users).Error; err != nil {
        return nil, nil, err
    }
    
    pagination := &CursorPagination{
        PageSize: pageSize,
        HasMore:  false,
    }
    
    // 다음 페이지가 있는 경우
    if len(users) > pageSize {
        pagination.HasMore = true
        pagination.Cursor = strconv.FormatUint(uint64(users[pageSize-1].ID), 10)
        users = users[:pageSize] // 마지막 항목 제거
    } else if len(users) > 0 {
        // 마지막 항목의 ID를 다음 커서로 설정
        pagination.Cursor = strconv.FormatUint(uint64(users[len(users)-1].ID), 10)
    }
    
    return users, pagination, nil
}
```

## 4.8 요약

GORM을 사용한 일반적인 페이징 처리는 다음과 같은 단계로 이루어짐

1. 페이지네이션 정보를 담는 구조체 정의
2. OFFSET과 LIMIT을 사용한 기본 페이징 쿼리 구현
3. 필터링, 정렬 등 추가 조건을 포함한 페이징 처리
4. 조인이나 복잡한 쿼리에 페이징 적용
5. HTTP 핸들러에서 페이징 요청 처리 및 응답 구성
6. 대용량 데이터를 위한 커서 기반 페이징 고려

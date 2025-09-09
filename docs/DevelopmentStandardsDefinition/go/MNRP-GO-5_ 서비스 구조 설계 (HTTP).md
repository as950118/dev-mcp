# MNRP-GO-5: 서비스 구조 설계 (HTTP)

**페이지 ID**: 2107310204  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310204/MNRP-GO-5+HTTP  
**최종 수정**: 2025-08-13T10:24:49.705Z  
**작성자**: 최두영  
**경로**: MNRP-GO-5: 서비스 구조 설계 (HTTP)

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |

none

## 1. 목적

본 문서는 Go 기반 프로젝트의 아키텍처 설계를 명확히 정의하여 비즈니스 요구사항의 효과적인 구현과 높은 품질 유지, 장기적인 유지보수성 및 확장성 확보를 목적으로 합니다.
Gin 프레임워크를 이용한 MVC 패턴과 클린 아키텍처, DDD(Domain-Driven Design), TDD(Test-Driven Development) 방법론을 활용합니다.

---

## 2. 논리적/물리적 구조 설계

### 2.1 논리적 구조

2110201644474720164447020clean\_architecture1313https://okestro.atlassian.net/wikiclean\_architecture010811181

### 2.2 물리적 구조

```
internal/
└── domain/
├── scheduler/
│ ├── controller/
│ ├── vo/
│ ├── repo/
│ ├── service/
│ └── module.go
├── task/
│ ├── controller/
│ ├── vo/
│ ├── repo/
│ ├── service/
│ └── module.go
└── ...
```
---

## 3. 아키텍처 원칙

### 3.1 핵심 원칙

#### **3.1.1 클린 아키텍처 기반의 관심사 분리**

- **Interface Adapter Layer**
  Gin Router, Middleware, Exception 처리 등
- **Use Case Layer**
  서비스 로직, 비즈니스 규칙 관리
- **Infrastructure Layer**
  외부 시스템과 연동 (Kafka, AWS, vSphere 등)
- **Common Package Layer**
  공통 로직 및 유틸리티 (Gorm, Redis, Scheduler 등)

#### **3.1.2 DDD 기반 도메인 중심 설계**

- 명확한 Bounded Context 정의
- Aggregate Root 중심 설계
- Repository 패턴을 활용한 데이터 접근 추상화

#### **3.1.3 TDD 기반의 품질 보장**

- Unit Test → Integration Test → E2E Test 구조 유지
- 최소 테스트 커버리지 80% 목표
- CI/CD 통합을 통한 테스트 자동화 및 지속적 품질 관리

### 3.2. 설계 목표

- 높은 응집도와 낮은 결합도 유지
- 명확한 비즈니스 로직 표현
- 테스트 용이성과 유지보수성 확보
- 마이크로서비스 전환 및 확장 용이한 구조 설계

---

## 4. 아키텍처 계층 설계

### 4.1. Interface Adapter Layer

역할:

- HTTP 요청 처리 및 응답
- Request/Response DTO 정의 및 유효성 검증
- 미들웨어 기반 인증, 로깅, 예외 처리

예시 컴포넌트:

- Gin Router (router.go)

```go
func SetupRouter() *gin.Engine {
    r := gin.Default()
    r.Use(AuthMiddleware(), LoggerMiddleware())
    r.GET("/ping", PingHandler)
    return r
}
```

- Middleware (auth.go, logger.go)

```go
func AuthMiddleware() gin.HandlerFunc {
    return func(c *gin.Context) {
        token := c.GetHeader("Authorization")
        if token == "" {
            c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
            return
        }
        c.Next()
    }
}
```

- Exception Handler (error\_handler.go)

### 4.2. Use Case Layer

역할:

- 애플리케이션 비즈니스 로직 처리
- 도메인 모델과 비즈니스 규칙 관리
- 서비스 로직 조율 및 트랜잭션 관리

예시 컴포넌트:

- Service Interface (IService.go)

```go
type IService interface {
    GetUser(id string) (*User, error)
}
```

- Service Handler (HService.go)

```go
type hService struct {
    repo IRepository
}

func (h *hService) GetUser(id string) (*User, error) {
    return h.repo.FindByID(id)
}
```

- Domain Model (entity.go, vo.go)

```go
type User struct {
    ID   string
    Name string
}
```

- Repository Interface (IRepository.go)

### 4.3. Infrastructure Layer

역할:

- 외부 시스템과 연동 및 데이터 접근 구현

예시 컴포넌트:

- Kafka Producer/Consumer (kafka.go)

```go
func NewProducer(brokers []string) (*kafka.Writer, error) {
    return &kafka.Writer{
        Addr:     kafka.TCP(brokers...),
        Topic:    "event-log",
        Balancer: &kafka.LeastBytes{},
    }, nil
}
```

- AWS SDK 클라이언트 (aws.go)
- vSphere Govmomi 클라이언트 (vsphere.go)

```go
func NewGovmomiClient(ctx context.Context, url string) (*govmomi.Client, error) {
    u, _ := soap.ParseURL(url)
    return govmomi.NewClient(ctx, u, true)
}
```

- Vault 클라이언트 (vault.go)

### 4.4. Common Package Layer

역할:

- 범용적이고 재사용 가능한 공통 기능 제공

예시 컴포넌트:

- Gorm 기반 DB 연동 (gorm.go)

```go
func InitDB(dsn string) (*gorm.DB, error) {
    return gorm.Open(mysql.Open(dsn), &gorm.Config{})
}
```

- Redis 캐시 관리 (redis.go)
- Scheduler 및 WorkerPool (scheduler.go, workerpool.go)

```go
func StartWorkerPool(jobs chan Job, workers int) {
    for i := 0; i < workers; i++ {
        go func() {
            for job := range jobs {
                job.Execute()
            }
        }()
    }
}
```

---

## 5. DDD 도메인 구조화 설계

### 5.1. Bounded Context 설계 예시

- **CloudMetering Context:** 클라우드 자원 사용량 수집 및 분석
- **InfraMonitoring Context:** 인프라 메트릭 수집 및 모니터링
- **Auth Context:** 사용자 인증 및 권한 관리

### 5.2. Aggregate Root 설계 예시

- **VM Aggregate:** VM 메타데이터 및 자원 사용량 데이터 관리
- **Incident Aggregate:** 장애 및 알림 관리 도메인

### 5.3. Domain Model 설계 예시

- Entity: VM, Incident
- Value Object: VMInfo, IncidentInfo

## 6. TDD 기반 테스트 설계

### 6.1. 테스트 피라미드

```
      /\
     /  \       Integration Tests (30%)
    /____\      
   /      \     Unit Tests (70%)
  /________\
```

- **Unit Tests (70%)**

  - 도메인 모델 및 비즈니스 로직 테스트
  - 서비스 로직 개별 메서드 단위 테스트
  - Mock(gomock)을 이용한 외부 의존성 격리 테스트

- **Integration Tests (30%)**

  - 컨트롤러와 서비스의 통합 로직 테스트
  - Repository와 데이터베이스 또는 외부 시스템의 연동 테스트
  - 외부 클라이언트(Kafka, AWS 등) 실제 연동 테스트

### 6.2. 테스트 구조 설계 (gomock 중심)

```
jobs/agent/projects/job-producer/
├── internal/
│   ├── interface/
│   │   └── controller/
│   │       └── controller_test.go        # 컨트롤러 레이어 통합 테스트
│   ├── usecase/
│   │   ├── service/
│   │   │   ├── mocks/
│   │   │   │   └── mock_repository.go    # gomock 생성 파일
│   │   │   └── service_test.go           # 서비스 유닛 테스트 (Mock 기반)
│   │   └── repository/
│   │       └── repository_test.go        # Repository 테스트
│   └── infrastructure/
│       └── kafka/
│           └── kafka_test.go             # Kafka 클라이언트 테스트
├── testdata/                             # 테스트용 더미 데이터
└── mocks/                                # 전역 Mock 인터페이스 정의 (gomock, testify 등)
```

### 6.3. 목(Mock) 테스트 방식 설명

- **gomock**을 이용하여 인터페이스 기반 Mock 생성 및 활용
- 모든 외부 의존성(Repository, Kafka, AWS 등)은 인터페이스로 추상화하여 테스트
- 서비스 로직 테스트 시 Mock 객체를 통해 독립적이고 빠른 유닛 테스트 구현

**예시 테스트 코드 구조** (gomock 활용 예시):

```go
func TestVMService_CreateVM(t *testing.T) {
	ctrl := gomock.NewController(t)
	defer ctrl.Finish()

	// Mock Repository 설정
	mockRepo := mocks.NewMockIVMRepository(ctrl)

	// 기대값 설정
	mockRepo.EXPECT().
		Create(gomock.Any()).
		Return(nil).Times(1)

	// 서비스 생성 및 Mock 주입
	vmService := service.NewVMService(mockRepo)

	// 테스트 대상 메서드 호출
	err := vmService.CreateVM(vo.VMRequest{Name: "test-vm"})
	assert.NoError(t, err)
}
```
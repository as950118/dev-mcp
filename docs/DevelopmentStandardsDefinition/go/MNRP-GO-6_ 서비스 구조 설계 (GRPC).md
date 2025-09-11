# MNRP-GO-6: 서비스 구조 설계 (GRPC)

**페이지 ID**: 2107310236  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310236/MNRP-GO-6+GRPC  
**최종 수정**: 2025-08-13T10:24:55.606Z  
**작성자**: 최두영  
**경로**: MNRP-GO-6: 서비스 구조 설계 (GRPC)

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |

none

## 1. 목적

본 문서는 Go 언어 기반의 gRPC 서버 아키텍처를 정의함으로써, 다음과 같은 목적을 달성하고자 합니다.

- 비즈니스 요구사항의 안정적이고 유연한 구현
- 유지보수성과 테스트 용이성이 높은 구조 확보
- gRPC 기반의 효율적인 서비스 통신 및 확장성 확보
- HTTP 클라이언트를 위한 `grpc-gateway` 연동 지원

프로젝트는 클린 아키텍처(Clean Architecture), DDD(Domain-Driven Design), TDD(Test-Driven Development)를 바탕으로 구성되며, gRPC와 grpc-gateway를 핵심 통신 수단으로 사용합니다.

---

## 2. 논리적/물리적 구조 설계

### 2.1 논리적 구조

2100201795201620182140871gRPC\_Clean11https://okestro.atlassian.net/wikigRPC\_Clean015841572

### 2.2 물리적 구조


```
go.work                                    # 멀티 모듈 workspace 정의
│
├── pkg/                                 # 공통 proto 및 유틸 패키지 (go.work 포함)
│   ├── go.mod
│   ├── proto/                          # 공통 proto 정의
│   │   ├── user.proto
│   │   ├── common.proto
│   │   └── validate.proto             # protoc-gen-validate 용
│   ├── gen/                            # protoc 컴파일 결과
│   │   └── go/
│   │       ├── user.pb.go
│   │       ├── user_grpc.pb.go
│   │       ├── user.pb.validate.go
│   │       └── user_http.pb.gw.go
│   ├── validator/                      # Validate() 유틸
│   │   └── validator.go
│   ├── log/                            # 공통 로깅 유틸
│   │   └── log.go
│   ├── config/                         # 설정 로딩 (env, yaml 등)
│   │   └── config.go
│   └── scheduler/                      # 비동기 작업 처리
│       └── scheduler.go
│
├── mnrp-go-project/                     # 실제 gRPC 서비스 구현 모듈
     ├── go.mod
     ├── cmd/
     │   └── main.go                     # gRPC 서버 + gateway 실행 진입점
     │
     ├── internal/
     │   ├── interface/                   # Interface Adapter Layer
     │   │   ├── grpc/                   # gRPC Handler (proto Service 구현)
     │   │   │   └── user_handler.go
     │   │   ├── gateway/                # grpc-gateway 초기화
     │   │   │   └── gateway.go
     │   │   └── interceptor/            # 인증, 로깅, 예외 처리 등
     │   │       └── logging.go
     │   │       └── auth.go
     │   │       └── recovery.go
     │   │
     │   ├── usecase/                    # Use Case Layer
     │   │   ├── service/                # 비즈니스 로직
     │   │   │   └── user_service.go
     │   │   ├── domain/                 # Domain Entity/VO
     │   │   │   └── user.go
     │   │   └── repository/             # Repository Interface
     │   │       └── user_repository.go
     │   │ 
     │   ├── infrastructure/             # Infrastructure Layer
     │   │   ├── persistence/            # Gorm 등 DB 구현체
     │   │   │   └── user_repository_impl.go
     │   │   ├── kafka/                  # Kafka producer/consumer
     │   │   ├── aws/                    # AWS SDK 연동
     │   │   └── vault/                  # Vault 연동
     │   │
     │   └── common/                     # 서비스 내 공통 유틸
     │       └── error.go
     │
     ├── test/
     │   ├── unit/                       # 유닛 테스트
     │   └── integration/                # 통합 테스트 (grpcmock 등)
     └── Makefile                         # proto 빌드, 테스트 자동화 등
```


---

## 3. 아키텍처 원칙

### 3.1 핵심 원칙

#### 3.1.1 클린 아키텍처 기반의 관심사 분리

- **Interface Adapter Layer**
  gRPC 서버, grpc-gateway, Interceptor, Validation, Exception 처리 등 클라이언트 요청을 수신하고 응답을 반환하는 계층
- **Use Case Layer**
  도메인 기반의 애플리케이션 로직을 처리하며, 비즈니스 규칙과 흐름을 정의
- **Domain Layer**
  Entity, Value Object, Domain Service 등 핵심 비즈니스 규칙을 표현하는 순수 도메인 계층
- **Infrastructure Layer**
  외부 시스템과의 연동(Kafka, AWS, vSphere, Vault 등) 및 데이터 접근(Gorm, Redis 등) 구현
- **Common Package Layer**
  공통 로직, 유틸리티, 설정 정보, 로깅, 에러 핸들링, Scheduler 등 범용 모듈 제공

---

#### 3.1.2 DDD 기반 도메인 중심 설계

- 명확한 **Bounded Context** 정의를 통해 도메인 경계 명확화
- **Aggregate Root** 중심의 도메인 모델 구성으로 일관성 있는 상태 관리
- Repository 패턴을 활용한 **도메인 객체 중심의 데이터 접근 추상화**
- 도메인 로직은 외부 의존성 없이 순수하게 유지

---

#### 3.1.3 TDD 기반의 품질 보장

- **Unit Test → Integration Test → E2E Test** 순으로 계층별 테스트 구조 유지
- grpc-gateway를 포함한 end-to-end 테스트 구성
- **최소 테스트 커버리지 80% 이상**을 목표로 설정
- CI/CD 파이프라인에 테스트 통합 및 자동화하여 지속적 품질 관리 수행

---

### 3.2 설계 목표

- 높은 **응집도(cohesion)**, 낮은 **결합도(coupling)** 유지
- 도메인 언어를 반영한 **명확한 비즈니스 로직 표현**
- 유즈케이스 단위의 **테스트 용이성** 확보 및 유지보수 편의성 강화
- 모듈 단위 확장에 유리한 구조로 구성하여 **마이크로서비스 전환 및 확장성** 확보

---

## 4. 아키텍처 계층 설계

### 4.1. Interface Adapter Layer

**역할**

- gRPC 요청 처리 및 응답 반환
- grpc-gateway를 통한 HTTP 요청 변환 처리
- Request/Response DTO 정의 및 유효성 검증
- 인증, 로깅, 에러 복구 등의 gRPC Interceptor 적용

**예시 컴포넌트**

- gRPC 서버 초기화 (grpc\_server.go)

```go
func RunGRPCServer(listener net.Listener, service pb.MyServiceServer) error {
	s := grpc.NewServer(grpc.UnaryInterceptor(AuthInterceptor()))
	pb.RegisterMyServiceServer(s, service)
	return s.Serve(listener)
}
```

- grpc-gateway 초기화 (grpc\_gateway.go)

```go
func RunHTTPGateway(ctx context.Context, grpcAddr string) error {
	mux := runtime.NewServeMux()
	opts := []grpc.DialOption{grpc.WithInsecure()}
	if err := pb.RegisterMyServiceHandlerFromEndpoint(ctx, mux, grpcAddr, opts); err != nil {
		return err
	}
	return http.ListenAndServe(":8080", mux)
}
```

- Interceptor 예시 (auth\_interceptor.go)

```go
func AuthInterceptor() grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req interface{},
		info *grpc.UnaryServerInfo, handler grpc.UnaryHandler) (interface{}, error) {

		// 토큰 검증 로직 예시
		if md, ok := metadata.FromIncomingContext(ctx); ok {
			token := md["authorization"]
			if len(token) == 0 || token[0] != "valid-token" {
				return nil, status.Error(codes.Unauthenticated, "unauthorized")
			}
		}
		return handler(ctx, req)
	}
}
```

---

### 4.2. Use Case Layer

**역할**

- 도메인 규칙 기반의 비즈니스 로직 실행
- 트랜잭션 단위 서비스 처리
- 도메인 모델 조작 및 외부 리포지토리 호출 조율

**예시 컴포넌트**

- Service Interface (IUserService.go)

```go
type IUserService interface {
	GetUser(ctx context.Context, id string) (*entity.User, error)
}
```

- Service Handler 구현체 (user\_service.go)

```go
type userService struct {
	repo repository.IUserRepository
}

func (s *userService) GetUser(ctx context.Context, id string) (*entity.User, error) {
	return s.repo.FindByID(ctx, id)
}
```

- gRPC Handler (grpc\_handler.go)

```go
func (h *grpcHandler) GetUser(ctx context.Context, req *pb.GetUserRequest) (*pb.UserResponse, error) {
	user, err := h.usecase.GetUser(ctx, req.Id)
	if err != nil {
		return nil, status.Errorf(codes.NotFound, "user not found: %v", err)
	}
	return &pb.UserResponse{Id: user.ID, Name: user.Name}, nil
}
```

---

### 4.3. Infrastructure Layer

역할:

- 외부 시스템과 연동 및 데이터 접근 구현

예시 컴포넌트:

- Kafka Producer/Consumer (kafka.go)

``` go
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

## 5. HTTP와 gRPC 구조의 차이점 및 grpc-gateway 역할

### 5.1 HTTP (REST) vs gRPC 아키텍처 비교

| 항목 | REST 기반 HTTP 서버 | gRPC 기반 서버 |
| --- | --- | --- |
| 통신 프로토콜 | HTTP/1.1 + JSON | HTTP/2 + Protobuf |
| 메시지 포맷 | JSON (텍스트 기반) | Protobuf (바이너리, 고속 직렬화) |
| 성능 | 상대적으로 느림 (파싱 비용 높음) | 빠름 (낮은 대역폭, 빠른 처리) |
| 인터페이스 정의 | Swagger / OpenAPI | `.proto` 파일 기반 IDL |
| 언어 간 호환성 | JSON 기반으로 범용 호환 | Protobuf 지원 언어만 가능 |
| 브라우저 호출 | 가능 (직접 HTTP 요청) | 불가능 (직접 호출 불가) |
| 테스트 용이성 | cURL, Postman 등 사용 쉬움 | grpcurl, grpcui 등 별도 도구 필요 |
| 스트리밍 지원 | X (polling 필요) | ✅ (server/client/bidi streaming) |

> **정리**: gRPC는 고성능, 양방향 스트리밍, 인터페이스 자동 생성 등의 장점을 지닌 반면, 브라우저 환경에서는 직접 사용이 불가능하다는 단점이 존재합니다.

---

### 5.2 grpc-gateway란?

`grpc-gateway`는 **RESTful HTTP 요청을 gRPC 서버로 전달하는 브릿지 역할을 하는 컴포넌트**입니다.
클라이언트는 일반적인 HTTP 요청을 보내고, 서버에서는 gRPC 내부 로직을 그대로 사용하며 응답합니다.

**주요 역할**

- HTTP → Protobuf 변환
- REST URL ↔ gRPC 메서드 매핑
- JSON ↔ Protobuf 메시지 자동 변환
- Swagger 문서 자동 생성 (옵션)

**예상 흐름**

```
[ HTTP Client ]
↓
[ grpc-gateway (mux) ]
↓
[ gRPC Server ]
↓
[ UseCase → Repo ]
```

**장점**

- **gRPC만 구현해도 REST API 자동 노출**
- 클라이언트는 별도 gRPC 클라이언트를 사용하지 않아도 됨
- gRPC 테스트 인프라 + HTTP API를 모두 제공 가능

**주의사항**

- **요청/응답 포맷**은 proto 기반 message에 따라 자동 변환되므로, 명확한 proto 설계가 중요합니다.
- 커스텀 에러 포맷 등은 별도 `error handler` 또는 `interceptor`로 처리 필요

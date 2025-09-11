# MNRP-GO-14: LifeCycle 설계

**페이지 ID**: 2107310532  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310532/MNRP-GO-14+LifeCycle  
**최종 수정**: 2025-08-13T10:26:39.426Z  
**작성자**: 최두영  
**경로**: MNRP-GO-14: LifeCycle 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.24 | 초안 작성 |

none

## 1. 개요

### 1.1 Go 백엔드에서의 DI(Dependency Injection) 문제

Go 언어는 의존성 주입(Dependency Injection) 프레임워크가 부족한 편입니다.
전통적으로는 직접 객체를 생성하거나, 단순한 팩토리 패턴을 이용해 의존성을 주입하는 방식이 많았습니다.

- **문제점:**

  - 의존성 그래프가 복잡해질수록 main 함수가 거대해지고, 테스트가 어려워짐
  - 모듈 간 결합도가 높아지고, 유지보수가 힘들어짐
  - 서비스/리소스의 라이프사이클 관리가 분산됨

### 1.2 기존 DI 패턴의 한계와 uber/fx의 도입 배경

- **전통적 패턴 한계:**

  - 수동 DI: main에서 모든 객체 생성 → 규모가 커질수록 한계
  - 글로벌 변수 남용 → 테스트 불가, 코드 품질 저하
  - 객체 생성 순서/라이프사이클 관리가 어려움
- **uber/fx 도입 이유:**

  - 의존성 그래프 자동 생성 및 검증
  - 객체 생성/해제(라이프사이클) 자동 관리
  - 모듈화 및 테스트 용이성 확보
  - Clean Architecture와의 높은 궁합

### 1.3 프로젝트 표준화 관점에서의 필요성

- 여러 프로젝트(jobs/agent/projects 하위 모듈)에서 일관된 구조와 DI 패턴 필요
- 신규 인원 온보딩, 코드 리뷰, 유지보수 효율화
- 서비스/리소스의 안전한 라이프사이클 관리(예: DB, Kafka, 외부 API 등)

---

## 2. FX 라이프사이클 구성도

### 2.1 FX 라이프사이클 흐름도

### 2.2 FX 라이프사이클 시퀀스 다이어그램

---

## 3. uber/fx 개념 및 핵심 구조

### 3.1 fx.App, Module, Lifecycle의 역할

- **fx.App:**

  - 애플리케이션의 진입점. 모든 의존성 주입/라이프사이클 관리의 중심
- **fx.Module:**

  - 기능 단위로 의존성 집합을 모듈화(코드 재사용성, 테스트 용이)
- **fx.Lifecycle:**

  - 서비스 시작/종료 시점에 필요한 작업을 Hook으로 등록

### 3.2 주요 컴포넌트

- **Provide:**

  - 의존성 객체(Provider)를 등록
- **Invoke:**

  - 의존성 그래프가 완성된 후 실행할 함수 등록(주로 서버 시작 등)
- **Lifecycle Hook:**

  - OnStart, OnStop 등 서비스/리소스의 시작/종료 처리

### 3.3 Clean Architecture와의 궁합

- 의존성 역전 원칙(DIP) 구현에 최적화
- controller/service/repo 계층별 DI 적용이 자연스러움
- 테스트, 모킹, 계층 분리 용이

---

## 4. 프로젝트 표준 구조와 fx의 통합

### 4.1 Clean Architecture 기반 표준 구조

```
jobs/agent/projects/<module>/
├── client/         # 외부 서비스, DB, Kafka 등 클라이언트
├── cmd/
│   └── main.go     # 진입점, fx.App 초기화
├── config/         # 환경설정
├── server/
│   ├── controller/ # HTTP 요청 처리
│   ├── service/    # 비즈니스 로직
│   ├── repo/       # DB 접근
│   ├── handler/    # RPC/HTTP 핸들러
│   └── db/
│       └── mysql/  # DB 모델
│   └── server.go   # 미들웨어, 라우팅
```

### 4.2 cmd/main.go에서의 fx 초기화 패턴

```go
package main

import (
    "go.uber.org/fx"
    "jobs/agent/projects/job-producer/server/controller"
    "jobs/agent/projects/job-producer/server/service"
    "jobs/agent/projects/job-producer/server/repo"
    // 생략
)

// 한글 주석: fx.New로 앱 전체 의존성 그래프를 구성
func main() {
    app := fx.New(
        fx.Provide(
            repo.NewJobRepository,
            service.NewJobService,
            controller.NewJobController,
            // 기타 의존성
        ),
        fx.Invoke(
            controller.RegisterRoutes, // 서버 실행
        ),
    )
    app.Run()
}
```

- cmd/main.go에서 fx.App을 통해 모든 의존성 주입 및 라이프사이클 관리 시작

### 4.3 config, client, server 계층별 DI 적용 방식

- config: 환경변수, 설정 파일 → fx.Provide로 주입
- client: 외부 서비스 클라이언트 생성 → fx.Lifecycle로 연결/해제 관리
- server: controller/service/repo 계층별로 fx.Module로 분리, 의존성 명확화

---

## 5. fx.Lifecycle: 서비스 생명주기 관리의 실전

### 5.1 OnStart, OnStop의 동작 원리

- OnStart: 서비스 시작 시 실행(비동기 지원)
- OnStop: 서비스 종료 시 실행(리소스 정리, 안전한 종료)

```go
type MyClient struct {
    // ...
}

func NewMyClient(lc fx.Lifecycle) *MyClient {
    client := &MyClient{}
    lc.Append(fx.Hook{
        OnStart: func(ctx context.Context) error {
            // 한글 주석: 서비스 시작 시 연결
            log.Info("MyClient 연결 시작")
            return client.Connect()
        },
        OnStop: func(ctx context.Context) error {
            // 한글 주석: 서비스 종료 시 연결 해제
            log.Info("MyClient 연결 해제")
            return client.Close()
        },
    })
    return client
}
```

### 5.2 실무에서의 Hook 활용 예시

- DB 연결/해제, Kafka Consumer 시작/종료, 외부 API 세션 관리 등
- Shutdown 시그널(SIGTERM 등) 처리도 자동화

---

## 6. Controller/Service/Repo 계층별 DI 설계

### 6.1 계층별 의존성 선언 및 주입

```go
// repo/job_repository.go
type JobRepository struct {
    // ...
}
func NewJobRepository(/* ... */) *JobRepository { /* ... */ }

// service/job_service.go
type JobService struct {
    repo *JobRepository
}
func NewJobService(repo *JobRepository) *JobService {
    return &JobService{repo: repo}
}

// controller/job_controller.go
type JobController struct {
    service *JobService
}
func NewJobController(service *JobService) *JobController {
    return &JobController{service: service}
}
```

- 한글 주석: 각 계층 생성자에서 의존성 명확히 선언, fx.Provide로 자동 주입

### 6.2 fx.Module로 계층 분리 및 재사용성 확보

```go
var Module = fx.Options(
    fx.Provide(NewJobRepository),
    fx.Provide(NewJobService),
    fx.Provide(NewJobController),
)
```

- 한글 주석: 모듈 단위로 DI 구성, 테스트/확장성에 유리

---

## 7. 외부 리소스와 라이프사이클

### 7.1 외부 의존성 연결/해제 관리

- DB, Kafka, OpenSearch 등 외부 리소스는 반드시 fx.Lifecycle로 연결/해제 관리
- 장애 발생 시 안전하게 리소스 해제

### 7.2 실전 코드 및 장애 대응 팁

```go
func NewDB(lc fx.Lifecycle, cfg *Config) (*sql.DB, error) {
    db, err := sql.Open("mysql", cfg.DSN)
    if err != nil {
        return nil, err
    }
    lc.Append(fx.Hook{
        OnStop: func(ctx context.Context) error {
            log.Info("DB 연결 해제")
            return db.Close()
        },
    })
    return db, nil
}
```
- 한글 주석: DB 연결은 OnStop에서 반드시 Close 처리

---

## 8. 테스트와 uber/fx: 모킹/테스트 전략

### 8.1 fx 기반 테스트 전략

- fx.Populate로 실제 객체 대신 Mock 객체 주입 가능
- 통합 테스트 시 fx.TestApp 활용

```go
func TestJobService(t *testing.T) {
    var svc *JobService
    app := fx.New(
        fx.Provide(
            NewMockJobRepository,
            NewJobService,
        ),
        fx.Populate(&svc),
    )
    require.NoError(t, app.Start(context.Background()))
    // 테스트 코드
}
```

- 한글 주석: fx.Populate로 DI 기반 테스트 구현

---

## 9. 실무에서 마주치는 문제와 해결법

### 9.1 주요 이슈 및 해결법

- DI 순환 참조: 의존성 구조 단순화, 계층 분리로 해결
- 의존성 누락: fx.App 실행 시점에 에러 발생 → 로그로 빠르게 확인
- Lifecycle Hook 내 에러: 로그 기록, 장애 전파 방식 명확히

---

## 10. 확장성과 유지보수: 모듈화와 코드 조직화

### 10.1 fx.Module을 통한 확장성 확보

- 신규 기능 추가 시 모듈 단위로 DI 구조 확장
- 기존 코드와의 결합 최소화

### 10.2 코드 리팩터링 전략

- 계층별 interface/구현 분리
- fx.Module 단위로 테스트/배포 자동화

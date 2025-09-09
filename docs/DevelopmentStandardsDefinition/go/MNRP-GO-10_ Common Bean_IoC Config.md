# MNRP-GO-10: Common Bean/IoC Config

**페이지 ID**: 2107310416  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310416/MNRP-GO-10+Common+Bean+IoC+Config  
**최종 수정**: 2025-08-13T10:25:34.475Z  
**작성자**: 최두영  
**경로**: MNRP-GO-10: Common Bean/IoC Config

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.24 | 초안 작성 |

none

## 1. 개요

Go는 Java/Spring처럼 Bean, IoC Container라는 용어를 공식적으로 사용하지 않지만, 대규모 서비스에서는 "공통 객체 관리"와 "의존성 주입"이 필수입니다.
특히 여러 프로젝트에서 공통적으로 사용하는 DB, Kafka, Config, Logger 등은 일관된 방식으로 생성, 주입, 라이프사이클 관리가 되어야 유지보수와 확장성이 확보됩니다.

- **문제점:**

  - 각 프로젝트마다 객체 생성 코드가 중복됨
  - 리소스(커넥션 등) 관리가 분산되어 장애 발생 시 추적이 어려움
  - 테스트/모킹이 불편함

---

## 2. uber/fx로 구현하는 Common Bean/IoC Config

### 2.1 uber/fx의 IoC Container 역할

- **fx.App**: 전체 애플리케이션의 DI 컨테이너(Bean Factory)
- **fx.Provide**: Bean 등록(Provider 함수)
- **fx.Module**: Bean 집합(공통 Config 패키지화)
- **fx.Lifecycle**: Bean의 생성/해제(라이프사이클) 관리

### 2.2 공통 Bean(Provider) 패턴 설계

#### (1) 공통 Provider 패키지 구조 예시

```
internal/ioc/
  ├── common.go      # 공통 Bean 등록
  ├── db.go          # DB Bean
  ├── kafka.go       # Kafka Bean
  ├── config.go      # 설정 Bean
  └── logger.go      # 로거 Bean
```

#### (2) 공통 Bean 등록 코드

```go
// internal/ioc/common.go
package ioc

import (
    "go.uber.org/fx"
)

var Module = fx.Options(
    fx.Provide(
        NewConfig,      // 환경설정 Bean
        NewLogger,      // 로거 Bean
        NewDB,          // DB Bean
        NewKafkaClient, // Kafka Bean
    ),
)
```

- 한글 주석: 여러 프로젝트에서 재사용 가능한 Bean을 한 곳에 모아 관리

---

## 3. 실제 Bean(Provider) 구현과 라이프사이클 관리

### 3.1 Config, Logger, DB, Kafka Bean 예시

```go
// internal/ioc/config.go
func NewConfig() (*Config, error) {
    // 환경 변수, 파일 등에서 읽어와 Config 객체 생성
    return &Config{/* ... */}, nil
}

// internal/ioc/logger.go
func NewLogger(cfg *Config) (*zap.Logger, error) {
    // 로그 레벨/포맷/로테이션 등 설정
    logger, err := zap.NewProduction()
    if err != nil {
        return nil, err
    }
    return logger, nil
}

// internal/ioc/db.go
func NewDB(lc fx.Lifecycle, cfg *Config, logger *zap.Logger) (*sql.DB, error) {
    db, err := sql.Open("mysql", cfg.DB.DSN)
    if err != nil {
        return nil, err
    }
    lc.Append(fx.Hook{
        OnStart: func(ctx context.Context) error {
            logger.Info("DB 연결 시작")
            return db.PingContext(ctx)
        },
        OnStop: func(ctx context.Context) error {
            logger.Info("DB 연결 해제")
            return db.Close()
        },
    })
    return db, nil
}
```

- 한글 주석: Bean 생성과 동시에 fx.Lifecycle로 리소스 관리

---

## 4. 각 프로젝트에서의 공통 Bean/IoC Config 활용

### 4.1 main.go에서의 사용 예시

```go
package main

import (
    "go.uber.org/fx"
    "jobs/agent/projects/internal/ioc"
    "jobs/agent/projects/server"
)

func main() {
    app := fx.New(
        ioc.Module,        // 공통 Bean 등록
        server.Module,     // 비즈니스 로직 Bean 등록
        fx.Invoke(server.Run), // 서버 엔트리포인트
    )
    app.Run()
}
```

- 한글 주석: 공통 Bean과 비즈니스 Bean을 조합해 DI 그래프 완성

### 4.2 테스트/Mocking에도 활용

- fx.Populate, fx.Replace 등으로 테스트 시 Mock 객체 주입 가능
- 공통 Bean interface화 → 테스트 유연성 확보

---

## 5. 실무 적용 팁 및 베스트 프랙티스

### 5.1 설계/운영 팁

- **interface 기반 설계:**
  공통 Bean은 interface로 선언, 실제 구현체는 fx.Provide로 주입
  → 테스트, Mock, 교체가 쉬워짐
- **Bean 간 의존성 명확화:**
  fx.Provide 시 구체 타입 대신 interface 사용
  → 결합도↓, 유연성↑
- **라이프사이클 관리:**
  DB, Kafka 등 외부 리소스는 반드시 fx.Lifecycle로 연결/해제
  → 장애 시 리소스 누수 방지
- **모듈화:**
  Bean 집합은 fx.Module로 묶어 관리
  → 신규 프로젝트/기능 추가 시 재사용성 극대화

### 5.2 주의사항

- **순환 참조 주의:**
  Bean 간 의존성이 꼬이면 fx.App 실행 시점에 에러 발생
  → 계층 분리, 의존성 단순화 필요
- **Bean 등록 누락:**
  fx.Provide에 Bean을 빼먹으면 런타임에 바로 에러 발생
  → CI에서 fx.Validate 활용 추천

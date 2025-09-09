# MNRP-GO-13: Transaction 정책

**페이지 ID**: 2107310505  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310505/MNRP-GO-13+Transaction  
**최종 수정**: 2025-08-13T10:26:35.364Z  
**작성자**: 최두영  
**경로**: MNRP-GO-13: Transaction 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.22 | 초안 작성 |

## 목차

---

none

---

## 0. 트랜젝션 처리 순서도

GORM을 활용한 트랜잭션 처리의 전체 흐름

2100202814285320132006311Untitled Diagram-1753422766549.drawio11https://okestro.atlassian.net/wikiUntitled Diagram-1753422766549.drawio0681675

## 1. GORM 연결 관리 아키텍처

### 1.1 ORM 선택과 기술적 배경

GORM(Go Object Relational Mapping) 라이브러리를 데이터베이스 추상화 계층으로 채택

- **Type Safety 보장**: Go의 강타입 시스템과 결합하여 컴파일 타임에 SQL 오류를 방지
- **개발 생산성**: Raw SQL 대비 개발 속도 향상과 유지보수성 개선
- **Connection Pool 관리**: database/sql 패키지의 성숙한 Connection Pool 기능 활용
- **트랜잭션 추상화**: 복잡한 트랜잭션 로직의 단순화

## 1. GORM 연결 관리 구현

### 1.2 Singleton Pattern 기반 연결 관리

각 데이터베이스 prefix별로 단일 GORM 인스턴스를 보장하는 Singleton Pattern 구현

- **리소스 효율성**: 중복 Connection Pool 생성 방지로 메모리 사용량 최적화
- **Connection 재사용**: 동일한 데이터베이스에 대한 연결 공유로 성능 향상
- **설정 일관성**: 단일 지점에서 관리되는 데이터베이스 설정으로 일관성 보장

### 1.3 lib/pkg/gorm/gorm.go 구현

```go
var (
	dbMap = make(map[string]*gorm.DB)
	mu    sync.Mutex
)

// ✅ prefix 기준 단일 DB 가져오기
func NewGorm() *gorm.DB {
	mu.Lock()
	defer mu.Unlock()
	prefix := "rdb"
	if db, ok := dbMap[prefix]; ok {
		return db
	}

	newDB := connect(prefix)
	dbMap[prefix] = newDB
	log.Infof("✅ GORM DB connected with prefix [%s]", prefix)
	return newDB
}

// ✅ 다중 prefix 연결 초기화 (map 리턴)
func NewGormMap(prefixes ...string) map[string]*gorm.DB {
	mu.Lock()
	defer mu.Unlock()

	for _, prefix := range prefixes {
		if _, ok := dbMap[prefix]; !ok {
			dbMap[prefix] = connect(prefix)
			log.Infof("✅ GORM DB connected with prefix [%s]", prefix)
		}
	}

	// copy 리턴 (원본 보호용 선택 가능)
	result := make(map[string]*gorm.DB)
	for k, v := range dbMap {
		result[k] = v
	}
	return result
}
```

### 1.4 멀티 데이터베이스 Connection Pool 전략

NewGormMap 함수는 멀티 데이터베이스 환경에서의 연결 관리를 위한 패턴으로 구현

- **Database Segregation**: 각 데이터베이스별 독립적인 Connection Pool 운영으로 격리성 보장
- **Concurrent Access**: 복수의 고루틴이 동시에 다른 데이터베이스에 접근 가능
- **Resource Isolation**: 한 데이터베이스의 부하가 다른 데이터베이스에 영향을 미치지 않음

### 1.5 데이터베이스 연결 함수

```go
// 실제 연결 처리
func connect(prefix string) *gorm.DB {
	user := config.Get(fmt.Sprintf("%s.%s", prefix, User))
	password := config.Get(fmt.Sprintf("%s.%s", prefix, Password))
	addr := config.Get(fmt.Sprintf("%s.%s", prefix, Addr))
	port := config.GetInt(fmt.Sprintf("%s.%s", prefix, Port))
	name := config.Get(fmt.Sprintf("%s.%s", prefix, Name))
	maxIdleConns := config.GetIntOrDefault(fmt.Sprintf("%s.%s", prefix, MaxIdleConns), 5)
	maxOpenConns := config.GetIntOrDefault(fmt.Sprintf("%s.%s", prefix, MaxOpenConns), 10)
	maxConnLifeTime := time.Duration(config.GetIntOrDefault(fmt.Sprintf("%s.%s", prefix, MaxConnLifeTime), 5)) * time.Minute

	dsn := fmt.Sprintf("%s:%s@tcp(%s:%d)/%s?charset=utf8mb4&parseTime=True&loc=Local",
		user, password, addr, port, name)

	gormLogger := log.NewGormLogrusLogger(logger.Info) // 필요한 로그레벨 선택
	db, err := gorm.Open(mysql.Open(dsn), &gorm.Config{
		Logger: gormLogger,
	})
	if err != nil {
		log.Error(err)
		panic(fmt.Sprintf("gorm DB connection failed [%s]: %v", prefix, err))
	}

	sqlDB, err := db.DB()
	if err != nil {
		log.Error(err)
		panic(fmt.Sprintf("sql.DB() init error [%s]: %v", prefix, err))
	}
	sqlDB.SetMaxIdleConns(maxIdleConns)
	sqlDB.SetMaxOpenConns(maxOpenConns)
	sqlDB.SetConnMaxLifetime(maxConnLifeTime)

	return db
}
```

### 1.6 Configuration-Driven 연결 관리

connect() 함수는 환경변수 기반의 동적 설정을 통해 운영 환경별 유연성 제공

```go
user := config.Get(fmt.Sprintf("%s.%s", prefix, User))
password := config.Get(fmt.Sprintf("%s.%s", prefix, Password))
// ... 기타 설정
```

### 1.7 설정 상수

```go
const (
	User            = "user"
	Password        = "password"
	Addr            = "addr"
	Port            = "port"
	Name            = "name"
	MaxIdleConns    = "maxIdleConns"
	MaxOpenConns    = "maxOpenConns"
	MaxConnLifeTime = "maxConnLifeTime"
)
```

---

## 2. Connection Pool 최적화

### 2.1 TCP Connection 재사용의 필요성

TCP 연결의 생성/해제 비용을 최소화하기 위해 데이터베이스 Connection Pool 구성

- **TCP Handshake 오버헤드**: 3-way handshake 과정에서 발생하는 네트워크 지연 제거
- **Memory Allocation**: 연결 객체 재사용을 통한 가비지 컬렉션 부하 감소
- **Database Server Load**: 동시 연결 수 제한을 통한 데이터베이스 서버 보호

### 2.2 기본값 설정 분석

connect() 함수에서 사용하는 기본값

- **maxIdleConns**: 5 (유휴 연결 최대 수)
- **maxOpenConns**: 10 (열린 연결 최대 수)
- **maxConnLifeTime**: 5분 (연결 최대 생명시간)

connect() 함수에서 설정하는 기본값들은 일반적인 웹 애플리케이션 워크로드를 고려한 보수적 접근

- **maxIdleConns: 5**: 유휴 연결을 적정 수준으로 유지하여 메모리 사용량과 응답 속도의 균형 확보
- **maxOpenConns: 10**: 동시 연결 수 제한을 통해 데이터베이스 서버의 안정성 보장
- **maxConnLifeTime: 5분**: 장기간 연결 유지 시 발생할 수 있는 네트워크 타임아웃 문제 방지

**Connection Lifecycle Management**:

- Idle Connection은 즉시 재사용 가능한 상태로 Pool에 보관
- Active Connection이 maxOpenConns에 도달하면 새로운 요청은 대기 상태로 전환
- Lifetime 만료 시 연결을 정리하여 Stale Connection 문제 방지

### 2.3 DSN(Data Source Name) 구성

```go
dsn := fmt.Sprintf("%s:%s@tcp(%s:%d)/%s?charset=utf8mb4&parseTime=True&loc=Local",
	user, password, addr, port, name)
```

DSN 파라미터 선택은 국제화와 데이터 정합성을 고려한 기술적 결정을 반영

```go
dsn := fmt.Sprintf("%s:%s@tcp(%s:%d)/%s?charset=utf8mb4&parseTime=True&loc=Local",
	user, password, addr, port, name)
```

**charset=utf8mb4**:

- MySQL의 utf8 (3바이트)을 넘어서는 완전한 UTF-8 지원
- 이모지 및 다국어 문자 저장을 위한 4바이트 UTF-8 인코딩 활용
- 국제화 요구사항에 대비한 전방위적 문자셋 지원

**parseTime=True**:

- MySQL의 DATETIME/TIMESTAMP를 Go time.Time으로 자동 변환
- 타임존 인식 및 시간 연산의 타입 안전성 보장
- ORM 레벨에서의 시간 데이터 처리 일관성 확보

**loc=Local**:

- 서버의 로컬 타임존을 기준으로 시간 데이터 해석
- 분산 환경에서의 시간 동기화 이슈 최소화

---

## 3. 동시성 제어와 Thread Safety

### 3.1 Race Condition 방지 전략

Go의 고루틴 기반 동시성 모델에서 공유 자원에 대한 안전한 접근을 보장하기 위해 sync.Mutex를 활용

```go
var (
	dbMap = make(map[string]*gorm.DB)
	mu    sync.Mutex
)
```

**Critical Section 보호**:

- dbMap 접근 시 발생할 수 있는 Race Condition 완전 차단
- 멀티 고루틴 환경에서 데이터 정합성 보장
- 읽기/쓰기 작업의 원자성 확보

**성능 최적화 고려사항**:

- Connection 생성 시에만 락 사용으로 일반적인 DB 접근에는 성능 영향 최소화
- 락 보유 시간을 최소화하여 동시성 저하 방지

### 3.2 Defensive Copy Pattern

```go
var (
	dbMap = make(map[string]*gorm.DB)
	mu    sync.Mutex
)
```

**동시성 안전성**:

- `mu.Lock()`, `defer mu.Unlock()`으로 Critical Section 보호
- `dbMap` 접근 시에만 락 사용
- 결과 맵 복사본 반환으로 원본 보호

NewGormMap에서 원본 dbMap을 복사하여 반환하는 것은 Immutable Object 패턴을 적용한 방어적 설계

```go
// copy 리턴 (원본 보호용 선택 가능)
result := make(map[string]*gorm.DB)
for k, v := range dbMap {
	result[k] = v
}
return result
```

### 3.3 연결 재사용 최적화

```go
if db, ok := dbMap[prefix]; ok {
	return db  // 기존 연결 재사용
}
```

이미 생성된 연결은 재사용하여 중복 연결 생성 방지

---

## 4. GORM 추상화 계층 활용

### 4.1 Layered Architecture의 구현

GORM을 통한 데이터베이스 추상화는 Hexagonal Architecture의 Port/Adapter 패턴을 구현

- **Domain Layer Isolation**: 비즈니스 로직이 특정 데이터베이스 기술에 의존하지 않음
- **Technology Agnostic**: MySQL에서 PostgreSQL로 전환 시 비즈니스 코드 변경 최소화

### 4.2 GORM Config 전략

```go
db, err := gorm.Open(mysql.Open(dsn), &gorm.Config{
	Logger: gormLogger,
})
```

실제 설정된 GORM 옵션:

- **Logger**: GORM 전용 로거 설정

GORM Config에서 Logger만을 명시적으로 설정한 것은 최소 설정 원칙(Principle of Least Configuration)을 따름

```go
db, err := gorm.Open(mysql.Open(dsn), &gorm.Config{
	Logger: gormLogger,
})
```

### 4.3 Connection Pool Integration

```go
sqlDB, err := db.DB()
sqlDB.SetMaxIdleConns(maxIdleConns)
sqlDB.SetMaxOpenConns(maxOpenConns)
sqlDB.SetConnMaxLifetime(maxConnLifeTime)
```

Connection Pool 파라미터를 설정에서 읽어와 적용

GORM과 database/sql 계층 간의 Connection Pool 설정 통합으로 두 추상화 레벨 간의 seamless한 연동을 보장

```go
sqlDB, err := db.DB()
sqlDB.SetMaxIdleConns(maxIdleConns)
sqlDB.SetMaxOpenConns(maxOpenConns)
sqlDB.SetConnMaxLifetime(maxConnLifeTime)
```

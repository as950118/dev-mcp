# MNRP-GO-11: ORM 정책

**페이지 ID**: 2107310429  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310429/MNRP-GO-11+ORM  
**최종 수정**: 2025-08-13T10:25:39.663Z  
**작성자**: 최두영  
**경로**: MNRP-GO-11: ORM 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.22 | 초안 작성 |

## 목차

---

none

---

## 1. GORM 핵심 특징

- **객체 지향적 데이터 접근**: 데이터베이스 테이블을 Go 구조체로 매핑
- **풍부한 쿼리 기능**: CRUD 작업 및 고급 쿼리 빌더 지원
- **트랜잭션 관리**: 데이터 일관성을 위한 트랜잭션 지원
- **후크 메서드**: 생명주기 이벤트 처리를 위한 후크 제공
- **연결 풀 관리**: 효율적인 데이터베이스 연결 관리

## 2. 아키텍처 및 처리 흐름

### 기본 처리 흐름

2100202172021320182468141Untitled Diagram-1753336597460.drawio11https://okestro.atlassian.net/wikiUntitled Diagram-1753336597460.drawio0876551

## 3. 연결 관리

프로젝트에서는 싱글톤 패턴을 사용하여 GORM 인스턴스를 관리

```go
// 단일 DB 연결 초기화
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

// 다중 DB 연결 초기화
func NewGormMap(prefixes ...string) map[string]*gorm.DB {
    mu.Lock()
    defer mu.Unlock()
    for _, prefix := range prefixes {
        if _, ok := dbMap[prefix]; !ok {
            dbMap[prefix] = connect(prefix)
            log.Infof("✅ GORM DB connected with prefix [%s]", prefix)
        }
    }
    // copy 리턴 (원본 보호용)
    result := make(map[string]*gorm.DB)
    for k, v := range dbMap {
        result[k] = v
    }
    return result
}
```

### 연결 설정

```go
func connect(prefix string) *gorm.DB {
    // 설정 값 로드
    user := config.Get(fmt.Sprintf("%s.%s", prefix, User))
    password := config.Get(fmt.Sprintf("%s.%s", prefix, Password))
    addr := config.Get(fmt.Sprintf("%s.%s", prefix, Addr))
    port := config.GetInt(fmt.Sprintf("%s.%s", prefix, Port))
    name := config.Get(fmt.Sprintf("%s.%s", prefix, Name))
    maxIdleConns := config.GetIntOrDefault(fmt.Sprintf("%s.%s", prefix, MaxIdleConns), 5)
    maxOpenConns := config.GetIntOrDefault(fmt.Sprintf("%s.%s", prefix, MaxOpenConns), 10)
    maxConnLifeTime := time.Duration(config.GetIntOrDefault(fmt.Sprintf("%s.%s", prefix, MaxConnLifeTime), 5)) * time.Minute
    
    // DSN 생성
    dsn := fmt.Sprintf("%s:%s@tcp(%s:%d)/%s?charset=utf8mb4&parseTime=True&loc=Local",
        user, password, addr, port, name)
    
    // GORM 로거 설정
    gormLogger := log.NewGormLogrusLogger(logger.Info)
    
    // DB 연결
    db, err := gorm.Open(mysql.Open(dsn), &gorm.Config{
        Logger: gormLogger,
    })
    if err != nil {
        log.Error(err)
        panic(fmt.Sprintf("gorm DB connection failed [%s]: %v", prefix, err))
    }
    
    // 연결 풀 설정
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

## 4. 로깅 구현

GORM 쿼리 로깅을 위한 커스텀 로거 구현

```go
// GORM 로거 구현
type GormLogrusLogger struct {
    LogLevel   logger.LogLevel
    gormLogger *logrus.Logger
}

    // 로거 생성
    func NewGormLogrusLogger(level logger.LogLevel) logger.Interface {
        logFileName := fmt.Sprintf("%s_%s", config.Get(LogFile), "gorm")
        l := SetupLogrusLogger(logFileName, &CustomFormatterf{}, getLoguslLevel("info"))
        return &GormLogrusLogger{
            LogLevel:   level,
            gormLogger: l,
        }
    }
    
    // SQL 쿼리 추적
    func (l *GormLogrusLogger) Trace(ctx context.Context, begin time.Time, fc func() (string, int64), err error) {
        if l.LogLevel == logger.Silent {
            return
        }
        elapsed := time.Since(begin)
        sql, rows := fc()
        source := utils.FileWithLineNum()
        switch {
        case err != nil && l.LogLevel >= logger.Error:
            l.gormLogger.Errorf("[GORM ERROR] %s [elapsed:%s] [rows:%d] [source:%s] SQL: %s", err, elapsed, rows, source, sql)
        case elapsed > 200*time.Millisecond && l.LogLevel >= logger.Warn:
            l.gormLogger.Warnf("[SLOW QUERY] [elapsed:%s] [rows:%d] [source:%s] SQL: %s", elapsed, rows, source, sql)
        case l.LogLevel >= logger.Info:
            l.gormLogger.Infof("[QUERY] [elapsed:%s] [rows:%d] [source:%s] SQL: %s", elapsed, rows, source, sql)
        }
    }
```

## 5. GORM 사용 정책

프로젝트에서 GORM을 사용할 때 다음 정책을 준수해야 함

### 모델 정의 정책

1. **구조체 네이밍**

   - 모델 구조체는 단수형 명사로 PascalCase 사용 (예: `User`, `OrderItem`)
   - DB 테이블명은 snake\_case 및 복수형으로 자동 변환됨을 인지
2. **필드 네이밍**

   - 필드명은 PascalCase 사용 (예: `UserID`, `CreatedAt`)
   - JSON 태그와 GORM 태그를 일관되게 정렬 (GORM 태그가 먼저)

```go
type User struct {
    ID        uint      `gorm:"primaryKey" json:"id"`
    Name      string    `gorm:"size:100;not null" json:"name"`
    CreatedAt time.Time `json:"created_at"`
}
```
3. **ID 필드**

   - 기본키는 `ID uint`로 정의하여 GORM 규칙 준수
   - 복합키 필요 시 태그 명시 `gorm:"primaryKey"`
4. **표준 시간 필드**

   - 모든 모델에 `CreatedAt`, `UpdatedAt` 포함
   - 필요시 소프트 삭제를 위한 `DeletedAt gorm.DeletedAt` 추가

### 쿼리 작성 정책

1. **표준 CRUD 작업**

   - 기본 CRUD 작업은 GORM 표준 메서드 사용

```go
// 생성
db.Create(&user)

// 조회
db.First(&user, id)

// 수정
db.Model(&user).Updates(map[string]interface{}{"name": "새이름", "age": 30})

// 삭제
db.Delete(&user, id)
```
2. **조건부 쿼리**

   - 조건부 쿼리는 Where 메서드 사용
   - 파라미터는 항상 placeholder(?) 사용하여 SQL 인젝션 방지

```go
db.Where("status = ?", status).Find(&users)
```
3. **복잡한 쿼리**

   - 복잡한 조건은 체이닝 메서드 활용

```go
db.Where("status = ?", status).
    Where("created_at > ?", startDate).
    Order("id desc").
    Limit(10).
    Find(&users)
```
4. **트랜잭션 처리**

   - 트랜잭션은 함수형 API 우선 사용 (오류 처리 간소화)

```go
err := db.Transaction(func(tx *gorm.DB) error {
    if err := tx.Create(&user).Error; err != nil {
        return err
    }
    if err := tx.Create(&profile).Error; err != nil {
        return err
    }
    return nil
})
```
5. **Raw SQL**

   - 성능 최적화가 필요한 복잡한 쿼리에만 제한적으로 사용

```go
var result []struct {
    ID    uint
    Name  string
    Count int
}
db.Raw("SELECT id, name, COUNT(*) as count FROM users GROUP BY id, name").Scan(&result)
```

### 성능 최적화 정책

1. **배치 처리**

   - 대량 삽입 시 배치 처리 활용

```go
db.CreateInBatches(users, 100) // 100개씩 배치 처리
```
2. **Select 필드 최소화**

   - 필요한 필드만 선택하여 데이터 전송량 최소화

```go
db.Select("id", "name", "email").Find(&users)
```
3. **인덱스 활용**

   - 자주 사용하는 검색 조건에 인덱스 추가

```go
type User struct {
    ID     uint   `gorm:"primaryKey"`
    Email  string `gorm:"index;size:100"`
    Name   string `gorm:"index:idx_name_status,priority:1"`
    Status string `gorm:"index:idx_name_status,priority:2"`
}
```
4. **N+1 문제 방지**

   - 관계 데이터 로드 시 Preload 또는 Joins 사용

```go
// Preload 방식
db.Preload("Orders").Find(&users)

// Joins 방식
db.Joins("Orders").Find(&users)
```

### 연결 관리 정책

1. **연결 획득**

   - 항상 `NewGorm()` 또는 `NewGormMap()` 함수를 통해 GORM 인스턴스 획득
   - 직접 연결 생성 금지
2. **다중 DB 처리**

   - 다중 데이터베이스 사용 시 `NewGormMap()`으로 관리

```go
dbs := NewGormMap("main", "read_replica", "archive")
mainDB := dbs["main"]
replicaDB := dbs["read_replica"]
```
3. **읽기/쓰기 분리**

   - 성능 향상을 위해 필요 시 읽기 전용 복제본 활용

```go
// 쓰기 작업
mainDB.Create(&user)

// 읽기 작업
replicaDB.Find(&users)
```

### 오류 처리 정책

1. **오류 체크**

   - 모든 GORM 작업 후 Error 필드 확인

```go
result := db.Create(&user)
if result.Error != nil {
    // 오류 처리
    return result.Error
}
```
2. **레코드 존재 확인**

   - First, Last, Take 메서드 사용 시 ErrRecordNotFound 처리

```go
if err := db.First(&user, id).Error; err != nil {
    if errors.Is(err, gorm.ErrRecordNotFound) {
        // 레코드 없음 처리
        return nil, ErrUserNotFound
    }
    // 기타 오류 처리
    return nil, err
}
```
3. **영향받은 행 수 확인**

   - 업데이트/삭제 작업 시 RowsAffected 확인

```go
result := db.Model(&user).Update("status", "inactive")
if result.RowsAffected == 0 {
    // 영향받은 행이 없는 경우 처리
}
```

### 레포지토리 패턴 정책

1. **인터페이스 정의**

   - 각 도메인 모델에 대한 레포지토리 인터페이스 정의

```go
type UserRepository interface {
    Create(ctx context.Context, user *User) error
    FindByID(ctx context.Context, id uint) (*User, error)
    Update(ctx context.Context, user *User) error
    Delete(ctx context.Context, id uint) error
}
```
2. **구현체 분리**

   - GORM 구현체는 별도 파일로 분리

```go
type userRepositoryImpl struct {
    db *gorm.DB
}

func NewUserRepository(db *gorm.DB) UserRepository {
    return &userRepositoryImpl{db: db}
}

func (r *userRepositoryImpl) Create(ctx context.Context, user *User) error {
    return r.db.WithContext(ctx).Create(user).Error
}
```
3. **트랜잭션 전파**

   - 서비스 레이어에서 시작된 트랜잭션 전파 지원

```go
func (r *userRepositoryImpl) CreateWithTx(ctx context.Context, tx *gorm.DB, user *User) error {
    return tx.WithContext(ctx).Create(user).Error
}
```

## 6. GORM 사용 방향성

### 데이터베이스 연결 관리

1. **싱글톤 패턴 사용**

   - 항상 `NewGorm()` 또는 `NewGormMap()` 함수를 통해 GORM 인스턴스 획득
   - 중복 연결 방지 및 리소스 효율성 증대
2. **연결 풀 최적화**

   - 기본 설정: MaxIdleConns=5, MaxOpenConns=10, MaxConnLifeTime=5분
   - 워크로드에 따라 필요시 조정

### 쿼리 성능 최적화

1. **슬로우 쿼리 모니터링**

   - 200ms 이상 소요되는 쿼리는 자동으로 경고 로그 출력
   - 정기적인 슬로우 쿼리 분석 및 최적화
2. **쿼리 디버깅**

   - 개발 환경에서는 Info 레벨 로깅 사용
   - 프로덕션 환경에서는 Warning 또는 Error 레벨로 조정

### 트랜잭션 관리

1. **트랜잭션 범위 최소화**

   - 필요한 최소 작업만 트랜잭션 내에서 수행
   - 긴 트랜잭션은 리소스 점유 및 데드락 위험 증가
2. **오류 처리 철저**

   - panic 상황에서도 롤백 보장
   - defer 구문을 활용한 안전한 트랜잭션 관리

## 7. 설계 원칙

### 레포지토리 패턴

1. **관심사 분리**

   - 비즈니스 로직과 데이터 액세스 로직 분리
   - 인터페이스 기반 설계로 테스트 용이성 확보
2. **응집도 높은 레포지토리**

   - 각 레포지토리는 단일 도메인 모델에 집중
   - 관련 쿼리 로직을 한 곳에 모아 유지보수성 향상

### 보안 고려사항

1. **SQL 인젝션 방지**

   - 파라미터화된 쿼리 사용
   - 사용자 입력을 쿼리에 직접 연결 금지
2. **민감 데이터 처리**

   - 민감 정보는 필요 시 gorm 태그로 제외 처리

## 8. 요약

GORM은 Go 애플리케이션의 데이터베이스 작업을 간소화하는 강력한 ORM 라이브러리. 제시하는 표준과 사례를 따름으로써, 성능, 유지보수성, 보안성이 확보된 데이터 액세스 계층을 구현할 수 있음.

핵심 원칙

- 싱글톤 패턴으로 GORM 인스턴스 관리
- 효율적인 연결 풀 설정
- 표준화된 모델 및 쿼리 작성 방식 준수
- 슬로우 쿼리 모니터링 및 최적화
- 적절한 트랜잭션 관리
- 레포지토리 패턴을 통한 관심사 분리
- 보안을 위한 쿼리 파라미터화

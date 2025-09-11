# MNRP-BE-20 : Common Bean/IoC Config

**페이지 ID**: 2107245306  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245306/MNRP-BE-20+Common+Bean+IoC+Config  
**최종 수정**: 2025-08-13T10:03:02.430Z  
**작성자**: 최두영  
**경로**: MNRP-BE-20 : Common Bean/IoC Config

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.18 | 초안 작성 |
|  | 2025.07.21 | Bean 구조 작성 |

---

none

---

# 1. **Common Bean/IoC Config** 아키텍처

## 1-1. 논리적 구조

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Controller    │  │    Service      │  │  Repository  │ │
│  │     Beans       │  │     Beans       │  │    Beans     │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                  Infrastructure Layer                       │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Database      │  │    Message      │  │   External   │ │
│  │ Configuration   │  │ Configuration   │  │Configuration │ │
│  │     Beans       │  │     Beans       │  │    Beans     │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                     Common Layer                            │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Essential     │  │   Optional      │  │     Util     │ │
│  │     Beans       │  │     Beans       │  │    Beans     │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 1-2. 물리적 구조

```
okestro-cmp-java/                         # 루트 프로젝트
│
├── 📁 infrastructure/               
│   ├── 📁 database/                   
│   │   ├── 📁 database-core/            
│   │   ├── 📁 iam-mariadb-jpa-starter/ 
│   │   │   └── IamMariadbJpaConfig.java         # IAM DB JPA Bean  
│   │   └── 📁 maestro-mariadb-jpa-starter/
│   │       └── MaestroMariadbJpaConfig.java     # Maestro DB JPA Bean 
│   ├── 📁 external/                      
│   │   └── (외부 API, 서드파티 연동)
│   │
│   └── 📁 messaging/                      
│       └── KafkaConfig.java         # Kafka Config Bean  
│
├── 📁 governance/                     
│   ├── 📁 user/
│   │       └── UserControlller.java        # User Controller Bean  
│   │       └── UserService.java            # User Service Bean  
│   │       └── UserRepository.java         # User Repository Bean  
│   └── 📁 notification/             
├── 📁 inventory(cloud)/              
│   ├── 📁 aws/                        
│   │   └── (AWS 리소스 관리 모듈)
│   └── 📁 ncp/                        
│       └── (NCP 리소스 관리 모듈)
├── 📁 common/                        
│   ├── 📁 common-core/
│   │   └── Util.java               # Common Util Bean  
│   │   └── Validation.java         # Common Validation Bean  
│   └── 📁 common-security/   
│   │   └── 📁 secret-core/        
│   │   │   └── SecretLogService.java         # Secret Logging Bean  
│   │   └── 📁 aes-secret/   
│   │       └── AesSecretUtil.java         # AES 알고리즘 Bean  
│
└── src/                           
    └── main/
        ├── java/
        │   └── com.okestro/
        │       ├── config/        
        │       └── OkestroApplication.java
        └── resources/
            └── application.yml   
```

## 1-3. Bean 생성 흐름도

# 2. 공통 Bean

## 2-1. 공통 Bean 정의 원칙

- **도메인 모듈과 분리**: 공통 Bean들을 별도의 common, infrastructure 모듈에 정의
- **단일 책임 원칙**: 각 공통 Bean은 명확한 단일 책임을 가져야 함
- **버전 관리**: 공통 Bean의 변경 시 하위 호환성 고려
- **문서화** : README와 주석에 상세 설명 작성

## 2-2. 공통 Bean유형

### **1). 필수 공통 Bean (Common)**

- 모든 모듈에서 기본적으로 사용되는 Bean
- 애플리케이션 전반에 걸쳐 필수적으로 필요한 Bean
- 예: ObjectMapper, RestTemplate, 기본 DataSource

### **2). 선택적 공통 Bean (Starter)**

- 특정 기능이 필요한 모듈에서만 선택적으로 사용하는 Bean
- 스타터 모듈 형태로 제공되어 필요에 따라 의존성 추가
- 관련 환경변수는 해당 모듈에서 관리
- 예: `iam-maraidb-starter`, `cache-starter`

# 3. Bean 관리

## 3-1. 개요.

Spring Framework에서 Bean은 IoC 컨테이너에 의해 관리되는 객체입니다. 효율적이고 일관된 Bean 관리를 위한 정책을 정의합니다.

## 3-2. Bean 이름

Bean 충돌 문제가 발생하는 것을 예방하기 위해서 아래 규칙에 따른 Bean 명명 규칙이 정의됩니다.

- 동일한 타입의 여러 Bean이 있을 경우 명시적 이름 지정
- `@Qualifier` 어노테이션 활용

### 1). 명명 규칙

- **접두사 규칙** : 비즈니스 도메인을 나타내는 접두사 사용

```java
@Component("notification~")
@Component("notification~")

@Component("ncpStorage~")
@Component("ncpStorage~")
```

**- 접미사 규칙**:

| **클래스** | **형식** |
| --- | --- |
| **Service 클래스** | `~Service` |
| **Repository 클래스** | `~Repository` |
| **Controller 클래스** | `~Controller` |
| **Configuration 클래스** | `~Config` |
| **Request 클래스** | `~Request` |
| **Reponse 클래스** | `~Response` |

**- Camel Case 사용**: Bean 이름은 camelCase를 사용합니다.

```java
@Component
public class notificationSenderService { }
```

**- 의미있는 이름**: Bean의 역할과 책임 및 도메인을 명확히 나타내는 이름을 사용합니다.

```java
// 좋은 예
@Component("notificationSenderService")
@Component("ncpStorageService")

// 나쁜 예
@Component("service1")
@Component("util")
```

## 3-3. 패키지(Component Scan)

### 1). 패키지 구조 원칙

```
com.company.project
├── controller/      # 웹 컨트롤러
├── service/         # 비즈니스 로직
├── repo/            # 데이터 접근 계층
└── domain/          # 도메인 모델
│  ├── vo /
│  └── dto /                        
```

### 2). Component Scan 설정

- **Base Package 명시**: 명확한 스캔 범위 지정

  ```java
  @SpringBootApplication
  @ComponentScan(basePackages = "com.okestro")
  public class OkestroApplication { }
  ```

- **제외 패턴 설정**: 불필요한 스캔 방지

  ```java
  @ComponentScan(
    basePackages = "com.okestro",
    excludeFilters = @ComponentScan.Filter(
        type = FilterType.REGEX,
        pattern = "com.okestro.poc.test.*"
    )
  )
  ```

## 3-4. 의존성 관리

### 1). 의존성 주입 방식

1. **Constructor Injection (권장)**

  ```java
  @Service
  public class UserService {
      private final UserRepository userRepository;
      
      public UserService(UserRepository userRepository) {
          this.userRepository = userRepository;
      }
  }
  ```

2. **Field Injection (지양)**

  ```java
  // 사용 지양
  @Service
  public class UserService {
      @Autowired
      private UserRepository userRepository;
  }
  ```

### 2). 의존성 검증

- **필수 의존성**: `@Autowired(required = true)` (기본값)
- **선택적 의존성**: `Optional<T>` 또는 `@Autowired(required = false)` 사용
- **조건부 Bean**: `@ConditionalOnProperty`, `@ConditionalOnClass` 활용

## 3-5. Bean 스코프

### 1). 스코프 유형 및 사용 지침

- **Singleton (기본)**: 상태가 없는 서비스 클래스
- **Prototype**: 상태를 가지는 객체, 매번 새 인스턴스 필요
- **Request**: 웹 요청별 인스턴스 (웹 애플리케이션)
- **Session**: 세션별 인스턴스 (웹 애플리케이션)

```java
@Component
@Scope("prototype")
public class StatefulService {
    // 상태를 가지는 서비스
}
```

## 3-6. Bean 설정

### 1) Java Configuration

```java
@Configuration
public class AppConfig {
    
    @Bean
    @Primary
    public DataSource primaryDataSource() {
        return new HikariDataSource();
    }
    
    @Bean
    @Qualifier("secondary")
    public DataSource secondaryDataSource() {
        return new HikariDataSource();
    }
}
```

### 2) Profile 기반 설정

```java
@Configuration
@Profile("production")
public class ProductionConfig {
    // 운영 환경 설정
}

@Configuration
@Profile("development")
public class DevelopmentConfig {
    // 개발 환경 설정
}
```

### 3) Bean 검증

1. **Bean 등록 확인**: 애플리케이션 시작 시 로그 확인
2. **의존성 주입 검증**: 필수 의존성 누락 확인
3. **순환 의존성 검사**: 애플리케이션 컨텍스트 로딩 확인

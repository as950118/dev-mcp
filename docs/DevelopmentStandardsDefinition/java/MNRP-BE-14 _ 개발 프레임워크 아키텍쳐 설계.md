# MNRP-BE-14 : 개발 프레임워크 아키텍쳐 설계

**페이지 ID**: 2107244911  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244911/MNRP-BE-14  
**최종 수정**: 2025-08-13T10:01:57.041Z  
**작성자**: 최두영  
**경로**: MNRP-BE-14 : 개발 프레임워크 아키텍쳐 설계

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.07.10 | Framework 선정 |
|  | 2025.07.17 | Framework 뷰로 변경, 아키텍처 뷰 작성 |
|  | 2025.07.17 | 트랜잭션 **Transactional**, **AOP Service Interface** 내용 추가(위치 변경 필요) |
|  |  |  |

none

---

## 1. 개요

Framework 아키텍처에 대한 심층적 이해를 통해 개발 표준을 수립하고, 이를 바탕으로 효율적이고 일관된 개발 환경을 조성하기 위함입니다.

---

## 2. Logical 아키텍처 뷰

2100200779411819592973441BE\_논리적아키텍처\_뷰.drawio27https://okestro.atlassian.net/wiki제목 없는 다이어그램-1752823799241.drawio012762320.3

---

## 3. 설명

### 1. API Gateway Layer

| **속성값** | **설명** |
| --- | --- |
| **Load Balancer** | - 여러 서버 인스턴스로 트래픽 분산 - 서버 장애 시 자동 failover - 성능 최적화 및 가용성 향상 |
| **API Gateway** | - 모든 API 요청의 진입점 - 라우팅, 프록시 역할 - 서비스 간 통신 관리 |
| **Authentication** | - 사용자 인증 (로그인, 토큰 검증) - JWT, OAuth 등 토큰 기반 인증 - 권한 확인 및 보안 게이트웨이 |
| **SSL/TLS** | - HTTPS 통신 보안 - 데이터 암호화/복호화 - 인증서 관리 |
| **CORS** | - Cross-Origin Resource Sharing - 브라우저 보안 정책 관리 - 다른 도메인 간 API 호출 허용 |

### 2. Presentation Layer

| **속성값** | **설명** |
| --- | --- |
| **Filter** | - 요청 전처리 (로깅, 인코딩 등) - 보안 필터 (XSS, CSRF 방어) - 공통 처리 로직 |
| **DispatcherServlet (Central Controller)** | - Spring MVC의 핵심 컨트롤러 - 모든 HTTP 요청을 받아서 적절한 핸들러로 라우팅 - 프론트 컨트롤러 패턴 |
| **Handler Mapping (URL Mapping)** | - URL 패턴과 컨트롤러 메서드 매핑 - @RequestMapping, @GetMapping 등 어노테이션 처리 - 요청 URL에 따른 핸들러 결정 |
| **Exception Handler (@ControllerAdvice)** | - 전역 예외 처리 - 에러 응답 표준화 - 로깅 및 에러 모니터링 |
| **Handler Adapter (Process)** | - 실제 컨트롤러 메서드 실행 - 파라미터 바인딩, 검증 - 메서드 호출 및 결과 처리 |
| **ViewResolver** | - 뷰 이름을 실제 뷰로 변환 - JSON, XML, HTML 등 응답 형식 결정 - 템플릿 엔진과 연동 |
| **Request/Response DTO** | - 요청/응답 데이터 전송 객체 - JSON ↔ 객체 변환 - 데이터 검증 및 직렬화 |
| **Controller (Handle Request)** | - 비즈니스 로직 호출 - 요청 처리 및 응답 생성 - 실제 API 엔드포인트 구현 |

### 3. Business Layer(Model/Service)

| **속성값** | **설명** |
| --- | --- |
| **Service Interface** | - 비즈니스 로직의 계약 정의 - 메서드 시그니처와 동작 명세 - 구현체와 클라이언트 간 결합도 감소 |
| **Service Impl (Central Orchestrator)** | - 비즈니스 로직의 실제 구현체 - 여러 컴포넌트들을 조합해 비즈니스 흐름 관리 - 트랜잭션 경계 설정 (@Transactional) |
| **Business Rule** | - 비즈니스 규칙과 정책 구현 - 유효성 검증 로직 - 도메인 특화 규칙 (할인 정책, 승인 규칙 등) |
| **Domain Model** | - 핵심 도메인 객체 (Entity, Value Object) - 도메인 로직 캡슐화 - 비즈니스 개념을 코드로 표현 |
| **Business Logic** | - 실제 비즈니스 처리 로직 - 계산, 변환, 조작 등의 업무 로직 - 도메인 서비스 구현 |

### 4. Adapter Layer

| **속성값** | **설명** |
| --- | --- |
| **Repository Adapter** | - Repository Interface의 구현체 - 데이터 접근 로직을 비즈니스 로직과 분리 - 다양한 데이터 소스 추상화 |
| **Repository Impl** | - 실제 데이터베이스 접근 구현 - JPA, MyBatis 등 기술 구현체 - CRUD 연산 및 쿼리 실행 |
| **External API Adapter** | - 외부 API 호출 및 응답 처리 - REST, SOAP 등 외부 서비스 연동 - 외부 시스템과의 통신 추상화 |
| **File Storage Adapter** | - 파일 저장소 접근 (S3, 로컬 파일시스템 등) - 파일 업로드/다운로드 처리 - 스토리지 시스템 추상화 |
| **Logging Adapter** | - 로깅 시스템 연동 - 구조화된 로그 생성 - 모니터링 및 디버깅 지원 |
| **Kafka Adapter** | - 메시지 큐 시스템 연동 - 이벤트 발행/구독 처리 - 비동기 통신 및 이벤트 드리븐 아키텍처 |

### 5. Data Access Layer

| **속성값** | **설명** |
| --- | --- |
| **Repository Interface (Data Contract)** | - JpaRepository 상속하는 메인 인터페이스 - 데이터 접근의 계약 정의 - 기본 CRUD 메서드 제공 |
| **Spring Data JPA** | - Repository Interface의 자동 구현체 - 메서드 이름 기반 쿼리 생성 - 기본 CRUD 및 페이징 지원 |
| **Custom Repository Impl** | - Query Interface의 구현체 - 복잡한 비즈니스 쿼리 구현 - QueryDSL, JPQL 활용 - 복잡한 쿼리 구현체 - QueryDSL, JPQL 활용 |
| **Type Convert** | - DTO ↔ Entity 변환 - AttributeConverter (@Convert) - JSON ↔ Object 변환 - 데이터 타입 변환 |
| **QueryDSL** | - 타입 세이프한 쿼리 빌더 - 컴파일 타임 쿼리 검증 - 동적 쿼리 구성 |
| **Data Mapper** | - @Table, @Column 매핑 정보 - 결과셋 매핑 규칙 - Projections 및 DTO 매핑 |
| **Entity Manager** | - JPA 영속성 컨텍스트 관리 - 엔티티 생명주기 관리 - 1차 캐시 및 변경 감지 |
| **JPA Entity (Hibernate-backed)** | - 데이터베이스 테이블과 매핑 - 도메인 객체 영속화 - 연관관계 설정 |
| **Hibernate Core** | - JPA 구현체 - SQL 생성 및 실행 - 2차 캐시, 지연 로딩 |
| **Auditing** | - @CreatedDate, @LastModifiedDate - 엔티티 변경 이력 자동 관리 - 감사 정보 추적 |

---

## 4. 기술 스택 아키텍처 뷰

10199524391519952438331기술스택아키텍처.drawio0https://okestro.atlassian.net/wiki1959297344기술스택아키텍처.drawio06I0OCvxSQrVGMHxT2VVA 18901c7961e25600c4aefb9236e074f17e5c6a1ec4c6cautotop1020

---

## 5. 트랜잭션

### 1. @Transactional 어노테이션

1. Spring Framework에서 가장 널리 사용되는 선언적 트랜잭션 방식

   **특징:**

   - 메서드나 클래스에 `@Transactional` 애노테이션을 붙여서 트랜잭션을 선언
   - Spring AOP(Aspect-Oriented Programming)를 기반으로 동작
   - 런타임에 프록시 객체를 생성하여 트랜잭션 경계를 관리

   **사용 예시:**

   java

   ```java
   // 인터페이스
   @Service
   public class UserService {
      
      @Transactional
      public void createUser(User user) {
         userRepository.save(user);
         // 트랜잭션이 자동으로 시작되고 커밋됨
      }
      
      @Transactional(readOnly = true)
      public User findUser(Long id) {
         return userRepository.findById(id);
      }
   }
   ```

   **장점:**

   1. 코드가 간결하고 가독성이 좋음
   2. 트랜잭션 속성을 애노테이션으로 쉽게 설정 가능
   3. 비즈니스 로직과 트랜잭션 코드가 분리됨

### 2. AOP(Aspect-Oriented Programming) Service Interface

1. 프록시 기반의 AOP를 활용한 보다 명시적인 트랜잭션 관리 방식

   **특징:**

   - 인터페이스와 구현체를 분리하여 설계
   - TransactionTemplate이나 PlatformTransactionManager를 직접 사용
   - 더 세밀한 트랜잭션 제어가 가능

   **사용 예시:**

   ```java
   // 인터페이스
   public interface UserService {
      void createUser(User user);
      User findUser(Long id);
   }

   // 구현체
   @Service
   public class UserServiceImpl implements UserService {
      
      @Autowired
      private TransactionTemplate transactionTemplate;
      
      @Override
      public void createUser(User user) {
         transactionTemplate.execute(status -> {
               userRepository.save(user);
               return null;
         });
      }
   }
   ```

   **장점:**

   - 트랜잭션 처리 로직을 더 명확하게 제어 가능
   - 복잡한 트랜잭션 시나리오에 적합
   - 트랜잭션 상태에 따른 세밀한 처리 가능

### 3. 결론

**@Transactional**

- 간단한 트랜잭션 처리가 필요한 경우
- 빠른 개발과 코드 간소화가 우선인 경우
- 대부분의 일반적인 비즈니스 로직
- `@Transactional` 방식이 **Spring의 표준이며 대부분의 상황에서 권장**되는 방식 사용

---

## 6. @Transactional 시퀀스 다이어그램

---

## 7. @Transational 논리적 아키텍처 뷰

2100200854758219592973441transactional\_논리적아키텍처.drawio11https://okestro.atlassian.net/wikitransactional\_논리적아키텍처.drawio0959.1199999999999640

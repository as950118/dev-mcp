# NSX Segment 생성 API 상세 개발 명세서

## 1. 프로젝트 개요

### 1.1 배경
VMware NSX-T 환경에서 네트워크 가상화를 위한 세그먼트 생성 기능이 필요합니다. 이 API는 클라우드 관리 플랫폼의 일부로서 사용자가 논리적 네트워크 세그먼트를 생성할 수 있도록 지원합니다.

### 1.2 기능 범위
**단일 기능**: NSX 세그먼트 생성 API 개발
- 다른 CRUD 기능(조회, 수정, 삭제)은 포함하지 않음
- 오직 POST 요청을 통한 새 세그먼트 생성만 구현

### 1.3 기대 효과
- 사용자가 웹 콘솔을 통해 네트워크 세그먼트를 쉽게 생성
- NSX Manager의 복잡한 API를 추상화하여 단순한 REST API 제공
- 감사 로그를 통한 변경 이력 추적

## 2. 기술 명세

### 2.1 개발 환경
- **Framework**: Spring Boot 3.0.3
- **Java**: OpenJDK 17
- **Build Tool**: Gradle 8.x
- **Database**: MariaDB 11.x (개발시 H2 인메모리 허용)
- **HTTP Client**: Spring WebFlux WebClient
- **JSON Processing**: Jackson 2.14.x
- **Documentation**: SpringDoc OpenAPI 3
- **Logging**: Logback + SLF4J

### 2.2 필수 의존성
Gradle 설정에 다음 의존성들이 포함되어야 합니다:
- spring-boot-starter-web
- spring-boot-starter-webflux  
- spring-boot-starter-data-jpa
- spring-boot-starter-validation
- springdoc-openapi-starter-webmvc-ui
- jackson-databind
- mariadb-java-client

### 2.3 프로젝트 구조
다음 패키지 구조로 개발해주세요:
- 컨트롤러: `com.example.vmwareapi.nsx.networking.connectivity.segment.controller`
- 서비스: `com.example.vmwareapi.nsx.networking.connectivity.segment.service`
- 모델: `com.example.vmwareapi.nsx.networking.connectivity.segment.model`
- 예외: `com.example.vmwareapi.nsx.networking.connectivity.segment.exception`
- 공통: `com.example.vmwareapi.common`

## 3. API 상세 명세

### 3.1 엔드포인트 정의
```
POST /nsx/segments/{segment-id}
```

### 3.2 컨트롤러 요구사항

#### 3.2.1 클래스 설계 방향
- RestController 어노테이션 사용
- CrossOrigin으로 모든 도메인 허용
- RequiredArgsConstructor로 의존성 주입
- Slf4j 로깅 활용
- Operation 어노테이션으로 Swagger 문서화

#### 3.2.2 메서드 설계
- PathVariable로 segment-id 추출
- RequestBody와 Valid로 요청 검증
- ResponseDto 래퍼로 통일된 응답 형식
- 적절한 HTTP 상태 코드 반환 (201 Created)

### 3.3 요청 데이터 모델 (DTO) 설계

#### 3.3.1 SegmentCreateRequestDto 요구사항
다음 필드들을 포함하여 설계해주세요:

**필수 필드**:
- displayName: 세그먼트 표시 이름 (최대 255자, 공백 불가)
- transportZonePath: Transport Zone 경로 (정규식 패턴 검증 필요)
- connectivityPath: Tier-1 게이트웨이 경로 (정규식 패턴 검증 필요)

**선택 필드**:
- adminState: 관리 상태 ("UP" 또는 "DOWN", 기본값 "UP")
- description: 세그먼트 설명 (최대 1024자)
- subnets: 서브넷 정보 배열 (CIDR 형식 검증)
- vlanIds: VLAN ID 목록 (1-4094 범위)
- advancedConfig: 고급 설정 객체

#### 3.3.2 검증 어노테이션 활용
- NotBlank, Size, Pattern 어노테이션 적극 활용
- 커스텀 검증 메시지 정의
- 중첩 객체에 대한 Valid 어노테이션 적용

#### 3.3.3 JSON 프로퍼티 매핑
- JsonProperty 어노테이션으로 camelCase ↔ snake_case 매핑
- Jackson 설정으로 전역 네이밍 전략 적용

### 3.4 응답 데이터 모델 설계

#### 3.4.1 ResponseDto 래퍼 클래스
모든 API 응답을 다음 구조로 래핑:
- data: 실제 응답 데이터 (Generic 타입)
- message: 처리 결과 메시지
- timestamp: 응답 시간
- status: 처리 상태 ("SUCCESS" 또는 "ERROR")

#### 3.4.2 SegmentCreateResponseDto
NSX API 응답을 매핑하는 DTO 클래스 필요:
- NSX에서 반환되는 모든 필드 포함
- JsonProperty로 snake_case → camelCase 변환
- 시간 필드는 Long 타입으로 Unix timestamp 처리

## 4. 서비스 계층 상세 명세

### 4.1 SegmentService 설계 요구사항

#### 4.1.1 클래스 구조
- Service 어노테이션 사용
- RequiredArgsConstructor로 의존성 주입
- Slf4j 로깅 활용
- 다음 의존성 주입 필요:
  - WebClient (NSX API 호출용)
  - AuditLogRepository (감사 로그 저장용)
  - ObjectMapper (JSON 변환용)
  - 설정 프로퍼티 클래스

#### 4.1.2 주요 메서드 설계
**createSegment 메서드**:
- 매개변수: provider, segmentId, request
- 반환타입: SegmentCreateResponseDto
- 주요 처리 단계:
  1. 입력 검증 (segmentId 형식, 길이, 예약어 체크)
  2. JSON 직렬화 (camelCase → snake_case)
  3. NSX API 호출 (PUT 방식)
  4. 응답 역직렬화
  5. 감사 로그 저장
  6. 결과 반환

#### 4.1.3 입력 검증 로직
**segmentId 검증 요구사항**:
- null/empty 체크
- 길이 제한 (최대 255자)
- 허용 문자: 영문자, 숫자, 하이픈, 언더스코어만
- 예약어 방지: "system", "default", "admin" 등
- IllegalArgumentException으로 검증 실패 처리

#### 4.1.4 NSX API 호출 로직 설계
**WebClient 사용 방향**:
- PUT 메서드로 `/policy/api/v1/infra/segments/{segmentId}` 호출
- Content-Type: application/json 헤더 설정
- 타임아웃 30초 설정
- 4xx 에러는 커스텀 예외로 변환
- 5xx 에러는 RuntimeException으로 처리
- 재시도 로직 구현 (최대 3회)

### 4.2 WebClient 설정

#### 4.2.1 빈 설정 요구사항
- Configuration 클래스에서 WebClient 빈 생성
- NSX Manager URL을 baseUrl로 설정
- Basic Auth 헤더 자동 추가
- SSL 인증서 검증 비활성화 옵션
- Connection timeout, Read timeout 설정
- 최대 메모리 사용량 제한 (1MB)

#### 4.2.2 NSX 설정 프로퍼티
ConfigurationProperties로 다음 설정값들 관리:
- server: NSX Manager URL
- username: 인증 사용자명  
- password: 인증 비밀번호
- timeout: 요청 타임아웃 (기본 30초)
- sslVerification: SSL 검증 여부 (기본 false)

## 5. 데이터베이스 설계 상세

### 5.1 데이터베이스 ERD 요구사항

#### 5.1.1 필요한 테이블 구조
다음 테이블들 간의 관계를 고려하여 ERD를 설계해주세요:

**1. NSX Provider 테이블**
- 목적: NSX Manager 연결 정보 관리
- 주요 정보: Provider 이름, NSX Manager URL, 상태, 생성/수정 시간
- 관계: 감사 로그와 1:N 관계

**2. Project 테이블**  
- 목적: 클라우드 프로젝트 정보 관리
- 주요 정보: 프로젝트 ID, 프로젝트명, 조직 정보, 상태
- 관계: 감사 로그와 1:N 관계

**3. User 테이블**
- 목적: 시스템 사용자 정보 관리  
- 주요 정보: 사용자 ID, 이메일, 사용자명
- 관계: 감사 로그와 1:N 관계

**4. Audit Log 테이블**
- 목적: 모든 시스템 변경 이력 추적
- 주요 정보: 작업 유형, 리소스 타입, 사용자, 시간, IP
- 관계: Provider, Project, User 테이블과 N:1 관계

#### 5.1.2 테이블 관계 설계 요구사항
- Audit Log는 Provider, Project, User를 외래키로 참조
- Soft Delete 방식 사용 (삭제 플래그 컬럼 추가)
- 모든 테이블에 생성시간, 수정시간, 생성자, 수정자 정보 포함
- 적절한 인덱스 설계 (조회 성능 최적화)

#### 5.1.3 제약조건 요구사항
- 기본키: 각 테이블마다 자동증가 숫자형 기본키
- 고유키: Provider 이름, 프로젝트 ID, 사용자 ID는 고유값
- Not Null: 필수 정보는 NULL 허용 안함
- 외래키: 참조 무결성 보장

### 5.2 감사 로그 엔티티 설계

#### 5.1.1 테이블 스펙
**테이블명**: VMWARE_AUDIT_LOG (카탈로그: ECP_ADMIN)

**컬럼 정의**:
- LOG_NO: BIGINT, 자동증가, 기본키
- ACTION: VARCHAR(50), NOT NULL (예: "CREATE")
- TYPE: VARCHAR(50), NOT NULL (예: "SEGMENT")
- PROJECT_NAME: VARCHAR(255)
- PROVIDER_NAME: VARCHAR(255)
- DESCRIPTION: VARCHAR(1000)
- USER_ID: VARCHAR(100)
- IP_ADDRESS: VARCHAR(45) (IPv6 지원)
- CREATE_DT: BIGINT, NOT NULL (Unix timestamp)

#### 5.1.2 엔티티 클래스 설계 방향
- Entity, Table 어노테이션으로 테이블 매핑
- Id, GeneratedValue로 자동증가 설정
- Column으로 컬럼명과 제약조건 매핑
- PrePersist로 생성시간 자동 설정
- Builder 패턴으로 객체 생성

### 5.2 Repository 인터페이스 설계
- JpaRepository 상속
- 기본 CRUD 메서드만 사용
- 추가 쿼리 메서드는 불필요

### 5.3 감사 로그 저장 로직 요구사항
**saveAuditLog 메서드 설계**:
- 매개변수: action, segmentId, userId, ipAddress
- VmwareAuditLogEntity 객체 생성
- 현재 시간을 Unix timestamp로 설정
- TYPE은 "SEGMENT"로 고정
- DESCRIPTION은 "Created segment: {segmentId}" 형식
- 저장 실패 시에도 메인 기능에 영향 없도록 예외 처리

## 6. 예외 처리 상세

### 6.1 커스텀 예외 클래스 설계

#### 6.1.1 NsxtValidationException
- RuntimeException 상속
- NSX API 400번 에러를 래핑
- 에러 코드와 상세 정보를 포함하는 필드 추가
- 생성자 오버로딩으로 다양한 형태 지원

#### 6.1.2 ResourceConflictException  
- RuntimeException 상속
- 409 Conflict 상황 (중복 리소스) 처리
- 간단한 메시지만 포함

### 6.2 전역 예외 처리기 설계
**ControllerAdvice 클래스 요구사항**:
- 각 예외 타입별로 ExceptionHandler 메서드 정의
- ResponseStatus로 적절한 HTTP 상태 코드 설정
- ResponseDto 형태로 통일된 에러 응답 반환
- MethodArgumentNotValidException 처리로 검증 에러 세부화

## 7. 보안 및 인증

### 7.1 HTTP 헤더 처리 컴포넌트
**HttpRequestHeaderComponent 설계**:
- Component 어노테이션으로 빈 등록
- HttpServletRequest 주입 받아 헤더 추출
- 다음 헤더값들 처리:
  - Provider: NSX 환경 식별자
  - userId: 사용자 ID
  - X-Forwarded-For, X-Real-IP: 클라이언트 IP

### 7.2 보안 검증 컴포넌트
**SecurityValidator 설계 방향**:
- 입력값에서 XSS 위험 요소 제거
- HTML 태그 제거 로직
- 위험한 JavaScript 코드 패턴 검사
- 입력 길이 제한 검증
- 특수문자 이스케이프 처리

## 8. 로깅 및 모니터링

### 8.1 로깅 전략
**로깅 레벨별 사용**:
- INFO: 요청 시작/완료, 중요 비즈니스 이벤트
- DEBUG: 상세 요청/응답 데이터, 내부 처리 과정
- WARN: 재시도 가능한 에러, 설정 문제
- ERROR: 시스템 에러, 복구 불가능한 상황

**MDC 활용**:
- 각 요청에 고유한 traceId 부여
- 전체 처리 과정에서 동일한 traceId로 추적
- 로그 패턴에 traceId 포함

### 8.2 상세 로깅 포인트
**필수 로깅 지점**:
- 요청 시작 시 segmentId, provider, traceId 기록
- 입력 검증 완료 시점
- NSX API 호출 직전과 직후 (응답시간 포함)
- 감사 로그 저장 완료
- 최종 성공/실패 결과

## 9. 테스트 명세

### 9.1 단위 테스트 설계

#### 9.1.1 SegmentServiceTest 요구사항
**테스트 구조**:
- SpringBootTest로 컨텍스트 로드
- MockBean으로 외부 의존성 모킹
- TestPropertySource로 테스트 설정 분리

**필수 테스트 케이스**:
1. 정상적인 세그먼트 생성 성공 테스트
2. 중복 segmentId로 생성 시 ResourceConflictException 테스트
3. NSX 검증 실패 시 NsxtValidationException 테스트
4. 잘못된 segmentId 형식에 대한 IllegalArgumentException 테스트
5. 필수 필드 누락 시 검증 실패 테스트

#### 9.1.2 ParameterizedTest 활용
- 다양한 잘못된 segmentId 패턴을 ValueSource로 테스트
- 각종 경계값 테스트 (길이 제한, 특수문자 등)

### 9.2 통합 테스트 설계
**SegmentControllerIntegrationTest 요구사항**:
- 실제 HTTP 요청으로 전체 플로우 테스트
- TestRestTemplate 사용
- 실제 데이터베이스 연동 테스트
- HTTP 헤더 설정 및 응답 검증

## 10. 배포 및 운영

### 10.1 설정 파일 구조
**application.yml 설계 요구사항**:

**서버 설정**:
- 포트, 컨텍스트 패스 설정
- 톰캣 스레드 풀 설정

**데이터베이스 설정**:
- MariaDB 연결 정보
- HikariCP 커넥션 풀 설정
- JPA/Hibernate 설정

**NSX 설정**:
- 환경변수 기반 외부 설정 주입
- 기본값 제공

**Jackson 설정**:
- 전역 네이밍 전략
- null 값 처리 정책

**설정 파일 예시**:
```yaml
server:
  port: 8080
  servlet:
    context-path: /api/v1

spring:
  datasource:
    url: jdbc:mariadb://${DB_HOST:localhost}:${DB_PORT:3306}/${DB_NAME:vmware}
    username: ${DB_USERNAME:root}
    password: ${DB_PASSWORD:password}
    driver-class-name: org.mariadb.jdbc.Driver
    
  jpa:
    hibernate:
      ddl-auto: validate
    properties:
      hibernate:
        dialect: org.hibernate.dialect.MariaDBDialect
        
nsx:
  server: ${NSX_SERVER:https://nsx-manager.local}
  username: ${NSX_USERNAME:admin}
  password: ${NSX_PASSWORD:password}
  timeout: ${NSX_TIMEOUT:30000}
```

### 10.2 Docker 배포 설정
**Dockerfile 요구사항**:
- OpenJDK 17 slim 이미지 기반
- JAR 파일 복사 및 실행
- 포트 8080 노출
- JVM 메모리 옵션 설정 가능

### 10.3 헬스체크 구현
**NsxHealthIndicator 설계**:
- HealthIndicator 인터페이스 구현
- NSX Manager 연결 상태 확인
- 간단한 API 호출로 응답성 테스트
- 타임아웃 설정으로 빠른 실패
- 상세한 에러 정보 제공

## 11. 성능 및 최적화

### 11.1 성능 요구사항
- **응답 시간**: 95%의 요청이 5초 이내 완료
- **동시 처리**: 최소 50개 동시 요청 처리 가능
- **메모리 사용**: 최대 512MB 힙 메모리 사용
- **에러율**: 정상 상황에서 1% 미만

### 11.2 최적화 방향
**커넥션 풀 최적화**:
- HikariCP 설정 튜닝
- 적절한 풀 사이즈와 타임아웃 설정

**WebClient 최적화**:
- 커넥션 재사용
- 적절한 타임아웃 설정
- 메모리 버퍼 크기 제한

**JVM 튜닝**:
- 적절한 힙 메모리 크기
- GC 알고리즘 선택

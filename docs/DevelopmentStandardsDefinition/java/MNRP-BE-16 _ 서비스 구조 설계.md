# MNRP-BE-16 : 서비스 구조 설계

**페이지 ID**: 2107245104  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245104/MNRP-BE-16  
**최종 수정**: 2025-08-13T10:02:26.361Z  
**작성자**: 최두영  
**경로**: MNRP-BE-16 : 서비스 구조 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.16 | 초안 작성 |

none

monitoring-service 를 참고하여 작성된 문서입니다.

## 1. 목적

본 설계는 okestro-cmp-java Repository의 아키텍처 설계를 정의합니다.

MVC(Model-View-Controller), DDD(Domain-Driven Design), TDD(Test-Driven Development) 패턴을 균형있게 활용하여 비즈니스 요구사항의 효과적 구현, 코드 품질 보장, 장기적인 유지보수성과 확장성 확보를 목적으로 합니다.

**MVC 패턴으로 계층별 관심사 분리, DDD 패턴으로 도메인 중심 모델링, TDD 패턴으로 테스트 기반 품질 보장**을 실현하고자 합니다.

## 2. 아키텍처 원칙

### 2.1. 핵심 원칙

- MVC 기반의 명확한 관심사 분리

  - **Presentation Layer**: REST API 컨트롤러, 요청/응답 처리
  - **Business Logic Layer**: 애플리케이션 서비스, 도메인 서비스
  - **Data Access Layer**: 리포지토리, 데이터 접근 추상화
- DDD 기반의 도메인 중심 설계

  - **Bounded Context**: 도메인별 경계 명확화
  - **Aggregate Root**: 데이터 일관성 보장
  - **Domain Service**: 복잡한 비즈니스 로직 캡슐화
  - **Repository Pattern**: 데이터 접근 추상화
- TDD 기반의 품질 보장

  - **Red-Green-Refactor**: 테스트 우선 개발
  - **테스트 피라미드**: Unit > Integration > E2E
  - **테스트 커버리지**: 80 이상 유지

### 2.2. 설계 목표

- **높은 응집도와 낮은 결합도**: 모듈 간 의존성 최소화
- **도메인 로직의 명확한 표현**: 비즈니스 규칙의 명확한 모델링
- **테스트 가능한 구조**: 모든 계층의 테스트 용이성 확보
- **확장 가능한 아키텍처**: 새로운 도메인 추가 및 마이크로서비스 전환 용이성

## 3. MVC 설계

### 3.1. Controller Layer

- **역할**: 사용자 요청 수신 및 응답 반환
- **책임**:

  - HTTP 요청/응답 처리
  - 입력 데이터 검증
  - Application Service 호출
  - 예외 처리 및 에러 응답
- **구조**: REST API 기반 컨트롤러

```java
@RestController
@RequestMapping("/api/dashboard")
public class DashboardController {
    
    private final DashboardService dashboardService;
    
    @PostMapping
    public CommonResponse.Response<DashboardResponse> createDashboard(@Valid @RequestBody CreateDashboardRequest request) {
        DashboardResponse response = dashboardService.createDashboard(request);
        return CommonResponse.Response.success(response);
    }
}
```

### 3.2. Service Layer

- **Application Service**:

  - **트랜잭션 관리:** 전체 비즈니스 프로세스의 트랜잭션 경계 설정
  - **도메인 로직 조율:** 여러 도메인 객체를 조합하여 복잡한 비즈니스 프로세스 실행
  - **외부 시스템 연동:** 외부 API, 메지시 큐, 파일 시스템 등과의 연동

```java
@Service
@Transactional
public class DashboardService {
    
    private final DashboardRepository dashboardRepository;
    private final IncidentRepository incidentRepository;
    
    public DashboardResponse createDashboard(CreateDashboardRequest request) {
        // 1. 사용자 권한 검증
        validateUserPermission(request.getUserId());
        
        // 2. 도메인 규칙 검증
        validateDashboardCreationRules(request);
        
        // 3. 대시보드 생성
        Dashboard dashboard = Dashboard.create(
            request.getName(),
            request.getDescription(),
            request.getUserId()
        );
        
        // 4. 저장
        dashboard = dashboardRepository.save(dashboard);
        
        // 5. 인시던트 알림 설정
        if (request.hasIncidentAlert()) {
            createIncidentFromDashboard(dashboard.getId());
        }
        
        return DashboardResponse.from(dashboard);
    }
    
    private void createIncidentFromDashboard(Long dashboardId) {
        Incident incident = Incident.create(
            "대시보드 모니터링 알림",
            "대시보드 " + dashboardId + "에서 알림이 발생했습니다.",
            IncidentPriority.MEDIUM,
            getSystemUserId()
        );
        
        incidentRepository.save(incident);
    }
}
```

### 3.3. Repository Layer

- **역할**: 데이터 접근 추상화
- **책임**:

  - 도메인 엔티티 저장/조회
  - 데이터베이스 연동
  - 캐시 관리

```java
@Repository
public interface DashboardRepository extends JpaRepository<Dashboard, Long> {
    
    List<Dashboard> findByUserId(Long userId);
    
    boolean existsByNameAndUserId(String name, Long userId);
    
    @Query("SELECT d FROM Dashboard d WHERE d.isPublic = true")
    List<Dashboard> findPublicDashboards();
}
```

### 3.4. 논리적 구조

2100200772868719900662201제목 없는 다이어그램-1753081958356.drawio33https://okestro.atlassian.net/wiki제목 없는 다이어그램-1753081958356.drawio0760760

### 3.5. 물리적 구조

```java
okestro-cmp-java/
├── 📁 common/                          # 공통 모듈 (통합)
│   ├── 📁 exception/                   # 공통 예외 처리
│   ├── 📁 response/                    # 공통 응답 형식
│   ├── 📁 validation/                  # 공통 검증 로직
│   ├── 📁 constants/                   # 공통 상수
│   ├── 📁 domain/                      # 공통 도메인 모델
│   ├── 📁 service/                     # 공통 서비스
│   │   ├── 📁 interfaces/              # 공통 서비스 인터페이스
│   │   └── 📁 implementation/          # 공통 서비스 구현체
│   └── 📁 repo/                        # 공통 리포지토리
│       ├── 📁 interfaces/              # 공통 리포지토리 인터페이스
│       └── 📁 implementation/          # 공통 리포지토리 구현체
│
├── 📁 infrastructure/                     # 인프라스트럭처 계층
│   ├── 📁 database/                       # 데이터베이스 관련
│   │   ├── 📁 database-core/              # 데이터베이스 핵심 기능
│   │   ├── 📁 iam-mariadb-jpa-starter/    # IAM MariaDB JPA 스타터
│   │   └── 📁 maestro-mariadb-jpa-starter/# maestro MariaDB JPA 스타터
│   │
│   └── 📁 external/                       # 외부 시스템 연동
│   │   └── (외부 API, 서드파티 연동)
│   │
│   └── 📁 messaging/                      # 메시징 시스템
│       └── (Kafka, RabbitMQ 등)
│
├── 📁 domainA /                        # 도메인 A (Bounded Context)
│   └── 📁 domain
│   │   ├── 📁 vo /                     # 도메인 
│   │   └── 📁 dto /                    # DTO              
│   └── 📁 controller/                  # 도메인 A 컨트롤러
│   └── 📁 service/                     # 도메인 A 서비스
│   │   ├── 📁 interfaces/              # 서비스 인터페이스
│   │   └── 📁 implementation/          # 서비스 구현체
│   └── 📁 repo/                        # 도메인 A 리포지토리
│       ├── 📁 interfaces/              # 리포지토리 인터페이스
│       └── 📁 implementation/          # 리포지토리 구현체
│            └── 📁 persistent/          
│            │   └── 📁 jpa/            # JPA 구현체
│            │   └── 📁 querydsl/       # QueryDSL 구현체
│            └── 📁 message/    
│                └── 📁 kafka/
│
├── 📁 domainB/                         # 도메인 B (Bounded Context)
│   └── 📁 domain/                      # 도메인
│   │   ├── 📁 vo/                      # VO 
│   │   └── 📁 dto/                     # DTO              
│   └── 📁 controller/                  # 도메인 B 컨트롤러
│   └── 📁 service/                     # 도메인 B 서비스
│   │   ├── 📁 interfaces/              # 서비스 인터페이스
│   │   └── 📁 implementation/          # 서비스 구현체
│   └── 📁 repo/                        # 도메인 B 리포지토리
│       ├── 📁 interfaces/              # 리포지토리 인터페이스
│       └── 📁 implementation/          # 리포지토리 구현체
│            └── 📁 persistent/          
│            │   └── 📁 jpa/            # JPA 구현체
│            │   └── 📁 querydsl/       # QueryDSL 구현체
│            └── 📁 message/    
│                └── 📁 kafka/
├── 📁 src/test/                        # 테스트 코드
│   ├── 📁 java/
│   │   └── 📁 com/okestro/monitoring/domain/
│   │       ├── 📁 domainA/             # 도메인 A 테스트
│   │       │   ├── 📁 controller/      # Controller 테스트
│   │       │   ├── 📁 service/         # Service 테스트
│   │       │   ├── 📁 repo/            # Repository 테스트
│   │       │   ├── 📁 entity/          
│   │       │   ├── 📁 vo/              
│   │       │   └── 📁 dto/            
│   │       │
│   │       ├── 📁 domainB/             # 도메인 B 테스트
│   │       │   ├── 📁 controller/      # Controller 테스트
│   │       │   ├── 📁 service/         # Service 테스트
│   │       │   ├── 📁 repo/            # Repository 테스트
│   │       │   ├── 📁 entity/          
│   │       │   ├── 📁 vo/              
│   │       │   └── 📁 dto/             
│   │       │
│   │       └── 📁 common/              # 공통 테스트
│   │           ├── 📁 service/         # 공통 서비스 테스트
│   │           └── 📁 repo/            # 공통 리포지토리 테스트
│   │
│   └── resources/
│       ├── 📁 test-data/               # 테스트 데이터
│       └── 📁 application-test.yml     # 테스트 설정
│
└── src/main/resources/                 # 설정 파일
    └── 📁 application.yml              # 공통 애플리케이션 설정
```

### 3.6. 흐름도

2100200854753719900662201제목 없는 다이어그램-1753086360760.drawio33https://okestro.atlassian.net/wiki제목 없는 다이어그램-1753086360760.drawio0760550

## 4. DDD 도메인 구조화

### 4.1. Bounded Context 설계

- **Dashboard Domain**: 대시보드 생성, 관리, 공유
- **Incident Domain**: 인시던트 생성, 할당, 해결
- **Common Domain**: 공통 도메인 모델 및 서비스

### 4.2. Aggregate Root 설계

- **Dashboard Aggregate**: 대시보드와 관련 엔티티들의 일관성 보장
- **Incident Aggregate**: 인시던트와 관련 엔티티들의 일관성 보장

```java
@Entity
@AggregateRoot
public class Dashboard {
    
    @Id
    private Long id;
    
    private String name;
    private String description;
    private Long userId;
    private boolean isPublic;
    
    @OneToMany(cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Widget> widgets = new ArrayList<>();
    
    // 도메인 로직
    public void addWidget(Widget widget) {
        validateWidgetAddition(widget);
        widgets.add(widget);
        publishWidgetAddedEvent(widget);
    }
    
    public void makePublic() {
        this.isPublic = true;
        publishDashboardMadePublicEvent();
    }
    
    // 도메인 이벤트 발행
    private void publishDashboardCreatedEvent() {
        DomainEvents.publish(new DashboardCreatedEvent(this.id, this.name));
    }
}
```

### 4.3. Domain Model 설계

- **Entity**: 식별자를 가진 도메인 객체
- **Value Object**: 불변 객체로 의미 표현

### 4.4. Repository Pattern 설계

- **Interface**: 도메인 중심의 추상화
- **Implementation**: 데이터 접근 기술 구현
- **Query**: 복잡한 조회 로직 캡슐화

## 5. TDD 기반 개발

### 5.1. 테스트 피라미드 구조

```
       /\
      /  \          Integration Tests (20%)
     /____\      
    /      \        Unit Tests (80%)
   /________\     
```

### 5.2. 테스트 계층별 설계

- **Unit Test**:

  - 도메인 엔티티 테스트
  - 서비스 로직 테스트
  - 유틸리티 클래스 테스트

```java
@ExtendWith(MockitoExtension.class)
class DashboardServiceTest {
    
    @Mock
    private DashboardRepository dashboardRepository;
    
    @Mock
    private IncidentRepository incidentRepository;
    
    @InjectMocks
    private DashboardService dashboardService;
    
    @Test
    @DisplayName("대시보드 생성 시 도메인 규칙 검증")
    void createDashboard_WithValidRequest_ShouldCreateDashboard() {
        // Given
        CreateDashboardRequest request = new CreateDashboardRequest("테스트 대시보드", "설명", 1L);
        Dashboard expectedDashboard = Dashboard.create("테스트 대시보드", "설명", 1L);
        
        when(dashboardRepository.save(any(Dashboard.class))).thenReturn(expectedDashboard);
        
        // When
        DashboardResponse result = dashboardService.createDashboard(request);
        
        // Then
        assertThat(result.getName()).isEqualTo("테스트 대시보드");
        assertThat(result.getUserId()).isEqualTo(1L);
        verify(dashboardRepository).save(any(Dashboard.class));
    }
    
    @Test
    @DisplayName("중복된 대시보드 이름으로 생성 시 예외 발생")
    void createDashboard_WithDuplicateName_ShouldThrowException() {
        // Given
        CreateDashboardRequest request = new CreateDashboardRequest("중복 이름", "설명", 1L);
        when(dashboardRepository.existsByNameAndUserId("중복 이름", 1L)).thenReturn(true);
        
        // When & Then
        assertThatThrownBy(() -> dashboardService.createDashboard(request))
            .isInstanceOf(DomainException.class)
            .hasMessage("동일한 이름의 대시보드가 이미 존재합니다.");
    }
}
```

- **Integration Test**:

  - Repository 테스트
  - Service 계층 통합 테스트
  - 외부 시스템 연동 테스트

```java
@SpringBootTest
@Transactional
class DashboardIntegrationTest {
    
    @Autowired
    private DashboardRepository dashboardRepository;
    
    @Autowired
    private DashboardService dashboardService;
    
    @Test
    @DisplayName("대시보드 생성 및 저장 통합 테스트")
    void createAndSaveDashboard_ShouldPersistToDatabase() {
        // Given
        CreateDashboardRequest request = new CreateDashboardRequest("통합 테스트 대시보드", "설명", 1L);
        
        // When
        DashboardResponse response = dashboardService.createDashboard(request);
        
        // Then
        assertThat(response.getId()).isNotNull();
        
        Dashboard savedDashboard = dashboardRepository.findById(response.getId()).orElse(null);
        assertThat(savedDashboard).isNotNull();
        assertThat(savedDashboard.getName()).isEqualTo("통합 테스트 대시보드");
    }
}
```

### 5.3. 테스트 구조 설계

```
src/test/
├── 📁 java/
│   └── 📁 com/okestro/monitoring/domain/sub-domain/
│       ├── 📁 controller/              # Controller 테스트
│       ├── 📁 service/                 # Service 테스트
│       ├── 📁 repository/              # Repository 테스트
│       ├── 📁 domain/                  # Domain 테스트
│       └── 📁 integration/             # 통합 테스트
│
└── 📁 resources/
    ├── 📁 test-data/                   # 테스트 데이터
    └── 📁 application-test.yml         # 테스트 설정
```
```
src/test/
├── 📁 java/
│   └── 📁 com/okestro/monitoring/domain/sub-domain/
│       ├── 📁 controller/              # Controller domain
                 UserController.java
│       ├── 📁 service/                 # Service domain
                UserService.java         
│       ├── 📁 repo/                   # Repository domain
                UserRe.java  
│       ├── 📁 entity/                  # DTO 는 계층(Layer) 간 데이터 교환이 이루어질 수 있도록 하는 객체 테스트
                UserEntity.java  
│       └── 📁 vo/                        # Entity 확장, Controller, Service 데이터 전송
        └── 📁 dto/                       # Entity 확장, Controller, Service 데이터 전송
│
└── 📁 resources/
    ├── 📁 test-data/                   # 테스트 데이터
    └── 📁 application-test.yml         # 테스트 설정
```
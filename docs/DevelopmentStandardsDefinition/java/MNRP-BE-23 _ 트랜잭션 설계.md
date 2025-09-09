# MNRP-BE-23 : 트랜잭션 설계

**페이지 ID**: 2107245445  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245445/MNRP-BE-23  
**최종 수정**: 2025-08-13T10:03:20.650Z  
**작성자**: 최두영  
**경로**: MNRP-BE-23 : 트랜잭션 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |
|  | 2025.07.24 | 워크플로우 다이어그램 |

none

# 1. 개요

공통 모듈에서 트랜잭션 관리를 위한 설정과 유틸리티를 제공합니다.

선언적 트랜잭션(`@Transactional`)과 프로그래밍적 트랜잭션(`TransactionTemplate`)을 모두 지원하여 다양한 트랜잭션 요구사항을 처리할 수 있습니다.

**선언적인 트랜잭션 구성 이미지**

mermaidflowchart TD
A[클라이언트 요청] --> B[프록시 객체 생성]
B --> C[트랜잭션 매니저 획득]
C --> D[트랜잭션 시작]
D --> E[실제 메서드 호출]
E --> F{성공?}
F -->|Yes| G[자동 커밋]
F -->|No| H[자동 롤백]
G --> I[응답 반환]
H --> I
E --> J[데이터베이스 작업]
J --> K[데이터 읽기/쓰기/수정/삭제]
K --> E

**프로그래밍 방식 트랜잭션 이미지**

mermaidflowchart TD
A[클라이언트 요청] --> B[TransactionTemplate 생성]
B --> C[트랜잭션 매니저 획득]
C --> D[트랜잭션 시작]
D --> E[콜백 메서드 실행]
E --> F{성공?}
F -->|Yes| G[수동 커밋]
F -->|No| H[수동 롤백]
G --> I[응답 반환]
H --> I
E --> J[데이터베이스 작업]
J --> K[데이터 읽기/쓰기/수정/삭제]
K --> E

---

# 2. 구조

```
common/common-core/src/main/java/com/okestro/common/
├── transaction/
│   └── TransactionTemplateUtils.java  # 프로그래밍적 트랜잭션 유틸리티
├── config/
│   ├── CommonModuleConfig.java        # 공통 모듈 설정
│   └── TransactionConfig.java         # 트랜잭션 설정
└── annotation/
    └── Transactional.java             # 트랜잭션 어노테이션 (Spring 제공)
```

---

# 3. 트랜잭션 설정 (Configuration)

## 3.1 TransactionConfig

트랜잭션 관리자를 설정하는 클래스입니다.

```java
@Configuration
@EnableTransactionManagement
@Slf4j
public class TransactionConfig {
    @Autowired
    private DataSource dataSource;

    @Bean
    public PlatformTransactionManager transactionManager() {
        DataSourceTransactionManager transactionManager = new DataSourceTransactionManager();
        transactionManager.setDataSource(dataSource);
        transactionManager.setDefaultTimeout(30);
        transactionManager.setRollbackOnCommitFailure(true);
        log.info("TransactionManager configured with default timeout: {} seconds",
            transactionManager.getDefaultTimeout());
        return transactionManager;
    }

    @Bean
    public TransactionTemplate transactionTemplate(PlatformTransactionManager transactionManager) {
        TransactionTemplate template = new TransactionTemplate(transactionManager);
        template.setIsolationLevel(TransactionDefinition.ISOLATION_READ_COMMITTED);
        template.setTimeout(30);
        template.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRED);
        log.info("TransactionTemplate configured with isolation: READ_COMMITTED, timeout: {} seconds",
            template.getTimeout());
        return template;
    }

    @Bean
    public TransactionTemplate readOnlyTransactionTemplate(PlatformTransactionManager transactionManager) {
        TransactionTemplate template = new TransactionTemplate(transactionManager);
        template.setIsolationLevel(TransactionDefinition.ISOLATION_READ_COMMITTED);
        template.setTimeout(10);
        template.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRED);
        template.setReadOnly(true);
        log.info("ReadOnly TransactionTemplate configured");
        return template;
    }
}
```

## 3.2 CommonModuleConfig

공통 모듈의 전체 설정을 관리하는 클래스입니다.

```java
@Configuration
@Import({TransactionConfig.class, CommonAopConfig.class, CommonExceptionConfig.class})
@Slf4j
public class CommonModuleConfig {
    public CommonModuleConfig() {
        log.info("Common configuration initialized");
        log.info("Features enabled:");
        log.info("- Transaction Management");
        log.info("- AOP Logging");
        log.info("- Performance Monitoring");
        log.info("- Security Monitoring");
    }
}
```

---

# 4. 프로그래밍적 트랜잭션 (Programmatic Transaction)

## 4.1 TransactionTemplateUtils

```java
@Component
@Slf4j
public class TransactionTemplateUtils {

    @Autowired
    private TransactionTemplate transactionTemplate;

    @Autowired
    private TransactionTemplate readOnlyTransactionTemplate;

    public <T> T executeInTransaction(TransactionCallback<T> action) {
        return transactionTemplate.execute(action);
    }

    public <T> T executeInReadOnlyTransaction(TransactionCallback<T> action) {
        return readOnlyTransactionTemplate.execute(action);
    }

    public <T> T executeWithoutTransaction(TransactionCallback<T> action) {
        return action.doInTransactionWithoutResult(null);
    }

    public <T> T executeInNewTransaction(TransactionCallback<T> action) {
        TransactionTemplate newTransactionTemplate = new TransactionTemplate(
            transactionTemplate.getTransactionManager());
        newTransactionTemplate.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
        newTransactionTemplate.setIsolationLevel(TransactionDefinition.ISOLATION_READ_COMMITTED);
        newTransactionTemplate.setTimeout(30);
        return newTransactionTemplate.execute(action);
    }

    public boolean isTransactionActive() {
        return TransactionSynchronizationManager.isActualTransactionActive();
    }

    public boolean isReadOnly() {
        return TransactionSynchronizationManager.isCurrentTransactionReadOnly();
    }
}
```

---

# 5. 선언적 트랜잭션 (Declarative Transaction)

## 5.1 @Transactional 어노테이션 사용

```java
@Service
@Transactional
public class DashboardService {

    @Autowired
    private DashboardRepository dashboardRepository;

    @Autowired
    private WidgetRepository widgetRepository;

    @Transactional
    public Dashboard createDashboard(DashboardRequest request) {
        Dashboard dashboard = new Dashboard();
        dashboard.setName(request.getName());
        dashboard.setDescription(request.getDescription());
        Dashboard savedDashboard = dashboardRepository.save(dashboard);
        for (WidgetRequest widgetRequest : request.getWidgets()) {
            Widget widget = new Widget();
            widget.setDashboard(savedDashboard);
            widget.setType(widgetRequest.getType());
            widgetRepository.save(widget);
        }
        return savedDashboard;
    }

    @Transactional(readOnly = true)
    public List<Dashboard> getAllDashboards() {
        return dashboardRepository.findAll();
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void updateDashboardAudit(Long dashboardId, String action) {
        AuditLog auditLog = new AuditLog();
        auditLog.setDashboardId(dashboardId);
        auditLog.setAction(action);
        auditLog.setTimestamp(LocalDateTime.now());
        auditLogRepository.save(auditLog);
    }

    @Transactional(rollbackFor = {ValidationException.class, BusinessException.class})
    public void deleteDashboard(Long id) {
        Dashboard dashboard = dashboardRepository.findById(id)
            .orElseThrow(() -> new BusinessException(ErrorCode.DASHBOARD_NOT_FOUND));
        widgetRepository.deleteByDashboardId(id);
        dashboardRepository.delete(dashboard);
    }
}
```

---

# 6. 트랜잭션 전파 (Propagation) 옵션

## 6.1 주요 전파 옵션

```java
@Service
public class ComplexTransactionService {

    @Transactional(propagation = Propagation.REQUIRED)
    public void methodWithRequired() {}

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void methodWithRequiresNew() {}

    @Transactional(propagation = Propagation.SUPPORTS)
    public void methodWithSupports() {}

    @Transactional(propagation = Propagation.NOT_SUPPORTED)
    public void methodWithNotSupported() {}

    @Transactional(propagation = Propagation.MANDATORY)
    public void methodWithMandatory() {}
}
```

---

# 7. 트랜잭션 격리 수준 (Isolation Level)

## 7.1 격리 수준 설정

```java
@Service
public class IsolationLevelService {

    @Transactional(isolation = Isolation.READ_UNCOMMITTED)
    public void methodWithReadUncommitted() {}

    @Transactional(isolation = Isolation.READ_COMMITTED)
    public void methodWithReadCommitted() {}

    @Transactional(isolation = Isolation.REPEATABLE_READ)
    public void methodWithRepeatableRead() {}

    @Transactional(isolation = Isolation.SERIALIZABLE)
    public void methodWithSerializable() {}
}
```

---

# 8. 사용 예시

## 8.1 프로그래밍적 트랜잭션 사용

```java
@Service
@Slf4j
public class ComplexBusinessService {

    @Autowired
    private TransactionTemplateUtils transactionUtils;

    @Autowired
    private DashboardRepository dashboardRepository;

    @Autowired
    private AuditService auditService;

    public void complexBusinessOperation(Long dashboardId, String action) {
        transactionUtils.executeInTransaction(status -> {
            try {
                Dashboard dashboard = dashboardRepository.findById(dashboardId)
                    .orElseThrow(() -> new BusinessException(ErrorCode.DASHBOARD_NOT_FOUND));
                dashboard.setLastModified(LocalDateTime.now());
                dashboardRepository.save(dashboard);
                transactionUtils.executeInNewTransaction(newStatus -> {
                    auditService.logAction(dashboardId, action);
                    return null;
                });
                log.info("Complex business operation completed successfully");
                return null;
            } catch (Exception e) {
                log.error("Complex business operation failed: {}", e.getMessage());
                status.setRollbackOnly();
                throw e;
            }
        });
    }

    public List<Dashboard> getDashboardsWithReadOnly() {
        return transactionUtils.executeInReadOnlyTransaction(status -> {
            log.debug("Executing read-only transaction for dashboard retrieval");
            return dashboardRepository.findAll();
        });
    }
}
```

## 8.2 선언적 트랜잭션 사용

```java
@Service
@Transactional
public class UserService {

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private UserProfileRepository profileRepository;

    @Transactional
    public User createUser(UserRequest request) {
        User user = new User();
        user.setUsername(request.getUsername());
        user.setEmail(request.getEmail());
        User savedUser = userRepository.save(user);
        UserProfile profile = new UserProfile();
        profile.setUser(savedUser);
        profile.setFirstName(request.getFirstName());
        profile.setLastName(request.getLastName());
        profileRepository.save(profile);
        return savedUser;
    }

    @Transactional(readOnly = true)
    public User getUserById(Long id) {
        return userRepository.findById(id)
            .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_FOUND));
    }

    @Transactional(rollbackFor = {BusinessException.class})
    public void deleteUser(Long id) {
        User user = getUserById(id);
        profileRepository.deleteByUserId(id);
        userRepository.delete(user);
    }
}
```

---

# 9. 트랜잭션 모니터링

## 9.1 트랜잭션 상태 확인

```java
@Component
@Slf4j
public class TransactionMonitor {

    @Autowired
    private TransactionTemplateUtils transactionUtils;

    public void monitorTransaction() {
        if (transactionUtils.isTransactionActive()) {
            log.info("Transaction is active");
            if (transactionUtils.isReadOnly()) {
                log.info("Current transaction is read-only");
            } else {
                log.info("Current transaction allows writes");
            }
        } else {
            log.info("No active transaction");
        }
    }
}
```

---

# 10. 설정 파일 (application.yml)

## 10.1 트랜잭션 관련 설정

```yml
spring:
  datasource:
    hikari:
      pool-name: monitoringDB
      transaction-isolation: TRANSACTION_READ_COMMITTED
      maximum-pool-size: 30
      minimum-idle: 10
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000

  jpa:
    properties:
      hibernate:
        jdbc:
          batch_size: 5000
        order_inserts: true
        order_updates: true
        connection:
          provider_disables_autocommit: true

transaction:
  default-timeout: 30
  read-only-timeout: 10
  max-retries: 3
```

---

# 11. 장점

1. 데이터 일관성: ACID 속성 보장
2. 성능 최적화: 읽기 전용 트랜잭션으로 성능 향상
3. 유연성: 선언적/프로그래밍적 트랜잭션 모두 지원
4. 모니터링: 트랜잭션 상태 실시간 확인
5. 에러 처리: 자동 롤백 및 예외 처리

---

# 12. 주의사항

1. 긴 트랜잭션: 성능 저하 위험
2. 데드락: 트랜잭션 순서 주의
3. 메모리 사용: 상태 정보 저장 주의
4. 타임아웃: 설정 필요
5. 읽기 전용: 쓰기 방지

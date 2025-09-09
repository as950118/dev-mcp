# MNRP-BE-24 : AOP 설계

**페이지 ID**: 2107245489  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245489/MNRP-BE-24+AOP  
**최종 수정**: 2025-08-13T10:03:53.535Z  
**작성자**: 최두영  
**경로**: MNRP-BE-24 : AOP 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |
|  | 2025.07.24 | 워크플로우 다이어그램 |

none

# 1. 개요

공통 모듈에서 AOP를 활용하여 로깅, 성능 모니터링, 재시도 기능에 대한 기본 설계

이를 통해 비즈니스 로직과 횡단 관심사(Cross-Cutting Concerns)를 분리하여 코드의 재사용성과 유지보수성을 향상시켰습니다.

**AOP 기능 아키텍처**

mermaidgraph TB
subgraph "Client Layer"
A[Client Request]
end
subgraph "Application Layer"
B[Controller]
C[Service Layer]
D[Repository Layer]
end
subgraph "AOP Layer"
E[LogExecutionTimeAspect]
F[RetryAspect]
G[SecureMethodAspect]
end
subgraph "Common Module"
H[LogExecutionTime]
I[Retryable]
J[SecureMethod]
K[CommonAopConfig]
end
A --> B
B --> C
C --> D
C -.->|LogExecutionTime| E
C -.->|Retryable| F
C -.->|SecureMethod| G
E --> H
F --> I
G --> J
K --> E
K --> F
K --> G

**재시도 기능**

mermaidgraph TB
subgraph "Client Layer"
A[Client Request]
end
subgraph "Application Layer"
B[Controller]
C[Service Layer]
D[Repository Layer]
end
subgraph "AOP Layer"
E[LogExecutionTimeAspect]
F[RetryAspect]
G[SecureMethodAspect]
end
subgraph "Common Module"
H[LogExecutionTime]
I[Retryable]
J[SecureMethod]
K[CommonAopConfig]
end
A --> B
B --> C
C --> D
C -.->|LogExecutionTime| E
C -.->|Retryable| F
C -.->|SecureMethod| G
E --> H
F --> I
G --> J
K --> E
K --> F
K --> G

**로깅**

mermaidflowchart LR
A[메서드 호출] --> B{LogExecutionTime 어노테이션 확인}
B -->|있음| C[LogExecutionTimeAspect 실행]
B -->|없음| D[원본 메서드 실행]
C --> E[시작 시간 기록]
E --> F[원본 메서드 실행]
F --> G{실행 성공?}
G -->|성공| H[종료 시간 기록]
G -->|실패| I[종료 시간 기록]
H --> J[실행 시간 계산]
I --> K[실행 시간 계산]
J --> L[성공 로그 출력]
K --> M[실패 로그 출력]
L --> N[결과 반환]
M --> O[예외 던지기]
D --> P[정상 처리 완료]

---

# 2. 공통 모듈 구조 설계

```
common/common-core/src/main/java/com/okestro/common/
├── annotation/
│   ├── LogExecutionTime.java
│   ├── SecureMethod.java
│   └── Retryable.java
├── aop/
│   ├── LogExecutionTimeAspect.java
│   └── RetryAspect.java
└── config/
    └── CommonAopConfig.java
```

---

# 3. 구현 단계별 계획

## 3.1 어노테이션 설계

### 3.1.1 LogExecutionTime

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface LogExecutionTime {
    String value() default "";
}
```

- 실행 시간 측정용 어노테이션
- 로그 메시지를 커스터마이징할 수 있음

### 3.1.2 Retryable

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface Retryable {
    int maxAttempts() default 3;
    long delay() default 1000L;
    Class<? extends Throwable>[] value() default {};
}
```

- 실패 시 재시도 로직 제어
- 특정 예외 타입만 재시도 가능
- 재시도 간격 및 최대 횟수 지정 가능

### 3.1.3 SecureMethod

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface SecureMethod {
    String[] roles() default {};
    String permission() default "";
}
```

- 역할 또는 권한 기반으로 접근 제어 가능
- 현재는 게이트웨이에서 처리하고 있으나, 추후 어드민 페이지 등 어플리케이션 레벨에서 자체 권한 필요시 적용

---

## 3.2 AOP 구현체 설계

### 3.2.1 LogExecutionTimeAspect

```java
@Aspect
@Component
@Slf4j
public class LogExecutionTimeAspect {

    @Around("@annotation(logExecutionTime)")
    public Object logExecutionTime(ProceedingJoinPoint joinPoint, LogExecutionTime logExecutionTime) throws Throwable {
        long start = System.currentTimeMillis();
        String methodName = joinPoint.getSignature().getName();
        String className = joinPoint.getTarget().getClass().getSimpleName();

        try {
            Object result = joinPoint.proceed();
            long duration = System.currentTimeMillis() - start;

            String message = logExecutionTime.value().isEmpty()
                ? String.format("Method %s.%s executed in %dms", className, methodName, duration)
                : String.format("%s executed in %dms", logExecutionTime.value(), duration);

            log.info(message);
            return result;

        } catch (Throwable e) {
            long duration = System.currentTimeMillis() - start;
            log.error("Method {}.{} failed after {}ms: {}", className, methodName, duration, e.getMessage());
            throw e;
        }
    }
}
```

- 메서드 실행 시간 측정 및 로그 출력
- 실패한 경우에도 시간 로깅
- 로그 메시지 커스터마이징 가능

### 3.2.2 RetryAspect

```java
@Aspect
@Component
@Slf4j
public class RetryAspect {

    @Around("@annotation(retryable)")
    public Object retry(ProceedingJoinPoint joinPoint, Retryable retryable) throws Throwable {
        int maxAttempts = retryable.maxAttempts();
        long delay = retryable.delay();
        Class<? extends Throwable>[] retryOn = retryable.value();

        int attempts = 0;
        Throwable last = null;

        while (attempts < maxAttempts) {
            try {
                attempts++;
                log.debug("Attempt {} of {} for {}", attempts, maxAttempts, joinPoint.getSignature().getName());
                return joinPoint.proceed();
            } catch (Throwable e) {
                last = e;
                if (retryOn.length > 0 && !isRetryable(e, retryOn)) {
                    throw e;
                }

                if (attempts < maxAttempts) {
                    log.warn("Retrying {} due to {} (attempt {}/{})", joinPoint.getSignature().getName(),
                            e.getClass().getSimpleName(), attempts, maxAttempts);
                    Thread.sleep(delay);
                }
            }
        }

        log.error("All {} attempts failed for {}", maxAttempts, joinPoint.getSignature().getName());
        throw last;
    }

    private boolean isRetryable(Throwable e, Class<? extends Throwable>[] retryOn) {
        for (Class<? extends Throwable> cls : retryOn) {
            if (cls.isAssignableFrom(e.getClass())) return true;
        }
        return false;
    }
}
```

- 설정에 따른 재시도
- 특정 예외에만 재시도
- 재시도 시도별 로그 출력
- 마지막 예외 반환

---

## 3.3 AOP 설정

### 3.3.1 CommonAopConfig

```java
@Configuration
@EnableAspectJAutoProxy
@ComponentScan(basePackages = "com.okestro.common.aop")
public class CommonAopConfig {

    @Bean
    public LogExecutionTimeAspect logExecutionTimeAspect() {
        return new LogExecutionTimeAspect();
    }

    @Bean
    public RetryAspect retryAspect() {
        return new RetryAspect();
    }
}
```

- AOP 프록시 활성화
- AOP 클래스 등록

## 3.4 사용 예시

### 3.4.1 Gradle 의존성 추가

```java
dependencies {
    implementation(project(":common:common-core"))
}
```

### 3.4.2 설정 Import

```java
@SpringBootApplication
@Import(CommonModuleConfig.class)
public class MonitoringApplication {
    public static void main(String[] args) {
        SpringApplication.run(MonitoringApplication.class, args);
    }
}
```

### 3.4.3 서비스 클래스 적용 예시

```java
@Service
@Slf4j
public class DashboardService {

    @LogExecutionTime("대시보드 조회")
    public List<Dashboard> getDashboards() {
        return dashboardRepository.findAll();
    }

    @Retryable(maxAttempts = 3, delay = 1000L)
    public Dashboard createDashboard(DashboardRequest request) {
        return dashboardRepository.save(dashboard);
    }

    @SecureMethod(roles = {"ADMIN"})
    public void deleteDashboard(Long id) {
        dashboardRepository.deleteById(id);
    }
}
```

---

# 4. 로그 출력 예시

## 4.1 LogExecutionTime 로그
```
INFO - 대시보드 목록 조회 executed in 45ms
INFO - Method DashboardService.createDashboard executed in 23ms
```

## 4.2 RetryAspect 로그
```
DEBUG - Attempt 1 of 3 for method createDashboard
WARN - Attempt 1 failed: Connection timeout. Retrying...
DEBUG - Attempt 2 of 3 for method createDashboard
INFO - Method createDashboard executed successfully on attempt 2
```

# 5. 장점

- 코드 분리
- 재사용성
- 유지보수성
- 성능 모니터링
- 안정성

# 6. 주의사항

- 성능 영향
- 멱등성
- 로그 레벨
- 무한 루프 방지

# 7. 확장 가능성

- 캐싱 AOP
- 트랜잭션 AOP
- 보안 AOP
- 메트릭 AOP
- 분산 추적 AOP

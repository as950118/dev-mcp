# MNRP-BE-18 : 동시성 설계

**페이지 ID**: 2107245193  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245193/MNRP-BE-18  
**최종 수정**: 2025-08-13T10:02:39.008Z  
**작성자**: 최두영  
**경로**: MNRP-BE-18 : 동시성 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.16 | 초안 작성 |
|  | 2025.07.21 | 3.5Virtual Thread 구성 및 오픈소스 사용 명시  내용 추가 |
|  | 2025.07.22 | 3.5.1 구성 방향 (MVC 기반) 내용 추가 → Spring Boot 3.4.7 기준  Virtual Thread 기반 요청 처리 흐름도 추가 |
|  | 2025.08.01 | 3.8 공통 자원 접근 동시성 제어 규약 추가 |

none

# 1. 개요

현대 애플리케이션은 다수의 요청을 병렬로 처리할 수 있는 동시성(concurrency)을 요구합니다. 기존에는 OS 스레드를 직접 활용하거나 Thread Pool 기반의 모델이 일반적이었으나, 이는 리소스 소모가 크고 스레드 수에 제한이 있어 확장성에 한계를 보였습니다.

Java 21부터 공식 도입된 **Virtual Thread**는 이러한 문제를 해결하기 위한 새로운 경량 스레드 모델입니다. 이는 Java의 **Project Loom**에서 시작된 기능으로, 수십만 개의 동시 실행을 가능하게 하며 기존 동기 프로그래밍 모델을 그대로 유지하면서 성능과 확장성을 확보할 수 있게 합니다.

---

# 2. 목적

- Virtual Thread 기반의 동시성 설계를 이해하고, 기존 방식과의 차이점 비교
- Virtual Thread를 실제 애플리케이션 구조에 어떻게 적용할 수 있는지 실험 (PoC)
- 기존 Thread 기반 시스템과 비교하여 성능 및 구조적 이점을 평가
- 향후 시스템 설계에 있어 Virtual Thread의 도입 가능성 검토

---

# 3. 적용 방법

## 3.1 기존 방식 vs Virtual Thread

| 항목 | 기존 Thread | Virtual Thread |
| --- | --- | --- |
| 생성 비용 | 높음 (OS 리소스 사용) | 낮음 (JVM 내부 스케줄링) |
| 수용 가능 개수 | 수천 개 내외 | 수십만 개 |
| 블로킹 I/O 처리 | 별도 비동기 처리 필요 | 블로킹 코드 허용 (스케줄러가 자동 관리) |
| 디버깅 난이도 | 중간 | 낮음 (기존 디버깅 도구 활용 가능) |

## 3.2 적용 대상 예시

- HTTP 요청 처리 (예: REST API 서버)
- 대규모 작업 큐 처리 시스템
- 데이터 파이프라인 처리 (ex: file scan + transform + save)
- 서버 내 병렬 I/O 작업이 많은 서비스

## 3.3 기본 코드 예시

```java
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class VirtualThreadPoC {
    public static void main(String[] args) throws InterruptedException {
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < 1_000_000; i++) {
              executor.submit(() -> {
                try {
                    Thread.sleep(1000); // 블로킹 코드도 문제 없음
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
                System.out.println("Hello from " + Thread.currentThread());
                return null;
              });
            }
        }
    }
}

```
`Executors.newVirtualThreadPerTaskExecutor()` 사용으로 각 작업마다 Virtual Thread가 할당됨

## 3.4 실험 조건 및 측정 지표 (PoC 설계)

| 실험 항목 | 측정 지표 |
| --- | --- |
| Thread 수 증가에 따른 메모리 사용량 | JVM Heap 사용량, Native 메모리 |
| 응답 시간 | 평균 응답 시간, 최대 응답 시간 |
| 처리량 | TPS (Transactions Per Second) |
| 지연 시간(Latency) 변화 | 요청 수 증가에 따른 변화 분석 |

## 3.5 Virtual Thread 구성 및 오픈소스 사용 명시

### 3.5.1 구성 방향 (MVC 기반)

- Spring Boot 3.4.7은 JDK 21 기반의 Virtual Thread를 공식 지원하며, `spring.threads.virtual.enabled=true` 설정만으로 Servlet 컨테이너(Tomcat 등)에 Virtual Thread를 적용할 수 있습니다. 별도의 커스터마이징 없이도 MVC 전반에서 Virtual Thread 기반 병렬 처리가 가능하며, WebSocket, Prometheus, Micrometer 등도 해당 구조와 호환됩니다.
- Virtual Thread는 Spring 기반 MVC 아키텍처에서 Controller, Service, Repository 각 계층에서 **명시적인 설정 없이 사용 가능**해야 합니다.
- Java 21 이상 + Spring Boot 3.4 이상 환경에서는 Virtual Thread를 `Executor` Bean 등록만으로 통합 구성할 수 있습니다.
- 이를 통해 기존 구조를 변경하지 않고도 고병렬성 환경을 구축할 수 있습니다.

### 3.5.2 우리 시스템의 Virtual Thread 구성 방식

- 프로젝트에서는 Spring의 의존성 주입(Bean 등록)을 통해 `Executors.newVirtualThreadPerTaskExecutor()`를 등록
- `@Async`, `@Scheduled`, Web 비동기 Task 등에 적용 가능
- 별도 스레드풀 구성 없이 요청마다 Virtual Thread 할당 가능

```java
@Configuration
public class ThreadConfig {
    @Bean
    public Executor taskExecutor() {
        return Executors.newVirtualThreadPerTaskExecutor();
    }
}

```

#### 3.5.3 오픈소스 명시

본 구성은 다음 오픈소스를 기반으로 하고 있습니다:

- **Java Virtual Thread (JEP 444)** – <https://openjdk.org/jeps/444>
- **Project Loom (OpenJDK)** – <https://openjdk.org/projects/loom/>
- **Spring Framework / Spring Boot** – <https://spring.io/projects/spring-boot>

해당 기술 스택은 모두 Apache License 또는 GPL 기반의 오픈소스로, 본 문서에서 제시하는 구성 예시 및 코드는 이에 기반하고 있습니다.

## 3.6 Spring MVC 기반 PoC 구성 및 적용 포인트

이번 PoC는 Spring MVC와 Tomcat 기반 애플리케이션에 Virtual Thread를 적용하여
기존 동기적 처리 방식 대비 **확장성과 응답 성능의 개선 효과**를 검증하는 것을 목표로 합니다.

#### [1] 시스템 구성

- **서버단 (Tomcat)**:
  Tomcat의 `ProtocolHandler`에 Virtual Thread 기반 Executor를 설정

```java
@Bean
WebServerFactoryCustomizer<TomcatServletWebServerFactory> virtualThreadTomcat() {
    return factory -> factory.addConnectorCustomizers(connector -> {
        connector.getProtocolHandler()
                 .setExecutor(Executors.newVirtualThreadPerTaskExecutor());
    });
}
```

- **애플리케이션단 (Spring MVC Controller)**:
  블로킹 처리가 포함된 HTTP API를 구현하고, 이를 동시 요청으로 테스트하여 Virtual Thread가 병렬성을 어떻게 처리하는지 분석

```java
@RestController
public class TestController {
    @GetMapping("/simulate")
    public String simulate() throws InterruptedException {
        System.out.println("Executing in: " + Thread.currentThread());
        Thread.sleep(2000); // 블로킹 작업
        return "done";
    }
}
```

#### [2] 검증 포인트

- 동시에 수십~수백 개 요청이 들어올 때 응답 시간 변화
- 실제 처리되는 Thread 개수와 종류 (Platform vs Virtual)
- Virtual Thread가 블로킹 작업을 감싸도 성능 저하 없이 실행되는지 여부
- 비 Virtual Thread 기반 처리와 비교하여 TPS, Latency 차이 확인

#### [3] 실험 시나리오

| 시나리오 | 내용 |
| --- | --- |
| 기본 | Tomcat 기본 설정 + Thread.sleep 포함된 컨트롤러 |
| Virtual | Virtual Thread Executor 적용 후 동일 API 요청 |
| 비교 항목 | 응답 시간, JVM 메모리 사용량, 처리 가능 요청 수, GC 영향 등 |

## 3.7 JMeter 기반 테스트 시나리오

### 목적

Virtual Thread 적용 전후의 성능 차이를 비교하기 위해 동일한 부하 조건에서 HTTP API 요청을 반복 수행하고,
**TPS, 응답 시간, 오류율, 스레드 사용량** 등을 측정합니다.

### 실험 환경

| 항목 | 설정 |
| --- | --- |
| **서버** | Spring Boot + Tomcat |
| **API 엔드포인트** | `/simulate` (Thread.sleep 등 블로킹 포함) |
| **테스트 툴** | Apache JMeter 5.5 이상 |
| **성능 지표 측정 도구** | JMeter + VisualVM 또는 JDK Flight Recorder |
| **Thread 종류 구분** | `Thread.currentThread().isVirtual()`로 로그 기록 가능 |

### 테스트 시나리오 구성 (JMeter Test Plan)

1. **Thread Group 설정**

   - Number of Threads (users): `50 ~ 500`
   - Ramp-Up Period: `10초`
   - Loop Count: `1` 또는 `Forever` + 일정 시간 제한
   - Scheduler 사용: Yes (Duration: 60초)
2. **HTTP Request Sampler**

   - Method: `GET`
   - URL: `http://localhost:8080/simulate`
   - Parameters: 없음
   - Timeout: `3000ms` 이상 (Thread.sleep 고려)
3. **Listener 설정**

   - Summary Report
   - Aggregate Report
   - Response Time Graph
   - View Results Tree (초기 디버깅용)
   - Backend Listener (InfluxDB + Grafana 사용 시)
4. **측정 지표**

   - Average, Min, Max Response Time
   - Throughput (requests/sec)
   - Error %
   - Active Threads

### 시나리오 구성 예시 비교표

| 실험명 | 서버 설정 | 요청 수 | 기대 결과 |
| --- | --- | --- | --- |
| 실험 A | 기본 Tomcat (Platform Thread) | 100 | 병렬성 제한, TPS 낮고 latency 증가 |
| 실험 B | Tomcat + Virtual Thread Executor | 100 | 블로킹에도 높은 처리량 유지, latency 감소 |

### 분석 포인트

- TPS 향상 여부
- 평균 응답시간 변화
- GC 발생량 비교 (optional)
- 요청 실패율 변화
- 실제 실행된 스레드 수 (VisualVM으로 virtual vs platform 확인)

### **Virtual Thread 기반 요청 처리 흐름도**

[클라이언트 요청]
 ↓
[Controller] ← Virtual Thread 생성 (자동)
 ↓
[Service] ← 기존 로직 변경 없이 실행
 ↓
[Repository] ← JDBC 포함 블로킹 가능
 ↓
[응답 반환] ← 동일 Virtual Thread에서 처리 완료

## 추가 팁: `isVirtual()` 로그로 실행 확인

컨트롤러 내부에 아래 코드 삽입 시 JMeter 테스트 중 실제 Virtual Thread 사용 여부 확인 가능:

```java
System.out.println("Thread: " + Thread.currentThread().toString());
System.out.println("isVirtual: " + Thread.currentThread().isVirtual());
```

## 3.8 공통 자원 접근 동시성 제어 규약

서버 동시 처리 능력뿐만 아니라 **사용자가 동일 자원(데이터/레코드/파일 등)에 접근할 때 발생할 수 있는 Race Condition을 방지하기 위해 공통 규약을 정의**합니다.

#### (1) 적용 범위

- DB 레코드 및 트랜잭션 단위 자원
- 캐시/분산환경(Global Resource)
- 이벤트성 작업(큐 기반 처리)

#### (2) 기본 규약

1. **DB 접근 시 (JPA/Hibernate 기반)**

- 기본: \*\*낙관적 락(Optimistic Lock)\*\*을 우선 적용

```java
@Version 
private Long version;
```

- 동일 트랜잭션 내 병행 업데이트 실패 시 재시도 정책 적용
- 비즈니스 로직상 반드시 필요할 경우 비관적 락(Pessimistic Lock) 사용
```java
entityManager.lock(entity, LockModeType.PESSIMISTIC\_WRITE);
```

2. **분산 환경(Global Resource)**

- Redis 기반 글로벌 락 사용

  - `SETNX` 명령 기반으로 일정 TTL을 두고 잠금
  - Redisson 등 라이브러리 사용 권장

```java
RLock lock = redissonClient.getLock("resourceLock");
lock.tryLock(5, 30, TimeUnit.SECONDS);
```

3. **이벤트 큐 기반 처리 (비동기 작업)**

- 다수 요청이 동일 자원을 변경할 가능성이 높을 경우
- Kafka, RabbitMQ, SQS 등 메시지 큐로 직렬화 처리

#### (3) 선택 기준

- **낙관적 락:** 충돌 빈도가 낮고 성능 중시 시
- **비관적 락:** 충돌 가능성이 높고 정확성 중시 시
- **글로벌 락:** 멀티 인스턴스 환경에서 분산 자원 보호 필요 시
- **큐:** 순차 처리 보장이 필요한 경우

#### (4) 예시 아키텍처
```
[요청]
↓
[Lock 획득(Redis)] → 실패 시 대기 또는 오류
↓
[DB 낙관적 락 업데이트]
↓
[후처리 큐 전송(Kafka)]
↓
[응답 반환]
```

## 3. 기대 효과

- 자원 경합 상황에서 데이터 무결성 보장
- 서비스 단위 공통 패턴 확립으로 개발자 간 불필요한 중복 방지
- Virtual Thread와 같은 병렬 처리 구조에서도 안전한 데이터 일관성 확보

---

# 4. 기대 효과

- **현실적인 HTTP 블로킹 상황에서의 테스트 결과 확보**:
  실서비스에서 흔히 발생하는 DB 조회, 외부 API 호출, 파일 I/O 등 블로킹 처리 상황에서도 Virtual Thread가 유효하게 동작함을 실증할 수 있음.
- **비동기 프레임워크 도입 없이 확장성 확보**:
  WebFlux 등으로 전체 마이그레이션하지 않아도 Spring MVC 환경 내에서 병렬성 개선 가능
- **현행 코드 유지하면서 성능 개선**:
  구조 변경 없이 Virtual Thread만 적용해도 개선 효과를 관측할 수 있다는 점에서, 실용적 도입 가능성 검토에 용이함

---

# 5. 향후 계획

- 비동기 API와 Virtual Thread의 성능 비교 실험
- 실제 비즈니스 시나리오에 적용 후 병목 구간 및 리소스 사용량 분석
- Virtual Thread와 Structured Concurrency 도입 검토

---

# 6. **한계점/유의사항**

- Virtual Thread가 모든 상황에서 무조건 기존 Thread를 대체하는 것은 아님
  (예: 네이티브 코드, 외부 라이브러리, 특정 모니터링 도구와의 호환성 등)

---

# 7. 참고자료

- [Project Loom – OpenJDK](https://openjdk.org/projects/loom/)
- [Java Virtual Threads 공식 문서](https://docs.oracle.com/en/java/)
- [JEP 444: Virtual Threads](https://openjdk.org/jeps/444)
- [The Problem with Threads – Goetz](https://www.infoq.com/articles/virtual-threads-java/)

---

# MNRP-BE-6 : Logging & Transaction Policy

**페이지 ID**: 2107244693  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244693/MNRP-BE-6+Logging+Transaction+Policy  
**최종 수정**: 2025-08-13T09:39:12.098Z  
**작성자**: 최두영  
**경로**: MNRP-BE-6 : Logging & Transaction Policy

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.08 | 초안 작성 |
|  | 2025.07.09 | 로그 보관 정책 추가 |
|  | 2025.07.14 | Trace 설정 정책 추가 |

---

none

---

# 1. 문서 목적 및 적용 범위

**이 문서는 Spring Boot Application에서 개발실 전체의 일관된 로깅 정책과 트랜잭션 관리 방식을 정의하여 시스템의 가시성, 추적성, 데이터 무결성을 보장하는 것을 목적으로 합니다.**

---

# 2. Logging 표준 정책

## 1) 로그 유형 정의

### 일반 로그(General Log)

- **목적**: 개발자가 서버 상황, 예외 상황을 확인하기 위한 기록
- **적용 대상**: 애플리케이션 로직 실행, 에러 처리, 성능 모니터링
- **포맷**: `[time][level][trace][actor][thread][message]`
```
2025-02-14 11:26:44.657 ERROR [trace:1a2b3c4d5e6f7890,parent:2as231wdq234124] [user:admin] [thread:http-nio-8080-exec-1] 데이터베이스 연결 실패: Connection timeout
```


### 로그 포멧 요소 정의

| **키워드** | **설명** | **예시** |
| --- | --- | --- |
| **time** | 로그 발생 시각 (ISO 8601 형식) | 2025-02-14 11:26:44.657 |
| **level** | 로그 레벨 (TRACE, DEBUG, INFO, WARN, ERROR) | INFO |
| **trace**  **(dev 전용)** | 분산 추적 정보 Trace ID(traceId, parentId ) - API Gateway에서 x-datadog-trace-id, x-datadog-parent-id 헤더 설정  - 애플리케이션 간 전파를 통한 End-to-End 추적 가능 | [trace:1a2b3c4d5e6f7890,parent:2as231wdq234124] |
| **actor** | 작업 수행 사용자 또는 시스템 | user:admin, user:system |
| **thread** | 스레드 정보 | http-nio-8080-exec-1 |
| **message** | 상세 메시지 | 사용자 계정 생성 완료 |

## 2). 로그 레벨 정책

### 로그 레벨 사용 기준

| **레벨** | **사용 기준** | **예시** |
| --- | --- | --- |
| **TRACE** | 세밀한 디버깅 정보 (개발 환경에서만 사용) | 메서드 진입/종료, 변수 값 출력 |
| **DEBUG** | 일반적인 디버깅 정보 | 조건문 분기, 중간 연산 결과 |
| **INFO** | 일반적인 정보성 메시지 | 서비스 시작/종료, 주요 업무 흐름 |
| **WARN** | 경고 메시지 (시스템 동작에 영향 없음) | 설정 값 기본값 사용, 리소스 임계치 근접 |
| **ERROR** | 오류 메시지 (시스템 동작에 영향 있음) | 예외 발생, 외부 시스템 연결 실패 |

### 환경 별 로그 레벨 설정

| **환경** | **로그 레벨** | **비고** |
| --- | --- | --- |
| **개발 (dev)** | DEBUG | 모든 디버깅 정보 활성화 |
| **테스트 (tst)** | INFO | 주요 흐름 및 오류 확인 |
| **운영 (prd)** | INFO | 업무 주요 흐름 및 오류 확인 |

## 3). 로깅 규칙 및 정책

### 필수 로깅 위치

- **예외 발생 지점**: 모든 Exception 발생 시 `ERROR` 레벨 로그 작성
- **비즈니스 로직 주요 분기점**: 중요 의사결정 지점

### 로그 작성 가이드 라인

- **구체적이고 명확한 메시지 작성**: 문제 상황 분석에 도움이 되는 정보 포함

  - **예시: OOO 작업을 진행하는 도중 OOO 문제가 발생하였다.**
- **개인정보 보호**: 민감한 정보 (비밀번호, 토큰 등) 로그 출력 금지
- **일관된 메시지 형식**: 사전 제품으로 정의된 일관된 메시지 형식 사용
- **적절한 로그 레벨 선택**: 상황에 맞는 적절한 로그 레벨 사용

### 패키지 별 로그 분리

- **Logback 설정**: 패키지 기반 로그 파일 분리
- **팀별 로그 분리**: 각 팀의 도메인별 로그 파일 분리

### 로그 보관 정책(보관 기간 및 압축 관련 논의 필요)

**일반 로그**

| **환경** | **보관 기간** | **보관 용량** | **압축 여부** | **백업 위치** |
| --- | --- | --- | --- | --- |
| **dev** | 7일 | 100MB X 5 (500M) | 압축 | 남품 사업에 대한 인프라 정책에 따라감 |
| **tst** | 14일 | 100MB X 10 (1G) | 압축 | 남품 사업에 대한 인프라 정책에 따라감 |
| **prd** | 30일 | 100MB X 15 (1.5G) | 압축 | 남품 사업에 대한 인프라 정책에 따라감 |

**감사로그 및 사용자 접속 로그는 별도의 정책을 따른다.**

<https://www.law.go.kr/admRulLsInfoP.do?chrClsCd=010202&admRulSeq=2100000229672#AJAX>

| **환경** | **보관 기간** | **삭제 정책** | **비고** |
| --- | --- | --- | --- |
| **접속로그** | 1년 | 운영 DBA가 데이터를 삭제 |  |
| **감사로그** | 1년 | 운영 DBA가 데이터를 삭제 |  |

---

# 3. 트랜잭션

## 1). 관리 방식

### 선언적 트랜잭션 관리(Declarative Transaction Management)

- **정의**: 어노테이션(`@Transactional`)을 이용한 트랜잭션 관리
- **구현 방식**: AOP를 통한 트랜잭션 적용

```java
@Transactional
public void transferMoney(Account from, Account to, BigDecimal amount) {
    from.debit(amount);
    to.credit(amount);
}
```

## 2). 트랜잭션 관리 정책

현재 시스템의 다음 특성을 고려하여 **선언적 트랜잭션 관리를 이용**합니다:

1. **단일 애플리케이션 배포**: 하나의 애플리케이션에서 트랜잭션 관리가 가능
2. **팀 협업 환경**: 다양한 팀이 참여하는 환경에서 일관된 트랜잭션 관리 필요
3. **개발 생산성**: 러닝 커브가 낮아 팀 전체 적용 용이
4. **유지보수성**: 코드 가독성과 유지보수성 향상

### **적용 방안**

1. **기본 설정**: 모든 서비스 레이어에 @Transactional 적용
2. **읽기 전용 트랜잭션**: 조회 메서드에 @Transactional(readOnly = true) 적용
3. **예외 처리**: 적절한 rollbackFor 설정으로 예외 상황 처리
4. **성능 최적화**: 필요한 경우 트랜잭션 전파 옵션 조정

**주의.**

무분별한 선언적 트랜잭션은 DeadLock을 유발하기 때문에 비즈니스 로직에 대한 프로세스를 이해하고 적절하게 사용하셔야 합니다.

### 가이드 라인

```java
@Transactional
public class UserService {
    
    @Transactional(readOnly = true)
    public User getUserById(Long id) {
        return userRepository.findById(id);
    }
    
    @Transactional(rollbackFor = {Exception.class})
    public void createUser(User user) {
        userRepository.save(user);
    }
}
```

### 원칙

- **체크 예외**: 기본적으로 롤백하지 않음 (필요시 rollbackFor 설정)

```java
@Service
public class UserService {
    
    // 잘못된 예시 - IOException 발생 시 롤백되지 않음
    @Transactional
    public void createUserWithFile(User user, MultipartFile file) throws IOException {
        userRepository.save(user);
        fileService.uploadFile(file); // IOException 발생 가능
        // IOException 발생 시 user는 저장된 채로 남음
    }
    
    // 올바른 예시 - rollbackFor 설정으로 체크 예외도 롤백
    @Transactional(rollbackFor = {IOException.class, SQLException.class})
    public void createUserWithFileCorrect(User user, MultipartFile file) throws IOException {
        userRepository.save(user);
        fileService.uploadFile(file);
        // IOException 발생 시 전체 트랜잭션 롤백
    }
    
    // 모든 예외에 대해 롤백
    @Transactional(rollbackFor = Exception.class)
    public void createUserSafely(User user) throws Exception {
        userRepository.save(user);
        externalApiService.notifyUser(user); // 체크 예외 발생 가능
    }
}
```

- **런타임 예외**: 자동으로 롤백됨

```java
@Service
public class OrderService {
    
    // 기본 동작 - 런타임 예외 시 자동 롤백
    @Transactional
    public void processOrder(Order order) {
        orderRepository.save(order);
        
        if (order.getAmount() < 0) {
            throw new IllegalArgumentException("주문 금액은 0보다 커야 합니다");
            // 자동으로 롤백됨
        }
        
        paymentService.processPayment(order); // RuntimeException 발생 시 롤백
    }
    
    // 특정 런타임 예외는 롤백하지 않음
    @Transactional(noRollbackFor = {IllegalArgumentException.class})
    public void processOrderWithValidation(Order order) {
        orderRepository.save(order);
        
        if (order.getAmount() < 0) {
            throw new IllegalArgumentException("검증 실패");
            // 이 예외는 롤백되지 않음 (주문은 저장됨)
        }
    }
}
```

- **사용자 정의 예외**: 적절한 롤백 정책 설정

```java
// 비즈니스 예외 정의
public class BusinessException extends Exception {
    public BusinessException(String message) {
        super(message);
    }
}

public class CriticalBusinessException extends RuntimeException {
    public CriticalBusinessException(String message) {
        super(message);
    }
}

@Service
public class BusinessService {
    
    // 사용자 정의 체크 예외 - rollbackFor 필요
    @Transactional(rollbackFor = {BusinessException.class})
    public void processBusinessLogic(BusinessData data) throws BusinessException {
        dataRepository.save(data);
        
        if (!validateBusinessRule(data)) {
            throw new BusinessException("비즈니스 규칙 위반");
            // rollbackFor 설정으로 롤백됨
        }
    }
    
    // 사용자 정의 런타임 예외 - 자동 롤백
    @Transactional
    public void processCriticalLogic(CriticalData data) {
        dataRepository.save(data);
        
        if (data.isCritical()) {
            throw new CriticalBusinessException("중요한 비즈니스 오류");
            // RuntimeException 상속으로 자동 롤백
        }
    }
}
```

### 트랜잭션 예외 처리 체크리스트

- 체크 예외 발생 가능성 확인 → `rollbackFor` 설정
- 비즈니스 로직상 롤백이 불필요한 예외 → `noRollbackFor`설정
- 읽기 전용 작업 → `readOnly= true`설정
- 긴 작업 예상 → `timeout`설정 고려
- 중첩 트랜잭션 필요성 → `propagation` 설정 검토

# MNRP-BE-5 : 에러 처리 표준 정책

**페이지 ID**: 2107244674  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244674/MNRP-BE-5  
**최종 수정**: 2025-08-13T09:39:11.849Z  
**작성자**: 최두영  
**경로**: MNRP-BE-5 : 에러 처리 표준 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.08 | 초안 작성 |
|  | 2025.07.15 | 모든 HTTP는 200으로 처리  숫자 6자리로 변경 |
|  | 2025.07.31 | 메세지 예시 변경  비즈니스 에러 코드 예시 변경 |
|  | 2025.08.05 | 서비스 종류 구분  기본세트  관리방안 |

none

# 1. 개요

본 가이드는 전사 공통 에러 처리 표준을 정의하여 일관성 있고 예측 가능한 에러 응답을 제공하기 위한 정책입니다.

HTTP 응답 코드와 비즈니스 에러 코드를 체계적으로 활용하여 클라이언트가 적절한 에러 처리를 할 수 있도록 합니다.

---

# 2. 에러 처리 원칙

## **2.1. 일관성 (Consistency)**

- 모든 API에서 동일한 에러 응답 구조 사용
- 예측 가능한 에러 처리 패턴 제공

## **2.2. 명확성 (Clarity)**

- 명확하고 이해하기 쉬운 에러 메시지
- 문제 해결을 위한 충분한 정보 제공

## **2.3. 보안성 (Security)**

- 민감한 정보 노출 방지
- 적절한 수준의 에러 정보 제공

## **2.4. 추적 가능성 (Traceability)**

- 에러 발생 원인 추적 가능
- 디버깅을 위한 충분한 로그 정보

---

# 3. HTTP 응답 코드 활용 정책

표준코드를 따르며, 정책적으로 정상적으로 처리된 작업에 대해서는 Internal ServerError(500)를 사용하지 않습니다.

예를 들면, 조회가 성공적으로 됐으나, 데이터가 없는 경우에는 정상응답(200)을 제공해야 합니다.

또한, No Content(204, 404)에 대해서는, 미들웨어 레벨에서 body를 삭제하는 경우가 있어서, 가능한 정상(200)으로 사용합니다.

## **3.1. 2xx - 성공 (Success)**

| 코드 | 의미 | 사용 시나리오 | 비즈니스 코드 예시 |
| --- | --- | --- | --- |
| 200 | OK | 조회, 수정, 삭제 성공 | `CSL-CIS-SUCCESS-000200` |
| 201 | Created | 리소스 생성 성공 | `CSL-CIS-SUCCESS-000201` |
| 203 | Accepted | 비동기 처리 요청 수락 | `CSL-CIS-SUCCESS-000203` |
| 200 | No Content | 성공했지만 응답 본문 없음 | `CSL-CIS-SUCCESS-000204` |

## **3.2. 4xx - 클라이언트 에러 (Client Error)**

| 코드 | 의미 | 사용 시나리오 | 비즈니스 코드 예시 |
| --- | --- | --- | --- |
| 400 | Bad Request | 잘못된 요청 형식 | `CSL-CIS-ERR-000400` |
| 401 | Unauthorized | 인증 실패 | `CSL-CIS-ERR-000401` |
| 403 | Forbidden | 권한 부족 | `CSL-CIS-ERR-000403` |
| 400 | Not Found | 리소스 없음 | `CSL-CIS-ERR-000404` |
| 409 | Conflict | 리소스 충돌 | `CSL-CIS-ERR-000409` |
| 422 | Unprocessable Entity | 검증 실패 | `CSL-CIS-ERR-000422` |

## **3.3. 5xx - 서버 에러 (Server Error)**

| 코드 | 의미 | 사용 시나리오 | 비즈니스 코드 예시 |
| --- | --- | --- | --- |
| 500 | Internal Server Error | 서버 내부 오류 | `CSL-CIS-ERR-000500` |
| 502 | Bad Gateway | 외부 서비스 오류 | `CSL-CIS-ERR-000502` |
| 503 | Service Unavailable | 서비스 일시적 사용 불가 | `CSL-CIS-ERR-000503` |

---

# 4. 비즈니스 에러 코드 체계

**[서비스 종류]-[서비스명]-[성공여부]-[순번]**

## 4.1. 서비스 종 구분

- 콘솔 : CSL
- 시스템 : SYS

## **4.1. 에러 코드 구조**

**[서비스 종류]-[서비스명]-ERR-[순번]**

예: CSL-CIS-ERR-000001, CSL-MSTR-ERR-000001, CSL-AUTH-ERR-000001

## **4.2. 성공 코드 구조**

**[서비스 종류]**-**[서비스명]-SUCCESS-[순번]**

예: CSL-CIS-SUCCESS-000001, CSL-MSTR-SUCCESS-000001, CSL-AUTH-SUCCESS-000001

## **4.3. 코드 분류 체계 기본 세트**

| 구분 | 에러 코드 | 메시지 |
| --- | --- | --- |
| 공통 에러 | CSL-CIS-ERR-000001 | 내부 서버 오류가 발생했습니다. |
| 공통 에러 | CSL-CIS-ERR-000002 | 잘못된 입력값입니다. |
| 공통 에러 | CSL-CIS-ERR-000003 | 허용되지 않은 메서드입니다. |
| 공통 에러 | CSL-CIS-ERR-000004 | 요청한 리소스를 찾을 수 없습니다. |
| 공통 에러 | CSL-CIS-ERR-000005 | 잘못된 타입의 값입니다. |
| 공통 에러 | CSL-CIS-ERR-000006 | 접근이 거부되었습니다. |
| 사용자 에러 | CSL-CIS-ERR-003001 | 사용자를 찾을 수 없습니다. |
| 사용자 에러 | CSL-CIS-ERR-003002 | 사용자 생성에 실패했습니다. |
| 사용자 에러 | CSL-CIS-ERR-003003 | 사용자 수정에 실패했습니다. |
| 사용자 에러 | CSL-CIS-ERR-003004 | 사용자 삭제에 실패했습니다. |
| 사용자 에러 | CSL-CIS-ERR-003005 | 이미 존재하는 사용자입니다. |
| 검증 에러 | CSL-CIS-ERR-004001 | 입력값 검증에 실패했습니다. |
| 검증 에러 | CSL-CIS-ERR-004002 | 필드 검증에 실패했습니다. |
| 검증 에러 | CSL-CIS-ERR-004003 | 필수 필드가 누락되었습니다. |
| 검증 에러 | CSL-CIS-ERR-004004 | 잘못된 형식입니다. |
| 검증 에러 | CSL-CIS-ERR-004005 | 잘못된 이메일 형식입니다. |
| 검증 에러 | CSL-CIS-ERR-004006 | 잘못된 전화번호 형식입니다. |
| 검증 에러 | CSL-CIS-ERR-004007 | 비밀번호가 너무 짧습니다. |
| 검증 에러 | CSL-CIS-ERR-004008 | 비밀번호가 너무 약합니다. |
| 기술적 에러 | CSL-CIS-ERR-005001 | 데이터베이스 연결에 실패했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005002 | 데이터베이스 쿼리 실행에 실패했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005003 | 데이터베이스 제약 조건 위반이 발생했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005004 | 외부 API 호출에 실패했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005005 | 외부 API 호출 타임아웃이 발생했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005006 | 네트워크 타임아웃이 발생했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005007 | 파일 업로드에 실패했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005008 | 파일 다운로드에 실패했습니다. |
| 기술적 에러 | CSL-CIS-ERR-005009 | 요청한 파일을 찾을 수 없습니다. |
| 보안 에러 | CSL-CIS-ERR-006001 | 인증이 필요합니다. |
| 보안 에러 | CSL-CIS-ERR-006002 | 접근 권한이 없습니다. |
| 보안 에러 | CSL-CIS-ERR-006003 | 인증에 실패했습니다. |
| 보안 에러 | CSL-CIS-ERR-006004 | 권한이 없습니다. |
| 보안 에러 | CSL-CIS-ERR-006005 | 토큰이 만료되었습니다. |
| 보안 에러 | CSL-CIS-ERR-006006 | 유효하지 않은 토큰입니다. |
| 보안 에러 | CSL-CIS-ERR-006007 | 잘못된 인증 정보입니다. |
| 보안 에러 | CSL-CIS-ERR-006008 | 계정이 잠겨있습니다. |
| 리소스 에러 | CSL-CIS-ERR-007001 | 요청한 리소스를 찾을 수 없습니다. |
| 리소스 에러 | CSL-CIS-ERR-007002 | 해당하는 리소스 그룹이 존재하지 않습니다. |
| 리소스 에러 | CSL-CIS-ERR-007003 | 리소스 조회 중 문제가 발생했습니다. |
| 리소스 에러 | CSL-CIS-ERR-007004 | 이미 존재하는 리소스입니다. |
| 리소스 에러 | CSL-CIS-ERR-007005 | 리소스 생성에 실패했습니다. |
| 리소스 에러 | CSL-CIS-ERR-007006 | 리소스 수정에 실패했습니다. |
| 리소스 에러 | CSL-CIS-ERR-007007 | 리소스 삭제에 실패했습니다. |
| 외부 서비스 에러 | CSL-CIS-ERR-009001 | 외부 서비스를 사용할 수 없습니다. |
| 외부 서비스 에러 | CSL-CIS-ERR-009002 | 외부 서비스 응답 시간 초과 |
| 외부 서비스 에러 | CSL-CIS-ERR-009003 | 외부 서비스 오류가 발생했습니다. |
| 시스템 에러 | CSL-CIS-ERR-010001 | 시스템 점검 중입니다. |
| 시스템 에러 | CSL-CIS-ERR-010002 | 서비스를 사용할 수 없습니다. |
| 시스템 에러 | CSL-CIS-ERR-010003 | 요청 한도를 초과했습니다. |
| 시스템 에러 | CSL-CIS-ERR-010004 | 설정 오류가 발생했습니다. |
| 트랜잭션 에러 | CSL-CIS-ERR-011001 | 트랜잭션 처리 중 오류가 발생했습니다. |
| 트랜잭션 에러 | CSL-CIS-ERR-011002 | 트랜잭션 타임아웃이 발생했습니다. |
| 트랜잭션 에러 | CSL-CIS-ERR-011003 | 트랜잭션이 롤백되었습니다. |
| 캐시 에러 | CSL-CIS-ERR-012001 | 캐시 처리 중 오류가 발생했습니다. |
| 캐시 에러 | CSL-CIS-ERR-012002 | 캐시에서 데이터를 찾을 수 없습니다. |
| 태그 에러 | CSL-CIS-ERR-015001 | 해당하는 태그가 존재하지 않습니다. |
| 태그 에러 | CSL-CIS-ERR-015002 | 태그 생성에 실패했습니다. |
| 태그 에러 | CSL-CIS-ERR-015003 | 태그 수정에 실패했습니다. |
| 태그 에러 | CSL-CIS-ERR-015004 | 태그 삭제에 실패했습니다. |

## **4.4. 코드 관리 방안**

MNRP-BE-35 공통 코드 설계에 기반하여, 담당자를 통해 공통 DB에서 관리하고 관리 대장을 통해 문서화 합니다.

MNRP-BE-35 : 공통 코드 설계

---

# 5. 에러 처리 표준

## **5.1. 에러 응답 구조**

```json
{
  "success": false,
  "statusCode": "CSL-CIS-ERR-000011",
  "message": "잘못된 요청입니다.",
  "data": null,
  "timestamp": 1704067200000,
  "requestPath": "/api/v1/users"
}
```

## **5.2. 에러 레벨 분류**

### **5.2.1. Critical (치명적)**

- 시스템 장애, 데이터 손실 위험
- 즉시 알림 및 대응 필요

### **5.2.2. Error (에러)**

- 비즈니스 로직 실패
- 사용자 조치 필요

### **5.2.3. Warning (경고)**

- 성능 저하, 리소스 부족
- 모니터링 필요

## **5.3. 에러 메시지 작성 가이드**

### **5.3.1. 좋은 예시**

```json
// 명확하고 구체적
"사용자 ID 123을 찾을 수 없습니다."

// 해결 방법 제시
"이메일 형식이 올바르지 않습니다. example@domain.com 형식으로 입력해주세요."

// 비즈니스 컨텍스트 포함
"재고가 부족합니다."
```

#### **5.3.2. 피해야 할 예시**

```json
// 너무 일반적
"Error occurred"

// 기술적 세부사항 노출
"SQLException: Table 'users' doesn't exist"

// 사용자에게 도움이 되지 않음
"Invalid input"
```

---

# 참고 내용

# 6. 애플리케이션 에러 처리 표준

## **6.1. 전역 예외 처리 (Global Exception Handler)**

```java
@RestControllerAdvice
public class GlobalExceptionCatcher {

    // 비즈니스 예외 처리
    @ExceptionHandler(CustomException.class)
    public ResponseEntity<StandardResponse<Void>> handleCustomException(
            CustomException e, HttpServletRequest request) {
        return ResponseEntity.status(e.getErrorCode().getHttpStatus())
            .body(StandardResponse.error(e.getErrorCode(), request.getRequestURI()));
    }

    // 검증 예외 처리
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<StandardResponse<Map<String, List<String>>>> handleValidationError(
            MethodArgumentNotValidException e, HttpServletRequest request) {
        Map<String, List<String>> errors = extractValidationErrors(e);
        return ResponseEntity.badRequest()
            .body(StandardResponse.error(ErrorCode.BAD_REQUEST_ERROR, request.getRequestURI()));
    }

    // 일반 예외 처리
    @ExceptionHandler(Exception.class)
    public ResponseEntity<StandardResponse<Void>> handleException(
            Exception e, HttpServletRequest request) {
        log.error("Unexpected error", e);
        return ResponseEntity.status(500)
            .body(StandardResponse.error(ErrorCode.GENERAL_INTERNAL_SERVER_ERROR, request.getRequestURI()));
    }
}
```

## **6.2. 비즈니스 예외 정의**

```java
@Getter
public class CustomException extends RuntimeException {
    private final ErrorCode errorCode;

    public CustomException(ErrorCode errorCode) {
        super(errorCode.getMessage());
        this.errorCode = errorCode;
    }

    public CustomException(ErrorCode errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
    }
}
```

## **6.3. 서비스 레벨 에러 처리**

```java
@Service
public class UserService {
    
    public UserDto getUser(Long id) {
        return userRepository.findById(id)
            .map(UserDto::from)
            .orElseThrow(() -> new CustomException(ErrorCode.NO_SEARCH_USER));
    }

    public UserDto createUser(CreateUserRequest request) {
        if (userRepository.existsByEmail(request.getEmail())) {
            throw new CustomException(ErrorCode.DUPLICATED_EMAIL);
        }
        
        User user = userRepository.save(User.from(request));
        return UserDto.from(user);
    }
}
```

---

# 7. 구현 가이드

## **7.1. 컨트롤러에서 에러 처리**

```java
@RestController
@RequestMapping("/api/v1/users")
public class UserController {

    @GetMapping("/{id}")
    public ResponseEntity<StandardResponse<UserDto>> getUser(@PathVariable Long id) {
        try {
            UserDto user = userService.getUser(id);
            return ResponseEntity.ok(StandardResponse.success(user, SuccessCode.SEARCH_SUCCESS));
        } catch (CustomException e) {
            // GlobalExceptionCatcher에서 처리됨
            throw e;
        }
    }

    @PostMapping
    public ResponseEntity<StandardResponse<UserDto>> createUser(@Valid @RequestBody CreateUserRequest request) {
        UserDto user = userService.createUser(request);
        return ResponseEntity.status(201)
            .body(StandardResponse.success(user, SuccessCode.USER_CREATE_SUCCESS));
    }
}
```

## **7.2. 검증 에러 처리**

```java
@RestControllerAdvice
public class ValidationExceptionHandler {

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<StandardResponse<ValidationErrorResponse>> handleValidationError(
            MethodArgumentNotValidException e) {
        
        ValidationErrorResponse errors = ValidationErrorResponse.builder()
            .fieldErrors(extractFieldErrors(e))
            .globalErrors(extractGlobalErrors(e))
            .build();

        return ResponseEntity.badRequest()
            .body(StandardResponse.error(ErrorCode.VALIDATION_ERROR, errors));
    }

    private Map<String, List<String>> extractFieldErrors(MethodArgumentNotValidException e) {
        return e.getBindingResult().getFieldErrors().stream()
            .collect(Collectors.groupingBy(
                FieldError::getField,
                Collectors.mapping(FieldError::getDefaultMessage, Collectors.toList())
            ));
    }
}
```

## **7.3. 외부 API 에러 처리**

```java
@Service
public class ExternalApiService {

    public ExternalData getExternalData(String id) {
        try {
            return externalApiClient.getData(id);
        } catch (ExternalApiException e) {
            log.error("External API error for id: {}", id, e);
            throw new CustomException(ErrorCode.EXTERNAL_API_ERROR);
        } catch (TimeoutException e) {
            log.error("External API timeout for id: {}", id, e);
            throw new CustomException(ErrorCode.EXTERNAL_API_TIMEOUT);
        }
    }
}
```

---

# 8. 모범 사례

## **8.1. 에러 코드 관리**

```java
// ErrorCode.java - 체계적인 에러 코드 관리
public enum ErrorCode {
    // 인증/인가 관련 (100번대)
    UNAUTHORIZED("CSL-AUTH-ERR-001000", UNAUTHORIZED, "인증이 필요합니다."),
    FORBIDDEN("CSL-AUTH-ERR-002000", FORBIDDEN, "접근 권한이 없습니다."),
    
    // 검증 관련 (200번대)
    VALIDATION_ERROR("CSL-CIS-ERR-201000", BAD_REQUEST, "입력 데이터 검증에 실패했습니다."),
    INVALID_EMAIL_FORMAT("CSL-CIS-ERR-202000", BAD_REQUEST, "이메일 형식이 올바르지 않습니다."),
    
    // 리소스 관련 (300번대)
    RESOURCE_NOT_FOUND("CSL-CIS-ERR-301000", NOT_FOUND, "요청한 리소스를 찾을 수 없습니다."),
    RESOURCE_ALREADY_EXISTS("CSL-CIS-ERR-302000", CONFLICT, "이미 존재하는 리소스입니다."),
    
    // 비즈니스 로직 관련 (400번대)
    INSUFFICIENT_BALANCE("CSL-CIS-ERR-401000", BAD_REQUEST, "잔액이 부족합니다."),
    INVALID_OPERATION("CSL-CIS-ERR-402000", BAD_REQUEST, "허용되지 않는 작업입니다.");
}
```

## **8.2. 에러 메시지 다국어 처리**

```java
// messages.properties (한국어)
error.validation.email=이메일 형식이 올바르지 않습니다.
error.resource.not.found=요청한 리소스를 찾을 수 없습니다.

// messages_en.properties (영어)
error.validation.email=Invalid email format.
error.resource.not.found=Requested resource not found.

// ErrorCode.java
public enum ErrorCode {
    VALIDATION_ERROR("CSL-CIS-ERR-201000", BAD_REQUEST, "error.validation"),
    RESOURCE_NOT_FOUND("CSL-CIS-ERR-301000", NOT_FOUND, "error.resource.not.found");
    
    private final String messageKey;
    
    public String getLocalizedMessage(Locale locale) {
        return messageSource.getMessage(messageKey, null, locale);
    }
}
```

## **8.3. 에러 로깅 표준**

```java
@Slf4j
public class ErrorLoggingAspect {

    @Around("@annotation(org.springframework.web.bind.annotation.RequestMapping)")
    public Object logErrors(ProceedingJoinPoint joinPoint) throws Throwable {
        try {
            return joinPoint.proceed();
        } catch (CustomException e) {
            log.warn("Business error: {} - {}", e.getErrorCode().getErrorCode(), e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Unexpected error in {}: {}", 
                joinPoint.getSignature().getName(), e.getMessage(), e);
            throw e;
        }
    }
}
```

---

# 9. 체크리스트

### **9.1. 구현 시 확인사항**

- [ ] 모든 API에서 표준 에러 응답 구조 사용
- [ ] 적절한 HTTP 상태 코드 사용
- [ ] 비즈니스 에러 코드 체계 준수
- [ ] 명확하고 도움이 되는 에러 메시지 작성
- [ ] 민감한 정보 노출 방지
- [ ] 적절한 로깅 및 모니터링 설정
- [ ] 다국어 처리 준비 (필요시)
- [ ] 에러 메트릭 수집 설정
- [ ] 에러 알림 설정 (치명적 에러)
- [ ] 에러 대시보드 구축

### **9.2. 테스트 시 확인사항**

- [ ] 모든 에러 시나리오 테스트
- [ ] 에러 응답 구조 검증
- [ ] HTTP 상태 코드 검증
- [ ] 에러 메시지 검증
- [ ] 로깅 검증
- [ ] 성능 테스트 (에러 처리 시)

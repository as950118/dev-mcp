# MNRP-BE-21 : 예외처리 설계

**페이지 ID**: 2107245358  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245358/MNRP-BE-21  
**최종 수정**: 2025-08-13T10:03:07.746Z  
**작성자**: 최두영  
**경로**: MNRP-BE-21 : 예외처리 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |
|  | 2025.07.24 | 워크플로우 다이어그램 |
|  | 2025.07.24 | 설명 추가 |

none

# 1. 개요

공통 모듈에서 체계적인 예외 처리를 위한 설정과 구조를 제공합니다. 계층화된 예외 구조와 표준화된 에러 코드를 통해 일관된 예외 처리가 가능합니다.

**예외 처리 구성도**

mermaidflowchart TD
A[RuntimeException] --> B[CustomException]
B --> C[BusinessException]
B --> D[ValidationException]
B --> E[TechnicalException]
B --> F[SecurityException]
C --> G[GlobalExceptionHandler.handleBusinessException]
D --> H[GlobalExceptionHandler.handleValidationException]
E --> I[GlobalExceptionHandler.handleTechnicalException]
F --> J[GlobalExceptionHandler.handleSecurityException]
G --> K[ErrorResponse - 400 Bad Request]
H --> L[ErrorResponse - 400 Bad Request with fieldErrors]
I --> M[ErrorResponse - 500 Internal Server Error]
J --> N[ErrorResponse - 403 Forbidden]
O[MethodArgumentNotValidException] --> P[GlobalExceptionHandler.handleValidationException]
P --> L
Q[HttpRequestMethodNotSupportedException] --> R[GlobalExceptionHandler.handleMethodNotSupported]
R --> S[ErrorResponse - 405 Method Not Allowed]
T[NoHandlerFoundException] --> U[GlobalExceptionHandler.handleNoHandlerFound]
U --> V[ErrorResponse - 404 Not Found]
W[Exception] --> X[GlobalExceptionHandler.handleGenericException]
X --> Y[ErrorResponse - 500 Internal Server Error]

---

# 2. 구조

```
common/common-core/src/main/java/com/okestro/common/
├── exception/
│   ├── ErrorCode.java              # 표준화된 에러 코드
│   ├── CustomException.java        # 기본 커스텀 예외
│   ├── BusinessException.java      # 비즈니스 예외
│   ├── ValidationException.java    # 검증 예외
│   ├── TechnicalException.java     # 기술적 예외
│   ├── SecurityException.java      # 보안 예외
│   ├── GlobalExceptionHandler.java # 전역 예외 처리기
│   └── ErrorResponse.java          # 에러 응답 모델
├── config/
│   └── CommonExceptionConfig.java  # 예외 처리 설정
└── model/
    └── CommonResponse.java         # 공통 응답 모델 
```

---

# 3. 에러 코드 (ErrorCode)

## 3.1 표준화된 에러 코드 구조

아래 공통 에러 코드를 이용하여 Exception에 비즈니스 코드를 주입합니다.

```java
@Getter
@AllArgsConstructor
public enum ErrorCode {
    // 성공 코드
    SUCCESS("CIS-SUCCESS-000000", "요청이 성공적으로 처리되었습니다."),
    
    // 공통 에러 (CIS-ERR-000000 ~ CIS-ERR-000099)
    INTERNAL_SERVER_ERROR("CIS-ERR-000001", "내부 서버 오류가 발생했습니다."),
    INVALID_INPUT_VALUE("CIS-ERR-000002", "잘못된 입력값입니다."),
    METHOD_NOT_ALLOWED("CIS-ERR-000003", "허용되지 않은 메서드입니다."),
    ENTITY_NOT_FOUND("CIS-ERR-000004", "요청한 리소스를 찾을 수 없습니다."),
    INVALID_TYPE_VALUE("CIS-ERR-000005", "잘못된 타입의 값입니다."),
    HANDLE_ACCESS_DENIED("CIS-ERR-000006", "접근이 거부되었습니다."),
    
    // 비즈니스 에러 - 위젯 (CIS-ERR-002000 ~ CIS-ERR-002099)
    WIDGET_NOT_FOUND("CIS-ERR-002001", "위젯을 찾을 수 없습니다."),
    WIDGET_CREATION_FAILED("CIS-ERR-002002", "위젯 생성에 실패했습니다."),
    WIDGET_UPDATE_FAILED("CIS-ERR-002003", "위젯 수정에 실패했습니다."),
    WIDGET_DELETION_FAILED("CIS-ERR-002004", "위젯 삭제에 실패했습니다."),
    
    // 비즈니스 에러 - 사용자 (CIS-ERR-003000 ~ CIS-ERR-003099)
    USER_NOT_FOUND("CIS-ERR-003001", "사용자를 찾을 수 없습니다."),
    USER_ALREADY_EXISTS("CIS-ERR-003002", "이미 존재하는 사용자입니다."),
    USER_CREATION_FAILED("CIS-ERR-003003", "사용자 생성에 실패했습니다."),
    USER_UPDATE_FAILED("CIS-ERR-003004", "사용자 수정에 실패했습니다."),
    USER_DELETION_FAILED("CIS-ERR-003005", "사용자 삭제에 실패했습니다."),
    
    // 검증 에러 (CIS-ERR-004000 ~ CIS-ERR-004099)
    VALIDATION_FAILED("CIS-ERR-004001", "입력값 검증에 실패했습니다."),
    REQUIRED_FIELD_MISSING("CIS-ERR-004002", "필수 필드가 누락되었습니다."),
    INVALID_EMAIL_FORMAT("CIS-ERR-004003", "잘못된 이메일 형식입니다."),
    INVALID_PHONE_FORMAT("CIS-ERR-004004", "잘못된 전화번호 형식입니다."),
    PASSWORD_TOO_SHORT("CIS-ERR-004005", "비밀번호가 너무 짧습니다."),
    PASSWORD_TOO_WEAK("CIS-ERR-004006", "비밀번호가 너무 약합니다."),
    
    // 기술적 에러 (CIS-ERR-005000 ~ CIS-ERR-005099)
    DATABASE_CONNECTION_FAILED("CIS-ERR-005001", "데이터베이스 연결에 실패했습니다."),
    DATABASE_QUERY_FAILED("CIS-ERR-005002", "데이터베이스 쿼리 실행에 실패했습니다."),
    EXTERNAL_API_CALL_FAILED("CIS-ERR-005003", "외부 API 호출에 실패했습니다."),
    NETWORK_TIMEOUT("CIS-ERR-005004", "네트워크 타임아웃이 발생했습니다."),
    FILE_UPLOAD_FAILED("CIS-ERR-005005", "파일 업로드에 실패했습니다."),
    FILE_DOWNLOAD_FAILED("CIS-ERR-005006", "파일 다운로드에 실패했습니다."),
    
    // 보안 에러 (CIS-ERR-006000 ~ CIS-ERR-006099)
    UNAUTHORIZED_ACCESS("CIS-ERR-006001", "인증이 필요합니다."),
    FORBIDDEN_ACCESS("CIS-ERR-006002", "접근 권한이 없습니다."),
    INVALID_TOKEN("CIS-ERR-006003", "유효하지 않은 토큰입니다."),
    TOKEN_EXPIRED("CIS-ERR-006004", "토큰이 만료되었습니다."),
    INVALID_CREDENTIALS("CIS-ERR-006005", "잘못된 인증 정보입니다."),
    ACCOUNT_LOCKED("CIS-ERR-006006", "계정이 잠겨있습니다."),
    
    // 리소스 에러 (CIS-ERR-007000 ~ CIS-ERR-007099)
    RESOURCE_NOT_FOUND("CIS-ERR-007001", "요청한 리소스를 찾을 수 없습니다."),
    RESOURCE_ALREADY_EXISTS("CIS-ERR-007002", "이미 존재하는 리소스입니다."),
    RESOURCE_CREATION_FAILED("CIS-ERR-007003", "리소스 생성에 실패했습니다."),
    RESOURCE_UPDATE_FAILED("CIS-ERR-007004", "리소스 수정에 실패했습니다."),
    RESOURCE_DELETION_FAILED("CIS-ERR-007005", "리소스 삭제에 실패했습니다."),
    
    // 모니터링 에러 (CIS-ERR-008000 ~ CIS-ERR-008099)
    METRIC_COLLECTION_FAILED("CIS-ERR-008001", "메트릭 수집에 실패했습니다."),
    ALERT_CREATION_FAILED("CIS-ERR-008002", "알림 생성에 실패했습니다."),
    LOG_PARSING_FAILED("CIS-ERR-008003", "로그 파싱에 실패했습니다."),
    PERFORMANCE_MONITORING_FAILED("CIS-ERR-008004", "성능 모니터링에 실패했습니다."),
    
    // 외부 서비스 에러 (CIS-ERR-009000 ~ CIS-ERR-009099)
    EXTERNAL_SERVICE_UNAVAILABLE("CIS-ERR-009001", "외부 서비스를 사용할 수 없습니다."),
    EXTERNAL_SERVICE_TIMEOUT("CIS-ERR-009002", "외부 서비스 응답 시간 초과"),
    EXTERNAL_SERVICE_ERROR("CIS-ERR-009003", "외부 서비스 오류가 발생했습니다."),
    
    // 시스템 에러 (CIS-ERR-010000 ~ CIS-ERR-010099)
    SYSTEM_MAINTENANCE("CIS-ERR-010001", "시스템 점검 중입니다."),
    SERVICE_UNAVAILABLE("CIS-ERR-010002", "서비스를 사용할 수 없습니다."),
    RATE_LIMIT_EXCEEDED("CIS-ERR-010003", "요청 한도를 초과했습니다."),
    CONFIGURATION_ERROR("CIS-ERR-010004", "설정 오류가 발생했습니다.");
    
    private final String code;
    private final String message;

```
---

# 4. 예외 클래스 계층 구조

## 4.1 기본 커스텀 예외

```java
@Getter
public class CustomException extends RuntimeException {
    private final ErrorCode errorCode;
    
    public CustomException(ErrorCode errorCode) {
        super(errorCode.getMessage());
        this.errorCode = errorCode;
    }
    
    public CustomException(ErrorCode errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
    }
    
    public CustomException(ErrorCode errorCode, Throwable cause) {
        super(errorCode.getMessage(), cause);
        this.errorCode = errorCode;
    }
    
    public CustomException(ErrorCode errorCode, String message, Throwable cause) {
        super(message, cause);
        this.errorCode = errorCode;
    }
}
```

## 4.2 비즈니스 예외

```java
public class BusinessException extends CustomException {
    public BusinessException(ErrorCode errorCode) {
        super(errorCode);
    }
    
    public BusinessException(ErrorCode errorCode, String message) {
        super(errorCode, message);
    }
    
    public BusinessException(ErrorCode errorCode, Throwable cause) {
        super(errorCode, cause);
    }
    
    public BusinessException(ErrorCode errorCode, String message, Throwable cause) {
        super(errorCode, message, cause);
    }
}
```

## 4.3 검증 예외

```java
public class ValidationException extends CustomException {
    private final Map<String, String> fieldErrors;
    
    public ValidationException(ErrorCode errorCode) {
        super(errorCode);
        this.fieldErrors = new HashMap<>();
    }
    
    public ValidationException(ErrorCode errorCode, String message) {
        super(errorCode, message);
        this.fieldErrors = new HashMap<>();
    }
    
    public ValidationException(ErrorCode errorCode, Map<String, String> fieldErrors) {
        super(errorCode);
        this.fieldErrors = fieldErrors;
    }
    
    public ValidationException(ErrorCode errorCode, String message, Map<String, String> fieldErrors) {
        super(errorCode, message);
        this.fieldErrors = fieldErrors;
    }
    
    public Map<String, String> getFieldErrors() {
        return Collections.unmodifiableMap(fieldErrors);
    }
    
    public void addFieldError(String field, String message) {
        fieldErrors.put(field, message);
    }
}
```

## 4.4 기술적 예외

```java
public class TechnicalException extends CustomException {
    public TechnicalException(ErrorCode errorCode) {
        super(errorCode);
    }
    
    public TechnicalException(ErrorCode errorCode, String message) {
        super(errorCode, message);
    }
    
    public TechnicalException(ErrorCode errorCode, Throwable cause) {
        super(errorCode, cause);
    }
    
    public TechnicalException(ErrorCode errorCode, String message, Throwable cause) {
        super(errorCode, message, cause);
    }
}
```

## 4.5 보안 예외

```java
public class SecurityException extends CustomException {
    public SecurityException(ErrorCode errorCode) {
        super(errorCode);
    }
    
    public SecurityException(ErrorCode errorCode, String message) {
        super(errorCode, message);
    }
    
    public SecurityException(ErrorCode errorCode, Throwable cause) {
        super(errorCode, cause);
    }
    
    public SecurityException(ErrorCode errorCode, String message, Throwable cause) {
        super(errorCode, message, cause);
    }
}
```

---

# 5. 전역 예외 처리기 (GlobalExceptionHandler)

## 5.1 주요 예외 처리 메서드 예시

```java
@RestControllerAdvice
@Slf4j
public class GlobalExceptionHandler {
    
    @ExceptionHandler(CustomException.class)
    public ResponseEntity<ErrorResponse> handleCustomException(CustomException e) {
        log.error("Custom exception occurred: {}", e.getMessage(), e);
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.BAD_REQUEST.value())
            .error(HttpStatus.BAD_REQUEST.getReasonPhrase())
            .code(e.getErrorCode().getCode())
            .message(e.getMessage())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.badRequest().body(errorResponse);
    }
    
    @ExceptionHandler(BusinessException.class)
    public ResponseEntity<ErrorResponse> handleBusinessException(BusinessException e) {
        log.warn("Business exception occurred: {}", e.getMessage());
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.BAD_REQUEST.value())
            .error(HttpStatus.BAD_REQUEST.getReasonPhrase())
            .code(e.getErrorCode().getCode())
            .message(e.getMessage())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.badRequest().body(errorResponse);
    }
    
    @ExceptionHandler(ValidationException.class)
    public ResponseEntity<ErrorResponse> handleValidationException(ValidationException e) {
        log.warn("Validation exception occurred: {}", e.getMessage());
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.BAD_REQUEST.value())
            .error(HttpStatus.BAD_REQUEST.getReasonPhrase())
            .code(e.getErrorCode().getCode())
            .message(e.getMessage())
            .fieldErrors(e.getFieldErrors())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.badRequest().body(errorResponse);
    }
    
    @ExceptionHandler(TechnicalException.class)
    public ResponseEntity<ErrorResponse> handleTechnicalException(TechnicalException e) {
        log.error("Technical exception occurred: {}", e.getMessage(), e);
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.INTERNAL_SERVER_ERROR.value())
            .error(HttpStatus.INTERNAL_SERVER_ERROR.getReasonPhrase())
            .code(e.getErrorCode().getCode())
            .message(e.getMessage())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(errorResponse);
    }
    
    @ExceptionHandler(SecurityException.class)
    public ResponseEntity<ErrorResponse> handleSecurityException(SecurityException e) {
        log.warn("Security exception occurred: {}", e.getMessage());
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.FORBIDDEN.value())
            .error(HttpStatus.FORBIDDEN.getReasonPhrase())
            .code(e.getErrorCode().getCode())
            .message(e.getMessage())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.status(HttpStatus.FORBIDDEN).body(errorResponse);
    }
    
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidationException(MethodArgumentNotValidException e) {
        log.warn("Method argument validation failed: {}", e.getMessage());
        
        Map<String, String> fieldErrors = new HashMap<>();
        e.getBindingResult().getFieldErrors().forEach(error -> 
            fieldErrors.put(error.getField(), error.getDefaultMessage())
        );
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.BAD_REQUEST.value())
            .error(HttpStatus.BAD_REQUEST.getReasonPhrase())
            .code(ErrorCode.VALIDATION_FAILED.getCode())
            .message(ErrorCode.VALIDATION_FAILED.getMessage())
            .fieldErrors(fieldErrors)
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.badRequest().body(errorResponse);
    }
    
    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    public ResponseEntity<ErrorResponse> handleMethodNotSupported(HttpRequestMethodNotSupportedException e) {
        log.warn("HTTP method not supported: {}", e.getMessage());
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.METHOD_NOT_ALLOWED.value())
            .error(HttpStatus.METHOD_NOT_ALLOWED.getReasonPhrase())
            .code(ErrorCode.METHOD_NOT_ALLOWED.getCode())
            .message(ErrorCode.METHOD_NOT_ALLOWED.getMessage())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.status(HttpStatus.METHOD_NOT_ALLOWED).body(errorResponse);
    }
    
    @ExceptionHandler(NoHandlerFoundException.class)
    public ResponseEntity<ErrorResponse> handleNoHandlerFound(NoHandlerFoundException e) {
        log.warn("No handler found: {}", e.getMessage());
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.NOT_FOUND.value())
            .error(HttpStatus.NOT_FOUND.getReasonPhrase())
            .code(ErrorCode.ENTITY_NOT_FOUND.getCode())
            .message(ErrorCode.ENTITY_NOT_FOUND.getMessage())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(errorResponse);
    }
    
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleGenericException(Exception e) {
        log.error("Unexpected exception occurred: {}", e.getMessage(), e);
        
        ErrorResponse errorResponse = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .status(HttpStatus.INTERNAL_SERVER_ERROR.value())
            .error(HttpStatus.INTERNAL_SERVER_ERROR.getReasonPhrase())
            .code(ErrorCode.INTERNAL_SERVER_ERROR.getCode())
            .message(ErrorCode.INTERNAL_SERVER_ERROR.getMessage())
            .path(getCurrentRequestPath())
            .build();
        
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(errorResponse);
    }
    
    private String getCurrentRequestPath() {
        try {
            HttpServletRequest request = ((ServletRequestAttributes) 
                RequestContextHolder.currentRequestAttributes()).getRequest();
            return request.getRequestURI();
        } catch (Exception e) {
            return "unknown";
        }
    }
}
```

---

# 6. 에러 응답 모델

## 6.1 ErrorResponse 클래스

```java
@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ErrorResponse {
    private LocalDateTime timestamp;
    private int status;
    private String error;
    private String code;
    private String message;
    private Map<String, String> fieldErrors;
    private String path;
} 
```

---

# 7. 사용 예시

## 7.1 서비스 레이어에서 예외 발생

```java
@Service
@Transactional
public class DashboardService {
    
    @Autowired
    private DashboardRepository dashboardRepository;
    
    public Dashboard getDashboard(Long id) {
        return dashboardRepository.findById(id)
            .orElseThrow(() -> new BusinessException(ErrorCode.DASHBOARD_NOT_FOUND));
    }
    
    public Dashboard createDashboard(DashboardRequest request) {
        validateDashboardRequest(request);
        
        if (dashboardRepository.existsByName(request.getName())) {
            throw new BusinessException(ErrorCode.DASHBOARD_ALREADY_EXISTS);
        }
        
        try {
            Dashboard dashboard = new Dashboard();
            dashboard.setName(request.getName());
            dashboard.setDescription(request.getDescription());
            
            return dashboardRepository.save(dashboard);
            
        } catch (Exception e) {
            log.error("Dashboard creation failed: {}", e.getMessage(), e);
            throw new TechnicalException(ErrorCode.DASHBOARD_CREATION_FAILED, e);
        }
    }
    
    private void validateDashboardRequest(DashboardRequest request) {
        Map<String, String> fieldErrors = new HashMap<>();
        
        if (request.getName() == null || request.getName().trim().isEmpty()) {
            fieldErrors.put("name", "대시보드 이름은 필수입니다.");
        }
        
        if (request.getDescription() != null && request.getDescription().length() > 500) {
            fieldErrors.put("description", "설명은 500자를 초과할 수 없습니다.");
        }
        
        if (!fieldErrors.isEmpty()) {
            throw new ValidationException(ErrorCode.VALIDATION_FAILED, fieldErrors);
        }
    }
}
```

## 7.2 컨트롤러에서 예외 처리

```java
@RestController
@RequestMapping("/api/dashboards")
@Slf4j
public class DashboardController {
    
    @Autowired
    private DashboardService dashboardService;
    
    @GetMapping("/{id}")
    public ResponseEntity<CommonResponse<Dashboard>> getDashboard(@PathVariable Long id) {
        Dashboard dashboard = dashboardService.getDashboard(id);
        return ResponseEntity.ok(CommonResponse.success(dashboard));
    }
    
    @PostMapping
    public ResponseEntity<CommonResponse<Dashboard>> createDashboard(
            @Valid @RequestBody DashboardRequest request) {
        Dashboard dashboard = dashboardService.createDashboard(request);
        return ResponseEntity.status(HttpStatus.CREATED)
            .body(CommonResponse.success(dashboard));
    }
} 
```
}

---

# 8. 에러 응답 예시

## 8.1 비즈니스 예외 응답

```json
{
  "timestamp": "2025-07-22T14:43:35.123",
  "status": 400,
  "error": "Bad Request",
  "code": "CIS-ERR-001001",
  "message": "대시보드를 찾을 수 없습니다.",
  "path": "/api/dashboards/999"
} 
```

## 8.2 검증 예외 응답

```json
{
  "timestamp": "2025-07-22T14:43:35.123",
  "status": 400,
  "error": "Bad Request",
  "code": "CIS-ERR-004001",
  "message": "입력값 검증에 실패했습니다.",
  "fieldErrors": {
    "name": "대시보드 이름은 필수입니다.",
    "description": "설명은 500자를 초과할 수 없습니다."
  },
  "path": "/api/dashboards"
}
```

## 8.3 기술적 예외 응답

```json
{
  "timestamp": "2025-07-22T14:43:35.123",
  "status": 500,
  "error": "Internal Server Error",
  "code": "CIS-ERR-005002",
  "message": "데이터베이스 쿼리 실행에 실패했습니다.",
  "path": "/api/dashboards"
}
```

---

# 9. 설정

## 9.1 CommonExceptionConfig

```java
@Configuration
@ComponentScan(basePackages = "com.okestro.common.exception")
public class CommonExceptionConfig {
    
    @Bean
    public GlobalExceptionHandler globalExceptionHandler() {
        return new GlobalExceptionHandler();
    }
} 
```

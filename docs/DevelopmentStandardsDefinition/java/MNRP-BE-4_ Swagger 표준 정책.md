# MNRP-BE-4: Swagger 표준 정책

**페이지 ID**: 2107244651  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244651/MNRP-BE-4+Swagger  
**최종 수정**: 2025-08-13T09:39:11.602Z  
**작성자**: 최두영  
**경로**: MNRP-BE-4: Swagger 표준 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.08 | 초안 작성 |
|  | 2025.07.10 | 문서 내용 보완 |
|  | 2025.07.11 | 통합 예제 보완 |
|  | 2025.07.14 | 필수 체크리스트 추가 |

16falsenonelisttrue

## 1. Swagger 범위

Swagger는 다음의 목적과 범위를 가지고 사용합니다.

| 항목 | 내용 |
| --- | --- |
| **API 명세 자동화** | REST API 요청/응답 구조를 코드 기반으로 자동 문서화 |
| **API 인터페이스 정의 공유** | FE/BE, 외부 연동, QA 등 협업을 위한 API 표준 인터페이스 제공 |
| **Swagger UI 제공** | API 요청/응답 테스트 가능한 웹 UI 제공 |
| **API 유지보수 용이성** | API 변경 시 실시간 문서 반영 가능 |
| **버전별 문서 관리** | API 변경 이력을 명확히 관리하여 레거시 API 구분 가능 |

## 2. Swagger 작성 구성

Swagger 문서는 다음 구조에 맞추어 작성합니다.

### 2.1. 전역 설정

| 항목 | 설명 | 예시 |
| --- | --- | --- |
| `title` | 문서 제목 | `"My Service API"` |
| `version` | API 버전 | `"v1"` |
| `description` | API 설명 | `"회원가입 및 인증, 주문 등 핵심 기능 제공"` |
| `contact` | 담당자 정보 | `"dev-team@example.com"` |
| `license` | 사용 라이선스 | `"Apache 2.0"` |

### 2.2. API 그룹화 (Tags)

- 도메인별로 태그 분리하여 그룹화

  - 예: 사용자(user), 주문(order), 상품(product)

### 2.3. API 명세 작성 규칙

각 API 엔드포인트는 다음 정보를 포함하여 작성합니다.

| 항목 | 설명 |
| --- | --- |
| `summary` | 간단한 설명 (한 줄) |
| `description` | 상세 설명 (예외 상황, 주의 사항 등 포함 가능) |
| `tags` | API 분류 태그 |
| `parameters` | 쿼리 파라미터, 경로 변수 등 |
| `requestBody` | 요청 Body (필드명, 타입, 설명, 예시 포함) |
| `responses` | 응답 코드별 설명 및 데이터 스키마 |

> ✅ **필드 설명에는 반드시 단위, 제약 조건, enum 값 등을 명시합니다.**

#### 2.3.1. `@Operation`

- API 요약(`summary`)과 상세 설명(`description`)을 명확하게 기재

```java
@Operation(
    summary = "회원가입",
    description = "신규 사용자를 등록합니다."
)
```

#### 2.3.2. `@ApiResponse`

- 응답 코드별 설명과 응답 스키마를 명시

```java
@ApiResponses({
    @ApiResponse(responseCode = "201", description = "회원가입 성공",
        content = @Content(schema = @Schema(implementation = UserResponse.class))),
    @ApiResponse(responseCode = "400", description = "잘못된 요청"),
    @ApiResponse(responseCode = "500", description = "서버 내부 오류")
})
```

#### 2.3.3. 요청 DTO 정의

- `@Schema` 어노테이션을 사용해 필드 설명, 예시, 필수 여부 등을 명확히 표시

```java
@Schema(description = "회원가입 요청")
public class SignupRequest {

    @Schema(description = "이메일", example = "user@example.com", required = true)
    private String email;

    @Schema(description = "비밀번호", example = "Pa$$w0rd!", required = true)
    private String password;
}
```

#### 2.3.4. 응답 DTO 정의

```java
@Schema(description = "회원가입 응답")
public class UserResponse {

    @Schema(description = "사용자 ID", example = "123")
    private Long id;

    @Schema(description = "등록된 이메일", example = "user@example.com")
    private String email;
}
```

| 항목 | 규칙 |
| --- | --- |
| 필드 단위 | 가능한 모든 필드에 `@Schema` 작성 |
| 날짜/시간 | `ISO 8601` 형식 사용 권장 (예: `2025-07-10T12:30:00Z`) |
| 금액/단위 | 단위(예: KRW, 개수, %)는 description에 명확히 기재 |
| Enum | 가능한 값과 의미를 description에 명시 |
| 공통 응답 | `BaseResponse<T>`, `ErrorResponse` 등 래핑 구조 사용 권장 |
| 응답 코드 | HTTP 표준 상태코드 사용 (200, 201, 400, 401, 403, 500 등) |

#### 2.3.5. 통합 예시

```java
@Tag(name = "User", description = "사용자 API")
@RestController
@RequestMapping("/api/v1/users")
public class UserController {

    @Operation(summary = "회원가입", description = "신규 사용자를 등록합니다.")
    @ApiResponses({
        @ApiResponse(responseCode = "201", description = "회원가입 성공",
            content = @Content(schema = @Schema(implementation = UserResponse.class))),
        @ApiResponse(responseCode = "400", description = "잘못된 요청 형식"),
        @ApiResponse(responseCode = "500", description = "서버 내부 오류")
    })
    @PostMapping("/signup")
    public ResponseEntity<BaseResponse<UserResponse>> signup(
        @RequestBody @Valid SignupRequest request
    ) {
        ...
    }
}

// DTO 필수값 체크
@Schema(description = "회원가입 요청")
public class SignupRequest {

    @Schema(description = "이메일", example = "user@example.com", required = true)
    private String email;

    @Schema(description = "비밀번호", example = "Pa$$w0rd!", required = true)
    private String password;
}
```

## 3. Swagger 다국어 처리 (고려사항)

### 3.1. 다국어 적용 대상 필드

| 항목 | Swagger 위치 | 메시지 키 예시 |
| --- | --- | --- |
| 문서 제목 | `OpenAPI.info.title` | `swagger.title` |
| 문서 설명 | `OpenAPI.info.description` | `swagger.description` |
| 문서 버전 | `OpenAPI.info.version` | `swagger.version` |
| 태그 이름 | `OpenAPI.tags.name` | `swagger.{tag}.tag` |
| API 요약(summary) | `@Operation.summary` | `swagger.{operationId}.summary` |
| API 설명 | `@Operation.description` | `swagger.{operationId}.description` |

### 3.2. 메시지 파일 구성 예시

# messages\_ko.properties
```
# messages_ko.properties
swagger.title=나의 API 문서
swagger.version=v1.0
swagger.description=API에 대한 설명입니다.

swagger.user.get.summary=사용자 조회
swagger.user.get.description=사용자 정보를 조회합니다.

swagger.user.create.summary=사용자 생성
swagger.user.create.description=새로운 사용자를 등록합니다.

swagger.user.tag=사용자 관리
```

### 3.3. @Operation 사용

```java
@Operation(
    operationId = "user.get",
    tags = {"user"}
)
@GetMapping("/user")
public UserDto getUser() { ... }
```

### 3.4. OpenApiCustomer를 활용한 커스터마이징

Swagger 내용을 동적으로 사용하기 위해서 커스터마이징 설정이 필요하다.

```java
@Configuration
public class SwaggerI18nConfig {

    @Bean
    public OpenApiCustomiser customSwaggerI18n(MessageSource messageSource) {
        return openApi -> {
            Locale locale = LocaleContextHolder.getLocale();

            Info info = openApi.getInfo();
            info.setTitle(getMessage(messageSource, "swagger.title", info.getTitle(), locale));
            info.setDescription(getMessage(messageSource, "swagger.description", info.getDescription(), locale));
            info.setVersion(getMessage(messageSource, "swagger.version", info.getVersion(), locale));

            if (openApi.getTags() != null) {
                openApi.getTags().forEach(tag -> {
                    String tagKey = "swagger." + tag.getName() + ".tag";
                    tag.setName(getMessage(messageSource, tagKey, tag.getName(), locale));
                });
            }

            openApi.getPaths().forEach((path, pathItem) -> {
                pathItem.readOperations().forEach(operation -> {
                    String operationId = operation.getOperationId();
                    if (operationId != null) {
                        operation.setSummary(getMessage(messageSource, "swagger." + operationId + ".summary", operation.getSummary(), locale));
                        operation.setDescription(getMessage(messageSource, "swagger." + operationId + ".description", operation.getDescription(), locale));
                    }
                });
            });
        };
    }

    private String getMessage(MessageSource source, String key, String defaultValue, Locale locale) {
        return source.getMessage(key, null, defaultValue, locale);
    }
}-
```

## 4. Swagger 작성 필수 체크리스트

### 4.1. 필수값 명시하기

```java
예시1 - 파라미터에서 필수값 지정
@Parameter(description = "수정할 사용자ID", schema = @Schema(type = "string", format = "uuid"), required = true)

예시2 - 객체 내에서 필수값 지정
@Schema(description = "사용자 정보를 수정 하는 커맨드",
        requiredProperties = {"firstName", "lastName", "email"})
```

### 4.2. 데이터 포맷 명시하기

```java
예시1- uuid 포맷
@Parameter(description = "수정할 사용자ID", schema = @Schema(type = "string", format = "uuid"), required = true

예시2- email 포맷
@Schema(format = "email", description = "이메일. 중복등록 불가능", example = "ws.park@okestro.com")
```

### 4.3. Enum 명시하기

```java
예시 1 - 직접 선언하여 처리 (allowableValues 속성 선언)
@Schema(
                description = "사용자 상태값",
                allowableValues = {"WAIT", "ACTIVE", "LOCKED", "DELETED", "BLOCKED"},
                example = "ACTIVE"
        )

예시 2 - Enum 클래스 지정하기
@Schema(description = "상태", implementation = UserStatus.class)
```

### 4.4. Generic 타입 명시하기

```java
예시 1 - @Schema(implementation = ...) 으로 특정 클래스 지정
@ApiResponse(
    responseCode = "200",
    description = "성공",
    content = @Content(schema = @Schema(implementation = OboeTenantResponse.class))
)

예시 2 - useReturnTypeSchema = true 를 사용하여 표현
@Operation(
      summary = "사용자 정보 수정",
      description = "사용자의 성, 이름, 이메일, 비밀번호, 휴대폰번호를 수정하는데 사용한다. ",
      responses = {
          @ApiResponse(
              responseCode = "200",
              description = "MSTR-V1-0001 : 조회 성공",
              useReturnTypeSchema = true
          )
      }
  )
```

### 4.5. ErrorCode 별 응답값 명시하기

```java
@Operation(
    summary = "사용자 조회",
    responses = {
        @ApiResponse(
            responseCode = "200",
            description = "성공",
            content = @Content(schema = @Schema(implementation = UserResponse.class))
        ),
        @ApiResponse(
            responseCode = "400",
            description = "잘못된 요청",
            content = @Content(schema = @Schema(implementation = ErrorResponse.class))
        ),
        @ApiResponse(
            responseCode = "500",
            description = "서버 오류",
            content = @Content(schema = @Schema(implementation = ErrorResponse.class))
        )
    }
)
```

### 4.6. Deprecate API 명시하기

```java
예시 - deprecated=true 속성 지정
@Schema(description = "전화번호 (예: 010-1234-5678 또는 01012345678)", example = "01012345678", deprecated = true)
```

## 5. Swagger.yml 표준샘플

```json
{
  "openapi": "3.0.1",
  "info": {
    "title": "OKESTRO",
    "description": "OKESTRO OPEN API DOC",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "http://localhost:10079/v1/maestro/admin",
      "description": "LOCAL"
    }
  ],
  "paths": {
    "/user/{targetId}": {
      "get": {
        "tags": [
          "User / Management"
        ],
        "summary": "사용자 상세 조회",
        "description": "이 API는 특정 사용자의 상세 정보를 조회하는 엔드포인트입니다.<br/>사용자 식별자(UUID)를 통해 개인정보, 조직정보, 역할 등 모든 사용자 정보를 조회합니다.",
        "operationId": "getUserById",
        "parameters": [
          {
            "name": "targetId",
            "in": "path",
            "description": "조회할 사용자 식별자(UUID)",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "사용자 상세 조회 성공",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ResponseUserDetailResponse"
                }
              }
            }
          },
          "400": {
            "description": "잘못된 요청 (예: UUID 형식 오류)",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ErrorResponse"
                }
              }
            }
          },
          "500": {
            "description": "서버 오류",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ErrorResponse"
                }
              }
            }
          }
        },
        "deprecated": false
      }
    }
  },
  "components": {
    "schemas": {
      "ResponseUserDetailResponse": {
        "type": "object",
        "description": "사용자 상세 정보 응답",
        "properties": {
          "id": {
            "type": "string",
            "format": "uuid",
            "description": "사용자 UUID",
            "example": "c3f546b1-47a5-4c3e-a7df-b9ed65e49b12"
          },
          "email": {
            "type": "string",
            "format": "email",
            "description": "이메일",
            "example": "user@example.com"
          },
          "status": {
            "type": "string",
            "description": "사용자 상태값",
            "example": "ACTIVE",
            "enum": ["WAIT", "ACTIVE", "LOCKED", "DELETED", "BLOCKED"]
          }
        },
        "required": ["id", "email"]
      },
      "ErrorResponse": {
        "type": "object",
        "description": "공통 에러 응답",
        "properties": {
          "code": {
            "type": "string",
            "description": "에러 코드",
            "example": "USR-4001"
          },
          "message": {
            "type": "string",
            "description": "에러 메시지",
            "example": "존재하지 않는 사용자입니다."
          }
        }
      }
    }
  }
}
```

---

## 참고 자료

1. Java Swagger 가이드

📌 1. 개요

Spring Boot 애플리케이션에서 OpenAPI(Swagger) 문서를 자동으로 생성하고, 빌드 시점에 .yaml 또는 .json 파일로 내보내기 위해 springdoc-openapi-gradle-plugin을 사용합니다.

이 가이드는 Gradle 기반 프로젝트에 해당 플러그인을 설정하고, 문서를 생성·관리하는 방법을 설명합니다.

---

🧱 2. 플러그인 설정

2.1 Gradle 플러그인 등록

build.gradle 또는 build.gradle.kts

```java
plugins {
    id("org.springdoc.openapi-gradle-plugin") version "1.8.0"
}
```
> 또는 plugins DSL 대신 buildscript 사용 가능

---

🧾 3. 문서 생성 설정

3.1 기본 설정 (build.gradle 예시)

```java
openApi {
    apiDocsUrl = 'http://localhost:8080/v3/api-docs'
    outputDir = file("$buildDir/openapi")
    outputFileName = 'openapi-spec'
    outputFormat = 'yaml' // 또는 'json'
}
```

| 설정 항목 | 설명 |
| --- | --- |
| apiDocsUrl | 애플리케이션 실행 후 Swagger JSON 문서가 접근 가능한 URL |
| outputDir | 생성된 문서가 저장될 경로 |
| outputFileName | 파일 이름 (확장자 제외) |
| outputFormat | yaml 또는 json |

---

🚀 4. 문서 생성 명령어

Spring Boot 앱이 실행된 상태에서 아래 명령어를 수행하면 OpenAPI 문서가 생성됩니다.

```sh
./gradlew openapi
```

- 실행 결과:

  - 예시 위치: build/openapi/openapi-spec.yaml
  - 해당 파일은 API 문서의 명세로서 CI/CD 과정 또는 문서 배포에 활용 가능

---

🧭 5. Swagger UI 설정 (optional)

Swagger UI는 다음과 같이 접속할 수 있습니다.

| 항목 | 경로 |
| --- | --- |
| Swagger UI | http://localhost:8080/swagger-ui.html |
| API Docs (JSON) | http://localhost:8080/v3/api-docs |

> 🔒 내부 시스템에선 Swagger UI 비공개 설정, 인증 필요 설정 등을 고려하세요.

---

📦 6. 배포 자동화 연계

- 생성된 openapi-spec.yaml 파일은 다음과 같이 활용할 수 있습니다.

  - Git에 커밋하여 문서 버전 관리
  - CI/CD 파이프라인에 포함하여 버전별 API 문서 배포
  - Stoplight, Redocly, SwaggerHub 등의 외부 문서 플랫폼과 연동

---

📚 7. 작성 규칙 가이드

📌 1. Controller 작성 규칙

```java
@Tag(name = "User", description = "사용자 관련 API")
@RestController
@RequestMapping("/users")
public class UserController {

    @Operation(summary = "사용자 조회", description = "사용자 ID로 정보를 조회합니다.")
    @GetMapping("/{id}")
    public UserResponse getUser(
        @Parameter(description = "사용자 ID", required = true, example = "1")
        @PathVariable Long id
    ) {
        return userService.getUser(id);
    }
}
```

| 항목 | 설명 |
| --- | --- |
| @Tag | 컨트롤러 단위로 API 그룹을 명시합니다. |
| @Operation | API 메서드에 요약/설명을 붙입니다. |
| @Parameter | PathVariable, RequestParam 등에 대한 설명, 필수 여부, 예제 값 지정 |

---

📌 2. DTO 작성 규칙

```java
@Schema(
    description = "사용자 등록 요청 DTO",
    requiredProperties = { "name", "email", "status" }
)
public class CreateUserRequest {

    @Schema(description = "사용자 이름", example = "홍길동")
    @NotBlank
    private String name;

    @Schema(description = "이메일 주소", example = "user@example.com")
    @NotBlank
    private String email;

    @Schema(description = "사용자 상태값", example = "ACTIVE")
    @NotNull
    private UserStatus status;

    @Schema(description = "선택사항", example = "기타 정보")
    private String optionalField;
}
```

| 규칙 | 설명 |
| --- | --- |
| @Schema | DTO의 각 필드에 설명, 예제, 필수 여부, 타입 등을 명시 |
| requiredProperties | OpenAPI 문서에 필수 필드로 표시되도록 설정 |
| example | 샘플 데이터 명시하여 문서에 가독성 향상 |

---

✅ 3. Validation 체크는 반드시 명시

> javax.validation.constraints 기반 어노테이션을 DTO 요청 객체에 필수로 지정해야 Swagger에도 반영됩니다.

```java
@Schema(description = "사용자 등록 요청 DTO")
public class CreateUserRequest {

    @NotBlank
    @Schema(description = "사용자 이름", example = "홍길동")
    private String name;

    @Email
    @Schema(description = "이메일 주소", example = "user@example.com")
    private String email;

    @Min(0)
    @Max(150)
    @Schema(description = "나이", example = "25")
    private Integer age;
}
```

| 어노테이션 | 의미 |
| --- | --- |
| @NotBlank | 공백 불가 |
| @NotNull / @NotEmpty | null/빈 값 불가 |
| @Email, @Pattern | 형식 검증 |
| @Min, @Max | 숫자 범위 제한 |

---

🚩 4. Enum 타입 필수 작성 방식

```java
@Schema(description = "사용자 상태값", example = "ACTIVE")
public enum UserStatus {
    ACTIVE,
    INACTIVE,
    BANNED
}
```
> enum 클래스에는 @Schema를 붙여야 Swagger 문서에 enum 값 목록이 반영됩니다.

---

🧱 5. 모든 타입은 명시적으로 지정

- Swagger에서 정확한 명세 생성을 위해, List, Map, Optional 등의 타입 파라미터는 반드시 명시
- 예: List<UserDto> → @Schema(...) private List<UserDto> users;

```java
@Schema(description = "사용자 리스트 응답 DTO")
public class UserListResponse {

    @Schema(description = "사용자 목록")
    private List<UserResponse> users;
}
```

| 지양 ❌ | 지향 ✅ |
| --- | --- |
| private List users; | private List<UserResponse> users; |
| private Map data; | private Map<String, Object> data; |
| private Optional name; | private Optional<String> name; (가능하면 Optional 사용 지양) |

제네릭 타입일 경우

```java
@RestController
@RequestMapping("/users")
public class UserController {

    @Operation(summary = "사용자 단건 조회")
    @ApiResponse(
        responseCode = "200",
        description = "사용자 조회 성공",
        content = @Content( // 클래스 명시
            mediaType = "application/json",
            schema = @Schema(implementation = ApiResponseUser.class)
        )
    )
    @GetMapping("/{id}")
    public ApiResponse<User> getUser(@PathVariable Long id) {
        User user = userService.findById(id);
        return new ApiResponse<>(true, user);
    }
}
```

---

🔒 8. 보안 고려사항

- 프로덕션 환경에서 /v3/api-docs 또는 Swagger UI를 오픈할 경우 반드시 접근 제한 필요

  - Spring Security로 특정 Role만 접근 허용
  - 또는 springdoc.swagger-ui.enabled=false 설정으로 UI 비활성화

---

🛠 9. 참고 링크

- [Springdoc 공식 GitHub](https://github.com/springdoc/springdoc-openapi)
- [springdoc-openapi-gradle-plugin 문서](https://github.com/springdoc/springdoc-openapi-gradle-plugin)
- [OpenAPI 3.0 스펙](https://swagger.io/specification/)

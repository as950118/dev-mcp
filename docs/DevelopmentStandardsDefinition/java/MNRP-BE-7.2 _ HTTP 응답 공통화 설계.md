# MNRP-BE-7.2 : HTTP 응답 공통화 설계

**페이지 ID**: 2107244748  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244748/MNRP-BE-7.2+HTTP  
**최종 수정**: 2025-08-13T10:01:07.289Z  
**작성자**: 최두영  
**경로**: MNRP-BE-7.2 : HTTP 응답 공통화 설계

---

none

# 5. 응답 공통화

## 5.1. 응답 양식

```json
{
  "success": boolean,
  "code": string(enum),
  "message": string,
  "data": {
    "type": string,
    "id": string,
    "name": string,
    "attributes": {},
    "linkedResources": {}
  },
  "pageInfo": {
    "page": integer,
    "size": integer,
    "totalCount": integer,
    "lastPage": boolean,
    "sort": {
      "empty": boolean,
      "sorted": boolean,
      "unsorted": boolean
    }
  },
  "timestamp": long,
  "requestPath": string
}
```

## 5.2. 응답 예시

```json
{
  "success": true,
  "code": "CIS-SUCCESS-000001",
  "message": "요청이 성공적으로 처리되었습니다.",
  "data": [{  # -> 데이터가 없다면 빈 배열로, null 안됨.
    "type": "instance", 
    "id": "1", 
    "name": "홍길동", 
    attributes: {}, 
    linkedResources: {} 
  }]
  "timestamp": 1704067200000,
  "requestPath": "/api/v1/users"
}
```

## **5.3. 필드 설명**

| 필드 | 타입 | 필수 | 설명 | 예시 |
| --- | --- | --- | --- | --- |
| `success` | boolean | `true` | 응답 성공 여부 | `true` |
| `code` | string | `true` | 비즈니스 코드 | `"CSL-CIS-SUCCESS-000001"` |
| `message` | string | `true` | 응답 메시지 | `"요청이 성공적으로 처리되었습니다."` |
| `data` | array | `true` | 응답 데이터 | `{`  `"id": 1,`   `"name": "홍길동",`  `"attributes": {},`  `"linkedResources" : {}`  `}` |
| `data.type` | string | `true` | 리소스의 유형 | 예: `instance`, `dashboard` |
| `data.id` | string | `true` | 리소스의 고유 ID |  |
| `data.name` | string | `true` | 리소스의 이름 | name이 별도로 존재하지 않는 리소스의 경우, id와 같은 값을 사용한다. |
| `data.attributes` | json | `true` (빈 json 가능) | 리소스의 구체적인 (하위) 속성들  (메타) | 개발자가 판단하여 구성. 내부는 key:value 형태로 자유로운 Json으로 표현하고, 이 부분은 API 문서를 통해 제공된다. |
| `data.attributes.related` | json | `true` (빈 json 가능) | 리소스와 관련된 다른 리소스들의 정보  (속성) | 기본적으로 “상위 리소스” 매핑 정보들을 넣는 것을 권장하나, 세부는 개발자가 판단하여 구성. 내부는 key:value 형태로 자유로운 Json으로 표현하고, 이 부분은 API 문서를 통해 제공한다. |
| `pageInfo` | json | `true` | 페이징 정보 | 페이징 시에만 포함합니다. pageInfo 포함시 하위 속성은 필수 |
| `pageInfo.page` | integer | `true` | 현재 페이지 | 기본값 0 |
| `pageInfo.size` | integer | `true` | 페이지 사이즈 | 기본값 20 |
| `pageInfo.totalCount` | integer | `true` | 총 데이터 개수 |  |
| `pageInfo.lastPage` | integer | `true` | 마지막 페이지 |  |
| `pageInfo.sort` | json | `true` | 정렬 |  |
| `pageInfo.sort.empty` | boolean | `true` | 정렬 없음 여부 | 정렬 조건이 비어 있는지 여부 (`true`면 정렬 조건 없음) |
| `pageInfo.sort.sorted` | boolean | `true` | 정렬 적용 여부 | 정렬이 적용되었는지 여부 (`true`면 정렬 조건 있음) |
| `pageInfo.sort.unsorted` | boolean | `true` | 정렬 미적용 여부 | 정렬이 적용되지 않았는지 여부 (`true`면 정렬 없음) |
| `timestamp` | long | `true` | 응답 시간 (ms) | `1704067200000` |
| `requestPath` | string | `false` | 요청 경로 | `"/api/v1/users"` |

- 정책 및 주의 사항

  - Client에 응답 시 data body 내에 “NULL” 값 허용 합니다.
  - data 내 array 데이터 없을 시 빈 배열 처리합니다.
  - data가 단건이여서 배열로 처리합니다.
  - 페이징 처리는 프론트엔드에서 진행하지만, 일부 기능에 따라 페이징을 요청합니다.
  - 위와 같은 이유로 PageInfo Nullable 가능합니다.
  - Swagger 표준 정책 반드시 준수합니다.

## 5.4. 코드

- 공통코드
```java
...
    @Getter
    @Builder
    @NoArgsConstructor(access = AccessLevel.PROTECTED)
    @AllArgsConstructor(access = AccessLevel.PROTECTED)
    @JsonInclude(JsonInclude.Include.ALWAYS)
    @Schema(description = "개별 리소스 정보")
    public static class Resource {

        @Schema(description = "리소스의 유형", example = "instance", required = true)
        private String type;

        @Schema(description = "리소스의 고유 ID", example = "inst-001", required = true)
        private String id;

        @Schema(description = "리소스의 이름 (name이 별도로 존재하지 않는 리소스의 경우, id와 같은 값을 사용)", example = "Web Server", required = true)
        private String name;

        @Schema(description = "리소스의 구체적인 (하위) 속성들 (빈 json 가능)", example = "{\"status\":\"running\",\"ip\":\"192.168.1.100\",\"cpu\":\"4\",\"memory\":\"8GB\"}", required = true)
        private Map<String, Object> attributes;

        @Schema(description = "리소스와 관련된 다른 리소스들의 정보 (빈 json 가능)", example = "{\"parent\":\"cluster-001\",\"network\":\"net-001\",\"securityGroup\":\"sg-001\"}", required = true)
        private Map<String, Object> linkedResources;

        /**
         * 리소스 생성 편의 메서드
         * @param type 리소스 타입
         * @param id 리소스 ID
         * @param name 리소스 이름
         * @return Resource 빌더
         */
        public static ResourceBuilder builder(String type, String id, String name) {
            return new ResourceBuilder()
                    .type(type)
                    .id(id)
                    .name(name != null ? name : id) // name이 null이면 id와 같은 값 사용
                    .attributes(Map.of()) // 기본 빈 맵
                    .linkedResources(Map.of()); // 기본 빈 맵
        }

        /**
         * 리소스 생성 편의 메서드 (name이 id와 같은 경우)
         * @param type 리소스 타입
         * @param id 리소스 ID
         * @return Resource 빌더
         */
        public static ResourceBuilder builder(String type, String id) {
            return builder(type, id, id);
        }
    }
...
```

---

# 6. 사용 예제

## 6.1. 성공 응답 예시

```java
// 기본 성공 응답
return CommonResponse.Response.ok(userData);

// 코드와 함께 함께
return CommonResponse.Response.ok(baseCode, userData);

// 리스트 응답
return CommonResponse.Response.ok(userList);

// 페이징 응답
return CommonResponse.PagingResponse.ok(page);
```


## 6.2. 에러 응답 예시

```java
// 기본 성공 응답
return CommonResponse.ErrorResponse.error(userData);

// 에러 코드와 함께 함께
return CommonResponse.ErrorResponse.error(baseCode, userData);
```

## 6.3. 컨트롤러 코드 예시

```java
@RestController
@RequestMapping("/api/v1/users")
public class UserController {

    @GetMapping("/{id}")
    public CommonResponse.Response<UserDto> getUser(@PathVariable Long id) {
        try {
            UserDto user = userService.getUser(id);
            return ResponseEntity.ok(StandardResponse.success(user));
        } catch (UserNotFoundException e) {
            return CommonResponse.ErrorResponse.error("사용자 ID " + id + "를 찾을 수 없습니다.");
        }
    }

    @GetMapping
    public CommonResponse.Response<List<UserDto>> getUsers(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "10") int size) {
        Page<UserDto> userPage = userService.getUsers(page, size);
        return CommonResponse.Response.success(userPage);
    }
}
```

---

# 7. 변경 가이드

## 7.1. 기존 응답 구조 변경

```json
// 기존 응답
status code : 200, 400, 500 ..
body : 
{
  "data": {...},
  "message": "success"
}

// 새로운 응답
status code : 200
{
  "success": true,
  "code": "CIS-SUCCESS-000001",
  "message": "요청이 성공적으로 처리되었습니다.",
  "data": {...},
  "timestamp": 1704067200000
}
```

## 7.2. 컨트롤러 변경

```java
// 기존 코드
@GetMapping("/{id}")
public ResponseEntity<UserDto> getUser(@PathVariable Long id) {
    UserDto user = userService.getUser(id);
    return ResponseEntity.ok(user);
}

// 새로운 코드
@GetMapping("/{id}")
public CommonResponse.Response<UserDto> getUser(@PathVariable Long id) {
    UserDto user = userService.getUser(id);
    return CommonResponse.Response.success(user);
}
```

## 7.3. 클라이언트 변경

```javascript
// 기존 코드
fetch('/api/v1/users/1')
  .then(response => response.json())
  .then(data => console.log(data));

// 새로운 코드
fetch('/api/v1/users/1')
  .then(response => response.json())
  .then(response => {
    if (response.success) {
      console.log(response.data);
    } else {
      console.error(response.message);
    }
  });
``

---

# 8. 모범 사례 가이드

## 8.1. 응답 메시지 작성

메시지 작성시에는 명확한 상세한 이유 및 다국어를 위해 코드를 필요로 합니다

```java
// 좋은 예시
CommonResponse.Response.ok(data, GENERAL_SUCCESS);
CommonResponse.Response.error(GENERAL_ERROR);

// 피해야 할 예시
CommonResponse.Response.ok(data, "OK");
CommonResponse.Response.error("Error");
```

## 8.2. 에러 처리

```java
@ExceptionHandler(UserNotFoundException.class)
public ResponseEntity<StandardResponse<Void>> handleUserNotFound(UserNotFoundException e) {
    return CommonResponse.ErrorResponse.error("사용자를 찾을 수 없습니다: " + e.getMessage());
}
```


## 8.3. 페이징 처리

```java
@GetMapping
public ResponseEntity<StandardResponse<List<UserDto>>> getUsers(
        @RequestParam(defaultValue = "0") int page,
        @RequestParam(defaultValue = "10") int size,
        @RequestParam(defaultValue = "id") String sortBy) {
    
    Pageable pageable = PageRequest.of(page, size, Sort.by(sortBy));
    Page<UserDto> userPage = userService.getUsers(pageable);
    
    return CommonResponse.PagingResponse.success(userPage);
}
```

---

# 9. 추가 사항

## 9.1. 테스트 코드

```java
@Test
public void testSuccessResponse() {
    UserDto user = new UserDto(1L, "홍길동");
    CommonResponse.Response<UserDto> response = CommonResponse.Respons.success(user);
    
    assertTrue(response.getSuccess());
    assertEquals("200", response.getcode());
    assertEquals("요청이 성공적으로 처리되었습니다.", response.getMessage());
    assertEquals(user, response.getData());
}
```

## 9.2. 다국어 처리

다국어 표준 정책에 따라 변경

이해 편의상 enum으로 표현했으나, 실제는 db로 관리되며, 데이터에 대한 추상화 인터페이스 제공

```java
// 향후 다국어 처리 예시, 혹은 DB로 관리
public enum ErrorCode {
  ...
    BAD_REQUEST_ERROR("CIS-ERR-011", BAD_REQUEST, "잘못된 요청입니다.", "error.bad.request"),
    // messageKey를 추가하여 다국어 처리 가능
  ...
}
```
```java
package com.okestro.common.enums;

/**
 * 공통 코드 기본 인터페이스
 * 각 모듈에서 이 인터페이스를 구현하여 성공/에러 코드를 확장 가능
 */
public interface BaseCode {
    
    /**
     * 코드 반환
     * @return 코드 문자열 (예: CIS-ERR-001, CIS-SUCCESS-001)
     */
    String getCode();
    
    /**
     * 메시지 반환
     * @return 메시지
     */
    String getMessage();
    
    /**
     * 모듈명 반환
     * @return 모듈명 (예: CIS, MON, AUTH 등)
     */
    String getModule();
    
    /**
     * 코드 타입 반환
     * @return 코드 타입 (SUCCESS, ERROR)
     */
    CodeType getCodeType();
    
    /**
     * 코드 타입 열거형
     */
    enum CodeType {
        SUCCESS,
        ERROR
    }
} 
```

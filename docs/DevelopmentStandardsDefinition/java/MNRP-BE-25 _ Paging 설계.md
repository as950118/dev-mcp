# MNRP-BE-25 : Paging 설계

**페이지 ID**: 2107245572  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245572/MNRP-BE-25+Paging  
**최종 수정**: 2025-08-13T10:03:59.092Z  
**작성자**: 최두영  
**경로**: MNRP-BE-25 : Paging 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |
|  | 2025.07.24 | 워크플로우 다이어그램 |
|  | 2025.07.24 | 기본 paging 데이터 |
|  | 2025.08.13 | pageable config에 대한 상수 처리 |

none

# 1. 개요

Spring Data의 `Pageable` 객체를 직접 사용하여 페이징을 구현하는 방법을 설명합니다.

이 방법은 Spring Data의 표준 방식을 따르며, 별도의 DTO 없이 바로 `Pageable`을 사용할 수 있습니다.

MermaidsequenceDiagram
autonumber
participant Client
participant Controller as Controller (Interface Layer)
participant Service as Application Service
participant Domain as Domain Model
participant Repository as Repository
participant Entity as Entity
Client->>Controller: HTTP 요청 (page, size, sort)
Controller->>Service: 요청 위임(Pageable 전달)
Service->>Repository: 도메인 조회 요청(Pageable 포함)
Repository->>Entity: DB 조회(JPA 실행)
Entity-->>Repository: Page<Entity>
Repository->>Domain: Entity → Domain 매핑
Domain-->>Service: Page<Domain>
Service-->>Controller: Page<Domain> or 커스텀 응답
Controller-->>Client: JSON 응답 (페이징 포함)

---

# 2. 컨트롤러에서 Pageable 직접 사용

기본적으로 **page**는 **0**부터 시작합니다.
**size**는 **20**입니다.
**sort**은 **생성시간**을 **내림차순**으로 합니다.

## 2.1 기본 Pageable 사용

```java
@RestController
@RequestMapping("/api/dashboards")
@RequiredArgsConstructor
public class DashboardController {
    
    private final DashboardService dashboardService;
    
    @GetMapping
    public ResponseEntity<Page<Dashboard>> getDashboards(
            @PageableDefault(
                page = 0,
                size = 20,
                sort = "createdAt",
                direction = Sort.Direction.DESC
            ) @ParameterObject Pageable pageable) {
        
        Page<Dashboard> dashboards = dashboardService.getDashboards(pageable);
        return ResponseEntity.ok(dashboards);
    }
}
```

## 2.2 검색 조건과 함께 사용

```java
@GetMapping("/search")
public ResponseEntity<Page<Dashboard>> searchDashboards(
        @PageableDefault(
            page = 0,
            size = 20,
            sort = "createdAt",
            direction = Sort.Direction.DESC
        ) @ParameterObject Pageable pageable,
        @RequestParam(required = false) String keyword,
        @RequestParam(required = false) String author,
        @RequestParam(required = false) String boardType) {
    
    Page<Dashboard> dashboards = dashboardService.searchDashboards(
        pageable, keyword, author, boardType);
    return ResponseEntity.ok(dashboards);
} 
```

## 2.3 필터 조건과 함께 사용

```java
@GetMapping("/filter")
public ResponseEntity<Page<Dashboard>> filterDashboards(
        @PageableDefault(
            page = 0,
            size = 20,
            sort = "createdAt",
            direction = Sort.Direction.DESC
        ) @ParameterObject Pageable pageable,
        @RequestParam Map<String, String> filters) {
    
    Page<Dashboard> dashboards = dashboardService.filterDashboards(pageable, filters);
    return ResponseEntity.ok(dashboards);
}
```

---

# 3. 서비스 레이어 구현

## 3.1 기본 페이징 서비스

```java
@Service
@Transactional(readOnly = true)
@RequiredArgsConstructor
public class DashboardService {
    
    private final DashboardRepository dashboardRepository;
    
    public Page<Dashboard> getDashboards(Pageable pageable) {
        return dashboardRepository.findAll(pageable);
    }
    
    public Page<Dashboard> searchDashboards(
            Pageable pageable, 
            String keyword, 
            String author, 
            String boardType) {
        
        Specification<Dashboard> spec = Specification.where(null);
        
        if (StringUtils.hasText(keyword)) {
            spec = spec.and((root, query, cb) -> 
                cb.or(
                    cb.like(cb.lower(root.get("subject")), "%" + keyword.toLowerCase() + "%"),
                    cb.like(cb.lower(root.get("description")), "%" + keyword.toLowerCase() + "%")
                )
            );
        }
        
        if (StringUtils.hasText(author)) {
            spec = spec.and((root, query, cb) -> 
                cb.like(cb.lower(root.get("author")), "%" + author.toLowerCase() + "%")
            );
        }
        
        if (StringUtils.hasText(boardType)) {
            spec = spec.and((root, query, cb) -> 
                cb.equal(root.get("boardType"), boardType)
            );
        }
        
        return dashboardRepository.findAll(spec, pageable);
    }
    
    public Page<Dashboard> filterDashboards(Pageable pageable, Map<String, String> filters) {
        Specification<Dashboard> spec = Specification.where(null);
        
        filters.forEach((key, value) -> {
            if (StringUtils.hasText(value)) {
                spec = spec.and((root, query, cb) -> 
                    cb.like(cb.lower(root.get(key)), "%" + value.toLowerCase() + "%")
                );
            }
        });
        
        return dashboardRepository.findAll(spec, pageable);
    }
}
```

## 3.2 Repository 구현

```java
@Repository
public interface DashboardRepository extends JpaRepository<Dashboard, Long>, JpaSpecificationExecutor<Dashboard> {
    
    Page<Dashboard> findAll(Pageable pageable);
    
    @Query("SELECT d FROM Dashboard d WHERE " +
           "(:keyword IS NULL OR LOWER(d.subject) LIKE LOWER(CONCAT('%', :keyword, '%')) OR " +
           "LOWER(d.description) LIKE LOWER(CONCAT('%', :keyword, '%'))) AND " +
           "(:author IS NULL OR LOWER(d.author) LIKE LOWER(CONCAT('%', :author, '%'))) AND " +
           "(:boardType IS NULL OR d.boardType = :boardType)")
    Page<Dashboard> findBySearchConditions(
            @Param("keyword") String keyword,
            @Param("author") String author,
            @Param("boardType") String boardType,
            Pageable pageable);
}
```

---

# 4. 커스텀 Pageable 설정

## 4.1 Pageable 설정 클래스

```java
@Configuration
public class PageableConfig {
    @Value("${pageable.max_page_size:10}")
    private int MAX_PAGE_SIZE;
    @Value("${pageable.page_size:10}")
    private int PAGE_SIZE;
    @Value("${pageable.one_indexed_parameters:10}")
    private int ONE_INDEXED_PARAMETERS;

    @Bean
    public PageableHandlerMethodArgumentResolver pageableResolver() {
        PageableHandlerMethodArgumentResolver resolver = new PageableHandlerMethodArgumentResolver();
        
        resolver.setMaxPageSize(MAX_PAGE_SIZE);
        resolver.setPageSize(PAGE_SIZE);
        resolver.setOneIndexedParameters(ONE_INDEXED_PARAMTERS);
        
        return resolver;
    }
} 
```

## 4.2 커스텀 Pageable 어노테이션

```java
@Target(ElementType.PARAMETER)
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface CustomPageable {
    
    int page() default 0;
    int size() default 20;
    String[] sort() default {};
    Sort.Direction direction() default Sort.Direction.DESC;
} 
```

---

# 5. 응답 형식

## 5.1 페이징 응답 DTO

```java
@Data
    @Builder
    @JsonInclude(JsonInclude.Include.ALWAYS)
    @Schema(description = "페이지네이션 응답 포맷")
    public static class PagingResponse<T> {

        @Schema(description = "응답 성공 여부", example = "true")
        private Boolean success;

        @Schema(description = "비즈니스 상태 코드", example = "MSTR-SUCCESS-001")
        private String statusCode;

        @Schema(description = "응답 메시지", example = "요청이 성공적으로 처리되었습니다.")
        private String message;

        @Schema(description = "응답 데이터")
        private T data;

        @Schema(description = "페이징 관련 정보")
        private PageInfo pageInfo;

        @Schema(description = "응답 시간 (UTC timestamp in milliseconds)", example = "1704067200000")
        private Long timestamp;

        @Schema(description = "요청 경로", example = "/api/v1/users")
        private String requestPath;

        // 페이지네이션 성공 응답 생성 메서드들
        public static <T> PagingResponse<List<T>> success(Page<T> page) {
            return PagingResponse.<List<T>>builder()
                .success(true)
                .statusCode(SuccessCode.LIST_SEARCH_SUCCESS.getSuccessCode())
                .message(SuccessCode.LIST_SEARCH_SUCCESS.getMessage())
                .data(page.getContent())
                .pageInfo(PageInfo.from(page))
                .timestamp(Instant.now().toEpochMilli())
                .build();
        }

        public static <T> PagingResponse<List<T>> success(Page<T> page, SuccessCode successCode) {
            return PagingResponse.<List<T>>builder()
                .success(true)
                .statusCode(successCode.getSuccessCode())
                .message(successCode.getMessage())
                .data(page.getContent())
                .pageInfo(PageInfo.from(page))
                .timestamp(Instant.now().toEpochMilli())
                .build();
        }

        public static <T> PagingResponse<List<T>> success(List<T> data, PageInfo pageInfo) {
            return PagingResponse.<List<T>>builder()
                    .success(true)
                    .statusCode(SuccessCode.LIST_SEARCH_SUCCESS.getSuccessCode())
                    .message(SuccessCode.LIST_SEARCH_SUCCESS.getMessage())
                    .data(data)
                    .pageInfo(pageInfo)
                    .timestamp(Instant.now().toEpochMilli())
                    .build();
        }

        // 에러 응답 생성 메서드들
        public static <T> PagingResponse<T> error(ErrorCode errorCode) {
            return PagingResponse.<T>builder()
                .success(false)
                .statusCode(errorCode.getErrorCode())
                .message(errorCode.getMessage())
                .timestamp(Instant.now().toEpochMilli())
                .build();
        }

        public static <T> PagingResponse<T> error(ErrorCode errorCode, String requestPath) {
            return PagingResponse.<T>builder()
                .success(false)
                .statusCode(errorCode.getErrorCode())
                .message(errorCode.getMessage())
                .requestPath(requestPath)
                .timestamp(Instant.now().toEpochMilli())
                .build();
        }
    }
```

## 5.2 컨트롤러에서 커스텀 응답 사용

```java
  @GetMapping("/api/dashboards")
  public CommonResponse.PagingResponse<List<NetAppDiskMetaDTO>> getDashboards(
    @PageableDefault(
          page = 0,
          size = Integer.MAX_VALUE,
          sort = "createdAt",
          direction = Direction.DESC
      ) @ParameterObject Pageable pageable
  ) {
    return CommonResponse.PagingResponse.success(dashboardService.getDashboards(pageable));
  }
```

---

# 6. URL 파라미터 예시

## 6.1 기본 페이징
```
GET /api/dashboards?page=0&size=10&sort=createdAt,desc
```

## 6.2 다중 정렬
```
GET /api/dashboards?page=0&size=10&sort=createdAt,desc&sort=subject,asc
```

## 6.3 검색과 함께
```
GET /api/dashboards/search?page=0&size=10&sort=createdAt,desc&keyword=테스트&author=홍길동
```

## 6.4 필터와 함께
```
GET /api/dashboards/filter?page=0&size=10&sort=createdAt,desc&filters[useYn]=Y&filters[boardType]=DEFAULT
```

---

# 7. 장점

1. **Spring Data 표준**
2. **간단한 구현**
3. **자동 파라미터 바인딩**
4. **유연한 정렬**
5. **기본값 설정**

# 8. 주의사항

1. **0-based 인덱싱**
2. **파라미터 이름 고정**
3. **정렬 형식 명확히**
4. **최대 페이지 크기 주의**

# MNRP-BE-12.1 : 날짜/공통 설계

**페이지 ID**: 2107245728  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245728/MNRP-BE-12.1  
**최종 수정**: 2025-08-13T10:01:17.203Z  
**작성자**: 최두영  
**경로**: MNRP-BE-12.1 : 날짜/공통 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.21 | 초안 작성 |
|  |  |  |

none

## 1. 목적

이 설계를 통해 시스템 전체에서 일관된 TIMESTAMP 처리가 가능하며, 각 도메인에서 재사용할 수 있는 공통 기능을 제공합니다.

## 2. 핵심 인터페이스 설계

### 2.1 TimestampConverter 인터페이스

```java
/**
 * TIMESTAMP 변환기 인터페이스
 * 다양한 시간 객체를 TIMESTAMP로 변환하는 기능을 제공
 */
public interface TimestampConverter {
    
    /**
     * LocalDateTime을 밀리초 TIMESTAMP로 변환
     * @param localDateTime 변환할 LocalDateTime
     * @return 밀리초 단위 TIMESTAMP
     */
    Long toTimestamp(LocalDateTime localDateTime);
    
    /**
     * ZonedDateTime을 밀리초 TIMESTAMP로 변환
     * @param zonedDateTime 변환할 ZonedDateTime
     * @return 밀리초 단위 TIMESTAMP
     */
    Long toTimestamp(ZonedDateTime zonedDateTime);
    
    /**
     * 밀리초 TIMESTAMP를 LocalDateTime으로 변환
     * @param timestamp 밀리초 단위 TIMESTAMP
     * @return LocalDateTime
     */
    LocalDateTime toLocalDateTime(Long timestamp);
    
    /**
     * 밀리초 TIMESTAMP를 ZonedDateTime으로 변환
     * @param timestamp 밀리초 단위 TIMESTAMP
     * @param zoneId 타임존 ID
     * @return ZonedDateTime
     */
    ZonedDateTime toZonedDateTime(Long timestamp, ZoneId zoneId);
    
    /**
     * 현재 시간을 밀리초 TIMESTAMP로 반환
     * @return 현재 시간의 밀리초 단위 TIMESTAMP
     */
    Long getCurrentTimestamp();
}
```

### 2.2 TimestampFormatter 인터페이스

```java
/**
 * TIMESTAMP 포맷터 인터페이스
 * TIMESTAMP를 다양한 형식의 문자열로 변환하는 기능을 제공
 */
public interface TimestampFormatter {
    
    /**
     * 밀리초 TIMESTAMP를 로그용 포맷으로 변환 (yyyyMMdd_HHmmss)
     * @param timestamp 밀리초 단위 TIMESTAMP
     * @return 로그용 포맷 문자열
     */
    String toLogFormat(Long timestamp);
    
    /**
     * 밀리초 TIMESTAMP를 사용자 화면용 포맷으로 변환 (yyyy-MM-dd HH:mm:ss)
     * @param timestamp 밀리초 단위 TIMESTAMP
     * @param zoneId 타임존 ID
     * @return 사용자 화면용 포맷 문자열
     */
    String toDisplayFormat(Long timestamp, ZoneId zoneId);
    
    /**
     * 밀리초 TIMESTAMP를 파일명용 포맷으로 변환 (yyyyMMdd_HHmmss)
     * @param timestamp 밀리초 단위 TIMESTAMP
     * @return 파일명용 포맷 문자열
     */
    String toFileNameFormat(Long timestamp);
}
```

### 2.3 TimestampValidator 인터페이스

```java
/**
 * TIMESTAMP 검증기 인터페이스
 * TIMESTAMP 값의 유효성을 검증하는 기능을 제공
 */
public interface TimestampValidator {
    
    /**
     * TIMESTAMP 값이 유효한지 검증
     * @param timestamp 검증할 TIMESTAMP
     * @return 유효성 여부
     */
    boolean isValid(Long timestamp);
    
    /**
     * TIMESTAMP 값이 유효한 범위 내에 있는지 검증
     * @param timestamp 검증할 TIMESTAMP
     * @param minTimestamp 최소 TIMESTAMP
     * @param maxTimestamp 최대 TIMESTAMP
     * @return 유효성 여부
     */
    boolean isValidRange(Long timestamp, Long minTimestamp, Long maxTimestamp);
    
    /**
     * TIMESTAMP 값이 미래 시간인지 검증
     * @param timestamp 검증할 TIMESTAMP
     * @return 미래 시간 여부
     */
    boolean isFuture(Long timestamp);
    
    /**
     * TIMESTAMP 값이 과거 시간인지 검증
     * @param timestamp 검증할 TIMESTAMP
     * @return 과거 시간 여부
     */
    boolean isPast(Long timestamp);
}
```

## 3. DTO 설계

### 3.1 TimestampRequestDto

```java
/**
 * TIMESTAMP 요청 DTO
 * 클라이언트로부터 받는 TIMESTAMP 기반 요청 데이터
 */
public class TimestampRequestDto {
    
    @NotNull(message = "시작 시간은 필수입니다")
    @Min(value = 0, message = "시작 시간은 0 이상이어야 합니다")
    private Long fromTimestamp;
    
    @NotNull(message = "종료 시간은 필수입니다")
    @Min(value = 0, message = "종료 시간은 0 이상이어야 합니다")
    private Long toTimestamp;
    
    // 생성자, getter, setter, toString
}
```

### 3.2 TimestampResponseDto

```java
/**
 * TIMESTAMP 응답 DTO
 * 클라이언트에게 반환하는 TIMESTAMP 기반 응답 데이터
 */
public class TimestampResponseDto {
    
    private Long createdAt;
    private Long updatedAt;
    private Long deletedAt;
    
    // 생성자, getter, setter, toString
}
```

## 4. 상수 정의

```java
/**
 * TIMESTAMP 관련 상수
 */
public class TimestampConstants {
    
    // 최소/최대 TIMESTAMP 값
    public static final Long MIN_TIMESTAMP = 0L;
    public static final Long MAX_TIMESTAMP = 9999999999999L;
    
    // 포맷 패턴
    public static final String LOG_FORMAT_PATTERN = "yyyyMMdd_HHmmss";
    public static final String DISPLAY_FORMAT_PATTERN = "yyyy-MM-dd HH:mm:ss";
    public static final String FILE_NAME_FORMAT_PATTERN = "yyyyMMdd_HHmmss";
    
    // 기본 타임존
    public static final ZoneId DEFAULT_ZONE_ID = ZoneId.of("Asia/Seoul");
    public static final ZoneId UTC_ZONE_ID = ZoneId.of("UTC");
    
    // 에러 메시지
    public static final String INVALID_TIMESTAMP_MESSAGE = "유효하지 않은 TIMESTAMP 값입니다";
    public static final String FUTURE_TIMESTAMP_MESSAGE = "미래 시간은 허용되지 않습니다";
    public static final String PAST_TIMESTAMP_MESSAGE = "과거 시간은 허용되지 않습니다";
}
```

## 5. 구현체 예시

### 5.1 TimestampConverterImpl

```java
/**
 * TIMESTAMP 변환기 구현체
 */
@Component
public class TimestampConverterImpl implements TimestampConverter {
    
    @Override
    public Long toTimestamp(LocalDateTime localDateTime) {
        if (localDateTime == null) {
            return null;
        }
        return localDateTime.atZone(ZoneId.systemDefault()).toInstant().toEpochMilli();
    }
    
    @Override
    public Long toTimestamp(ZonedDateTime zonedDateTime) {
        if (zonedDateTime == null) {
            return null;
        }
        return zonedDateTime.toInstant().toEpochMilli();
    }
    
    @Override
    public LocalDateTime toLocalDateTime(Long timestamp) {
        if (timestamp == null || !isValidTimestamp(timestamp)) {
            throw new IllegalArgumentException("유효하지 않은 TIMESTAMP 값입니다: " + timestamp);
        }
        return Instant.ofEpochMilli(timestamp)
                .atZone(ZoneId.systemDefault())
                .toLocalDateTime();
    }
    
    @Override
    public ZonedDateTime toZonedDateTime(Long timestamp, ZoneId zoneId) {
        if (timestamp == null || !isValidTimestamp(timestamp)) {
            throw new IllegalArgumentException("유효하지 않은 TIMESTAMP 값입니다: " + timestamp);
        }
        return Instant.ofEpochMilli(timestamp).atZone(zoneId);
    }
    
    @Override
    public Long getCurrentTimestamp() {
        return System.currentTimeMillis();
    }
    
    private boolean isValidTimestamp(Long timestamp) {
        return timestamp != null && timestamp >= 0 && timestamp <= TimestampConstants.MAX_TIMESTAMP;
    }
}
```

### 5.2 TimestampFormatterImpl

```java
/**
 * TIMESTAMP 포맷터 구현체
 */
@Component
public class TimestampFormatterImpl implements TimestampFormatter {
    
    private final DateTimeFormatter logFormatter = DateTimeFormatter.ofPattern(TimestampConstants.LOG_FORMAT_PATTERN);
    private final DateTimeFormatter displayFormatter = DateTimeFormatter.ofPattern(TimestampConstants.DISPLAY_FORMAT_PATTERN);
    private final DateTimeFormatter fileNameFormatter = DateTimeFormatter.ofPattern(TimestampConstants.FILE_NAME_FORMAT_PATTERN);
    
    @Override
    public String toLogFormat(Long timestamp) {
        if (timestamp == null) {
            return null;
        }
        LocalDateTime localDateTime = Instant.ofEpochMilli(timestamp)
                .atZone(ZoneId.systemDefault())
                .toLocalDateTime();
        return localDateTime.format(logFormatter);
    }
    
    @Override
    public String toDisplayFormat(Long timestamp, ZoneId zoneId) {
        if (timestamp == null) {
            return null;
        }
        ZonedDateTime zonedDateTime = Instant.ofEpochMilli(timestamp).atZone(zoneId);
        return zonedDateTime.format(displayFormatter);
    }
    
    @Override
    public String toFileNameFormat(Long timestamp) {
        if (timestamp == null) {
            return null;
        }
        LocalDateTime localDateTime = Instant.ofEpochMilli(timestamp)
                .atZone(ZoneId.systemDefault())
                .toLocalDateTime();
        return localDateTime.format(fileNameFormatter);
    }
}
```

### 5.3 TimestampValidatorImpl

```java
/**
 * TIMESTAMP 검증기 구현체
 */
@Component
public class TimestampValidatorImpl implements TimestampValidator {
    
    @Override
    public boolean isValid(Long timestamp) {
        if (timestamp == null) {
            return false;
        }
        return timestamp >= TimestampConstants.MIN_TIMESTAMP && 
               timestamp <= TimestampConstants.MAX_TIMESTAMP;
    }
    
    @Override
    public boolean isValidRange(Long timestamp, Long minTimestamp, Long maxTimestamp) {
        if (!isValid(timestamp)) {
            return false;
        }
        return timestamp >= minTimestamp && timestamp <= maxTimestamp;
    }
    
    @Override
    public boolean isFuture(Long timestamp) {
        if (!isValid(timestamp)) {
            return false;
        }
        return timestamp > System.currentTimeMillis();
    }
    
    @Override
    public boolean isPast(Long timestamp) {
        if (!isValid(timestamp)) {
            return false;
        }
        return timestamp < System.currentTimeMillis();
    }
}
```

## 6. 클래스 다이어그램

2100202502969320075650301제목 없는 다이어그램-1753357900212.drawio22https://okestro.atlassian.net/wiki제목 없는 다이어그램-1753357900212.drawio06561027

## 7. 사용 예시

### 7.1 Controller에서 사용

```java
@RestController
@RequestMapping("/api/v1/domainA")
public class DomainAController {
    
    @Autowired
    private TimestampConverter timestampConverter;
    
    @Autowired
    private TimestampValidator timestampValidator;
    
    @PostMapping("/search")
    public ResponseEntity<ApiResponse<List<DomainAResponseDto>>> search(
            @Valid @RequestBody TimestampRequestDto requestDto) {
        
        // TIMESTAMP 검증
        if (!timestampValidator.isValidRange(
                requestDto.getFromTimestamp(), 
                requestDto.getToTimestamp())) {
            throw new IllegalArgumentException("유효하지 않은 시간 범위입니다");
        }
        
        // 비즈니스 로직 처리
        List<DomainA> results = domainAService.searchByTimestamp(
                requestDto.getFromTimestamp(), 
                requestDto.getToTimestamp());
        
        // 응답 변환
        List<DomainAResponseDto> responseDtos = results.stream()
                .map(this::convertToResponseDto)
                .collect(Collectors.toList());
        
        return ResponseEntity.ok(ApiResponse.success(responseDtos));
    }
    
    private DomainAResponseDto convertToResponseDto(DomainA domainA) {
        return DomainAResponseDto.builder()
                .id(domainA.getId())
                .name(domainA.getName())
                .createdAt(timestampConverter.toTimestamp(domainA.getCreatedAt()))
                .updatedAt(timestampConverter.toTimestamp(domainA.getUpdatedAt()))
                .build();
    }
}
```

### 7.2 Service에서 사용

```java
@Service
public class DomainAServiceImpl implements DomainAService {
    
    @Autowired
    private TimestampConverter timestampConverter;
    
    @Autowired
    private TimestampFormatter timestampFormatter;
    
    @Override
    public List<DomainA> searchByTimestamp(Long fromTimestamp, Long toTimestamp) {
        
        // TIMESTAMP를 LocalDateTime으로 변환
        LocalDateTime fromDateTime = timestampConverter.toLocalDateTime(fromTimestamp);
        LocalDateTime toDateTime = timestampConverter.toLocalDateTime(toTimestamp);
        
        // 리포지토리 조회
        List<DomainA> results = domainARepository.findByCreatedAtBetween(fromDateTime, toDateTime);
        
        // 로그 출력
        log.info("도메인 A 검색 완료: {} ~ {}, 결과: {}건", 
                timestampFormatter.toLogFormat(fromTimestamp),
                timestampFormatter.toLogFormat(toTimestamp),
                results.size());
        
        return results;
    }
    
    @Override
    public DomainA create(DomainACreateRequestDto requestDto) {
        
        // 현재 시간을 TIMESTAMP로 설정
        Long currentTimestamp = timestampConverter.getCurrentTimestamp();
        LocalDateTime currentDateTime = timestampConverter.toLocalDateTime(currentTimestamp);
        
        DomainA domainA = DomainA.builder()
                .name(requestDto.getName())
                .description(requestDto.getDescription())
                .createdAt(currentDateTime)
                .updatedAt(currentDateTime)
                .build();
        
        return domainARepository.save(domainA);
    }
}
```

## 8. 테스트 코드 예시

```java
@ExtendWith(MockitoExtension.class)
class TimestampConverterImplTest {
    
    @InjectMocks
    private TimestampConverterImpl timestampConverter;
    
    @Test
    @DisplayName("LocalDateTime을 TIMESTAMP로 변환 성공")
    void toTimestamp_WithLocalDateTime_Success() {
        // given
        LocalDateTime localDateTime = LocalDateTime.of(2025, 7, 9, 14, 20, 0);
        
        // when
        Long timestamp = timestampConverter.toTimestamp(localDateTime);
        
        // then
        assertThat(timestamp).isNotNull();
        assertThat(timestamp).isPositive();
    }
    
    @Test
    @DisplayName("유효하지 않은 TIMESTAMP로 LocalDateTime 변환 시 예외 발생")
    void toLocalDateTime_WithInvalidTimestamp_ThrowsException() {
        // given
        Long invalidTimestamp = -1L;
        
        // when & then
        assertThatThrownBy(() -> timestampConverter.toLocalDateTime(invalidTimestamp))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("유효하지 않은 TIMESTAMP 값입니다");
    }
}
```

## 9. 설정

### 9.1 application.yml 설정

```yml
# TIMESTAMP 관련 설정
timestamp:
  # 기본 타임존
  default-zone-id: Asia/Seoul
  # 최대 TIMESTAMP 값
  max-timestamp: 9999999999999
  # 로그 포맷
  log-format: yyyyMMdd_HHmmss
  # 화면 표시 포맷
  display-format: yyyy-MM-dd HH:mm:ss
```

# MNRP-BE-27 : ID Generation 설계

**페이지 ID**: 2107245626  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245626/MNRP-BE-27+ID+Generation  
**최종 수정**: 2025-08-13T10:04:05.629Z  
**작성자**: 최두영  
**경로**: MNRP-BE-27 : ID Generation 설계

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.07.21 |  |
|  | 2025.07.24 | 생성되는 ID 목록 변경 |
|  |  |  |

none

## 1. 개요

비즈니스 요구사항에 따른 데이터 추적 및 히스토리 관리의 필요성을 해결하기 위해 체계적인 ID 생성 규칙과 추적 아키텍처를 설계하고, 이를 통해 데이터 변경 이력 및 연관성을 효과적으로 관리할 수 있는 프레임워크를 정립하였습니다.

## 2. ID Generation 아키텍처

2100200736866920073357451ID\_Generation아키텍처.drawio44https://okestro.atlassian.net/wikiID\_Generation아키텍처.drawio01010320

## 3. ID 생성 규칙 및 제약사항

- Egov Gen (전자 정부 표준프레임워크) 를 기준으로 Tag 기반 ID 생성
- 각각 마다 사이즈 기준 필요

java

```java
public class IdGenerationConfig {
    public static final int LANGUGAE_MAX_LENGTH = 2;         // GO, JV (최대 2자)
    public static final int SERVICE_USER_MAX_LENGTH = 10;    // PTL, SYS (최대 3자)
    public static final int SERVICE_NAME_MAX_LENGTH = 30;    // CMP-ACI-COLLECTOR (최대 30자)  
    public static final int RESOURCE_TYPE_MAX_LENGTH = 10;   // MEMBER (최대 10자)
    public static final int ULID = 26;                       // 01ARZ3NDEKTSV4RRFFQ69G5FAV (고정 26자)
    
    // 전체 ID 최대 길이: 2+1+10+1+30+1+10+1+26 = 75자 (구분자 포함)
    public static final int TOTAL_MAX_LENGTH = 75;
}
```

## 4. ID 순서

- 예시 : JV(언어구분)-SYS(서비스유저)-USR(서비스명)-MEMBER(리소스타입)-ULID

## 5. 표준 프레임워크 기준

### 1. 2단계 ID 생성 구조

- 1단계 : 기본 정보로 ID 생성 요청
- 2단계 : 생성된 ID와 함께 상세 정보 전달

java

```java
@Service
public class UserService {
    
    @Autowired
    private IdSequenceGenerationService idSequenceService;
    
    public User createUser(CreateUserRequest request) {
        // 1단계: ID 생성만 요청 (기본 정보만)
        IdGenerationRequest idRequest = IdGenerationRequest.builder()
                .serviceUser("ADMIN")
                .service("USR")
                .resourceType("MEMBER")
                .build();
        
        // ID 생성 서비스에서 ID만 받음
        String userId = idSequenceService.generateId(idRequest);
        // 결과: ADMIN-USR-MEMBER-20250722-000001
        
        // 2단계: 생성된 ID와 함께 상세 정보 전달
        IdMetadataRequest metadataRequest = IdMetadataRequest.builder()
                .id(userId)
                .project("ecommerce")
                .owner("user-team")
                .region("kr-seoul")
                .version("v1")
                .businessContext("신규 회원 가입")
                .createdBy(getCurrentUser())
                .additionalTags(Map.of(
                    "memberType", request.getMemberType(),
                    "signupChannel", request.getSignupChannel()
                ))
                .build();
        
        // ID 생성 서비스에 상세 정보 저장 요청
        idSequenceService.saveIdMetadata(metadataRequest);
        
        // 3. 실제 비즈니스 엔티티 생성
        User user = User.builder()
                .id(userId)
                .name(request.getName())
                .email(request.getEmail())
                .build();
        
        return userRepository.save(user);
    }
}
```
### 2. ID Sequence 생성 서비스

java

```java
// 2. ID Sequence 생성 서비스

@Service
public class IdSequenceGenerationService {
    
    @Autowired
    private IdMetadataRepository idMetadataRepository;
    
    @Autowired
    private EgovIdGnrService egovIdService; // 전자정부 ID 생성
    
    // 1단계: ID만 생성해서 반환
    public String generateId(IdGenerationRequest request) {
        // 전자정부 방식으로 ID 생성
        String prefix = buildPrefix(request);
        String id = egovIdService.getNextStringId(prefix);
        
        // 기본 정보만 임시 저장 (상세 정보는 나중에)
        IdMetadata basicMetadata = IdMetadata.builder()
                .id(id)
                .serviceUser(request.getServiceUser())
                .serviceCode(request.getService())
                .resourceType(request.getResourceType())
                .status("PENDING")  // 상세 정보 대기 상태
                .createdAt(LocalDateTime.now())
                .build();
        
        idMetadataRepository.save(basicMetadata);
        
        return id;
    }
    
    // 2단계: 생성된 ID의 상세 정보 저장
    public void saveIdMetadata(IdMetadataRequest request) {
        // 기존 기본 정보 조회
        IdMetadata metadata = idMetadataRepository.findById(request.getId())
                .orElseThrow(() -> new IdNotFoundException(request.getId()));
        
        // 상세 정보로 업데이트
        metadata.updateDetails(
                request.getProject(),
                request.getOwner(),
                request.getRegion(),
                request.getVersion(),
                request.getBusinessContext(),
                request.getCreatedBy(),
                request.getAdditionalTags()
        );
        metadata.setStatus("COMPLETED");  // 완료 상태로 변경
        
        idMetadataRepository.save(metadata);
        
        // ID 생성 로그도 기록
        logIdCreation(request.getId(), request);
    }
    
    private String buildPrefix(IdGenerationRequest request) {
        return String.format("%s-%s-%s-%s", 
                request.getServiceUser(),  // ServiceUser를 맨 앞에 위치
                request.getService(),
                request.getResourceType(),
                LocalDate.now().format(DateTimeFormatter.ofPattern("yyyyMMdd")));
    }
}
```

### 3. ID 추적

java

```java
// 4. ID 추적

// ID로 전체 정보 추적
IdTraceInfo traceInfo = traceableIdService.traceId("ADMIN-USR-MEMBER-20250722-000001");

System.out.println("서비스유저: " + traceInfo.getServiceUser());
System.out.println("서비스: " + traceInfo.getServiceCode());
System.out.println("리소스 타입: " + traceInfo.getResourceType());
System.out.println("생성일: " + traceInfo.getCreatedDate());
System.out.println("생성자: " + traceInfo.getCreatedBy());
System.out.println("태그: " + traceInfo.getTags());

// 특정 태그로 ID 검색
List<String> userIds = taggedIdService.findIdsByTags(
    Map.of("service", "USR", "serviceUser", "ADMIN"));
```

## 6. Table Schema

- ERD

- Schema

```sql
CREATE TABLE `tb_java_id_generation` (
  `id` varchar(48) NOT NULL,
  `language` varchar(2) DEFAULT 'JV',
  `service_user` varchar(3) NOT NULL,
  `service_name` varchar(10) NOT NULL,
  `resource_type` varchar(10) NOT NULL,
  `ULID` varchar(26) NOT NULL,
  `provider_id` varchar(10) NOT NULL,
  `created_at` timestamp NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE `tb_java_id_generation_history` (
  `id` varchar(10) NOT NULL,
  `generation_id` varchar(55) NOT NULL,
  `target_type` varchar(10) NOT NULL,		#vm
  `target_id` varchar(10) NOT NULL,			#vm-123
  `action` varchar(10) NOT NULL,			#update
  `description` varchar(10) NOT NULL,		#change name
  `api_version` varchar(10) NOT NULL,		#v1
  `request_info` varchar(10) NOT NULL,		#~~~~~~~
  `created_at` timestamp NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `fk_tb_java_id_generation_id` (`generation_id`),
  CONSTRAINT `fk_tb_java_id_generation_id` FOREIGN KEY (`generation_id`) REFERENCES `tb_java_id_generation` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
```
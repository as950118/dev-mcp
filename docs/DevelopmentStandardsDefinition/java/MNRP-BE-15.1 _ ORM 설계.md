# MNRP-BE-15.1 : ORM 설계

**페이지 ID**: 2107245330  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245330/MNRP-BE-15.1+ORM  
**최종 수정**: 2025-08-13T10:02:20.038Z  
**작성자**: 최두영  
**경로**: MNRP-BE-15.1 : ORM 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.16 | 초안 작성 |
|  | 2025.07.21 | 3.1 ORM 아키텍처,  3.2 오픈소스 명시화,  3.3 ORM 구성  내용 추가 |
|  | 2025.07.28 | 4. 적용 방법 (PoC 설계) 을 기능 설계로 변경  8. 구현 방법 추가 |
|  | 2025.07.28 | 구조를 필요로 하는 내용은 mermaid 그림 추가 |

none

# 1. 개요

현대의 백엔드 애플리케이션은 RDBMS를 주 데이터 저장소로 사용하며, 애플리케이션 코드는 객체지향으로 모델링됩니다. 이 과정에서 발생하는 객체와 관계형 데이터 간의 불일치를 해결하기 위해 ORM(Object-Relational Mapping)을 사용합니다.

- ORM은 Entity, Repository, Service 계층을 통한 추상화 계층 제공
- SQL 작성 없이 CRUD 가능, 생산성 및 유지보수성 향상
- Hibernate, Spring Data JPA 등 다양한 구현체 사용

---

# 2. 목적

- ORM 개념 및 매핑 방식의 명확화
- ORM 프레임워크(Hibernate, Spring Data JPA 등) 기반 설계 실습
- 복잡한 관계 처리, 성능 최적화(N+1, 벌크 연산 등) 검증
- 도메인 모델과 데이터 모델의 매끄러운 일관성 확보

---

# 3. 핵심 개념 정리

| 용어 | 설명 |
| --- | --- |
| **Entity** | 데이터베이스 테이블과 매핑되는 자바 클래스 |
| **Field → Column** | 클래스의 속성은 테이블의 컬럼과 연결됨 |
| **Primary Key** | 각 Entity를 식별하는 고유 ID (DB의 PK) |
| **연관관계 매핑** | 다른 Entity와 관계를 맺을 수 있는 구조 (1:1, 1:N, N:M) |
| **Persist** | 객체를 데이터베이스에 저장하는 행위 |
| **ORM 프레임워크** | JPA, Hibernate, MyBatis 등 매핑을 수행해주는 라이브러리 |

## 3.1 ORM 아키텍처

- **기능 구성**

  - ORM은 애플리케이션 레이어와 데이터베이스 레이어를 연결하는 중간 계층입니다.
  - **논리적 뷰**: Entity, Repository, Service 계층으로 구성
  - **물리적 뷰**: ORM 프레임워크(JPA/Hibernate), DB 연결 드라이버, SQL 실행 엔진으로 구성
- **기능 흐름**

  1. 애플리케이션 서비스 계층에서 엔티티 생성 또는 변경
  2. Repository 계층을 통해 ORM 프레임워크에 저장/조회 요청
  3. ORM이 객체 상태를 추적하여 SQL로 변환하고 DB 반영
  4. 쿼리 결과를 객체로 변환해 서비스 계층으로 반환

8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem485ea35f-bd5b-4e4e-a8e4-ac6753b82aa3ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
A[Service Layer]
B[Repository Layer]
C[ORM Engine - JPA/Hibernate]
D[Database - RDBMS]
A --> B
B --> C
C --> DMermaid diagramdefault485ea35f-bd5b-4e4e-a8e4-ac6753b82aa38c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem485ea35f-bd5b-4e4e-a8e4-ac6753b82aa3ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
A[Service Layer]
B[Repository Layer]
C[ORM Engine - JPA/Hibernate]
D[Database - RDBMS]
A --> B
B --> C
C --> DMermaid diagramdefault485ea35f-bd5b-4e4e-a8e4-ac6753b82aa3mermaidgraph TD
A[Service Layer] --> B[Repository Layer]
B --> C[ORM Engine]
C --> D[Database]
A\_desc[서비스 계층]
B\_desc[저장소 계층]
C\_desc[ORM 엔진]
D\_desc[데이터베이스]
A --- A\_desc
B --- B\_desc
C --- C\_desc
D --- D\_desc

## 3.2 오픈소스 명시화

- ORM 설계 및 구현 시 사용되는 오픈소스 프레임워크와 라이브러리를 문서에 명확히 기재해야 합니다.
- 예시: Hibernate 6.x, Spring Data JPA, QueryDSL, HikariCP
- 각 오픈소스의 **라이선스 정보 및 버전**을 README 또는 명세 문서에 표기하여 유지보수 시 추적 가능하게 합니다.

## 3.3 ORM 구성

- **ORM 각 서비스 명**

  - Entity 관리 서비스: UserEntity, PostEntity 등 DB 테이블과 매핑되는 도메인 클래스 관리
  - Repository 서비스: UserRepository, PostRepository 등 CRUD 및 커스텀 쿼리 수행
  - 매핑 및 쿼리 서비스: QueryDSL을 통한 동적 쿼리 생성
- **ORM 각 서비스 상세**

  - **Entity 관리 서비스**: 엔티티 상태(Transient, Persistent, Detached, Removed) 관리 및 변경 감지 수행
  - **Repository 서비스**: 기본 CRUD 메서드 제공(save, findById, delete) 및 복잡한 조건 검색 처리
  - **매핑 및 쿼리 서비스**: Fetch 전략(Lazy/Eager), Join 매핑, Native SQL 실행 등 다양한 쿼리 전략 제공

8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem85e51b0e-05d8-4539-8de4-21bb1aa9fcd4ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
A[Entity 관리 서비스] --> B[Repository 서비스]
B --> C[매핑 및 쿼리 서비스]
%% 설명
A\_desc[도메인 객체와 DB 테이블 매핑<br/>엔티티 상태 관리 및 변경 감지]
B\_desc[CRUD 제공, 커스텀 메서드 및 동적 쿼리 생성]
C\_desc[Fetch 전략, Join 매핑, Native SQL 지원]
A --- A\_desc
B --- B\_desc
C --- C\_descMermaid diagramdefault85e51b0e-05d8-4539-8de4-21bb1aa9fcd48c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem85e51b0e-05d8-4539-8de4-21bb1aa9fcd4ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
A[Entity 관리 서비스] --> B[Repository 서비스]
B --> C[매핑 및 쿼리 서비스]
%% 설명
A\_desc[도메인 객체와 DB 테이블 매핑<br/>엔티티 상태 관리 및 변경 감지]
B\_desc[CRUD 제공, 커스텀 메서드 및 동적 쿼리 생성]
C\_desc[Fetch 전략, Join 매핑, Native SQL 지원]
A --- A\_desc
B --- B\_desc
C --- C\_descMermaid diagramdefault85e51b0e-05d8-4539-8de4-21bb1aa9fcd4mermaidgraph TD
A[Entity 관리 서비스] --> B[Repository 서비스]
B --> C[매핑 및 쿼리 서비스]
%% 설명
A\_desc[도메인 객체와 DB 테이블 매핑<br/>엔티티 상태 관리 및 변경 감지]
B\_desc[CRUD 제공, 커스텀 메서드 및 동적 쿼리 생성]
C\_desc[Fetch 전략, Join 매핑, Native SQL 지원]
A --- A\_desc
B --- B\_desc
C --- C\_desc

---

## 4. 기능 설계

**4.1 ORM 핵심 기능 정의**

- **Entity 관리 기능**

  - 도메인 객체와 DB 테이블의 1:1 매핑
  - 엔티티 상태(Transient, Persistent, Detached, Removed) 관리 및 변경 감지
- **Repository 기능**

  - 기본 CRUD 제공
  - QueryDSL 기반 동적 쿼리 생성 및 커스텀 메서드 확장
- **트랜잭션 관리 기능**

  - Propagation, Isolation 등 전파 및 격리 수준 정책 적용
- **매핑 및 쿼리 기능**

  - Fetch 전략 (Lazy/Eager)
  - 조인 매핑 및 Native Query 지원

8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem278f8b6d-6d36-401b-b650-152c3c71ac70ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
A[서비스 계층] --> B[Entity 관리 기능]
B --> C[Repository 기능]
C --> D[ORM 엔진 처리]
D --> E[데이터베이스 연동]
%% 설명 노드
A\_desc[비즈니스 로직, 요청 처리]
B\_desc[엔티티 생성/변경, 상태 추적]
C\_desc[CRUD 및 동적 쿼리, 트랜잭션 전달]
D\_desc[SQL 생성/실행, 캐시 관리]
E\_desc[RDBMS 데이터 저장 및 조회]
A --- A\_desc
B --- B\_desc
C --- C\_desc
D --- D\_desc
E --- E\_descMermaid diagramdefault278f8b6d-6d36-401b-b650-152c3c71ac708c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramcom.atlassian.ecosystem278f8b6d-6d36-401b-b650-152c3c71ac70ari:cloud:ecosystem::extension/8c5438cd-96d4-4c5b-a10b-dd06c1f5a7fc/f562d20f-bf6c-412c-affb-d78a16814320/static/mermaid-diagramMermaid diagramextensionPRODUCTIONgraph TD
A[서비스 계층] --> B[Entity 관리 기능]
B --> C[Repository 기능]
C --> D[ORM 엔진 처리]
D --> E[데이터베이스 연동]
%% 설명 노드
A\_desc[비즈니스 로직, 요청 처리]
B\_desc[엔티티 생성/변경, 상태 추적]
C\_desc[CRUD 및 동적 쿼리, 트랜잭션 전달]
D\_desc[SQL 생성/실행, 캐시 관리]
E\_desc[RDBMS 데이터 저장 및 조회]
A --- A\_desc
B --- B\_desc
C --- C\_desc
D --- D\_desc
E --- E\_descMermaid diagramdefault278f8b6d-6d36-401b-b650-152c3c71ac70mermaidgraph TD
A[서비스 계층] --> B[Entity 관리 기능]
B --> C[Repository 기능]
C --> D[ORM 엔진 처리]
D --> E[데이터베이스 연동]
%% 설명 노드
A\_desc[비즈니스 로직, 요청 처리]
B\_desc[엔티티 생성/변경, 상태 추적]
C\_desc[CRUD 및 동적 쿼리, 트랜잭션 전달]
D\_desc[SQL 생성/실행, 캐시 관리]
E\_desc[RDBMS 데이터 저장 및 조회]
A --- A\_desc
B --- B\_desc
C --- C\_desc
D --- D\_desc
E --- E\_desc

**4.2 아키텍처 기반 기능 흐름**

1. 애플리케이션 서비스 계층에서 엔티티를 생성하거나 변경
2. Repository 계층을 통해 ORM 엔진(Hibernate/JPA)에 저장 또는 조회 요청
3. ORM 엔진은 엔티티 상태를 추적하여 SQL로 변환하고 DB에 반영
4. 쿼리 결과를 객체로 변환하여 서비스 계층에 반환

**4.3 QueryDSL 및 성능 최적화 기능**

- 동적 쿼리 생성, 복잡 조인, 서브쿼리 지원
- N+1 문제 해결 (Fetch Join, Entity Graph 활용)
- 벌크 연산 최적화 및 1차/2차 캐시 전략 수립

**4.4 연관관계 및 데이터 무결성 기능**

- 단방향 매핑을 우선 적용하여 의존성 최소화
- 컬렉션은 Lazy Loading으로 성능 최적화
- 외래키 제약, Unique, Index 설계

---

# 5. 기대효과

- **코드 생산성 향상**: SQL 없이도 DB 작업 가능
- **모델 일관성 유지**: 객체 구조와 테이블 구조 동기화
- **데이터 접근 추상화**: 직접적인 JDBC 코드 제거 → 유지보수 용이
- **복잡한 연관관계 처리**: ORM이 자동으로 join, cascade 등 수행

---

# 6. 주요 고려사항

| 고려 항목 | 설명 |
| --- | --- |
| 성능 이슈 | 대량 데이터/복잡한 join에서 비효율 발생 가능 |
| 쿼리 제어 | 복잡한 조건에서는 native query 필요 |
| 학습 비용 | ORM의 개념과 동작 방식을 이해해야 함 |
| 테스트 | ORM이 개입한 로직의 단위 테스트가 어려운 경우 존재 |

---

# 6. 향후 확장 방향

- 복합 키, 상속 매핑, 값 객체(Embeddable) 등 고급 매핑 실험

---

# 7. 참고 자료

- [JPA 공식 문서 (Hibernate)](https://hibernate.org/)
- [Spring Data JPA Reference](https://docs.spring.io/spring-data/jpa/)
- [ORM과 SQL Mapper 비교 – Baeldung](https://www.baeldung.com/hibernate-vs-mybatis)

---

# 8. 구현방법

- 핵심 구성요소

1. Repository Interface (Data Contract)

- **목적**: 도메인별 데이터 접근 계약 정의
- **특징**:

  - Spring Data JPA의 JpaRepository 확장
  - 도메인별 커스텀 메서드 정의
  - 타입 안전성 보장

public interface UserRepository extends JpaRepository<User, Long>, UserRepositoryCustom {
    Optional<User> findByEmail(String email);
    List<User> findByStatusAndCreatedDateAfter(UserStatus status, LocalDateTime date);
}2. Custom Repository Implementation

- **목적**: 복잡한 쿼리 로직 구현
- **기술**: QueryDSL 활용한 타입 안전한 동적 쿼리
- **장점**: 컴파일 타임 쿼리 검증, IDE 자동완성 지원

@Repository
@RequiredArgsConstructor
public class UserRepositoryImpl implements UserRepositoryCustom {
    private final JPAQueryFactory queryFactory;
     
    @Override
    public Page<User> findUsersByCondition(UserSearchCondition condition, Pageable pageable) {
        // QueryDSL 동적 쿼리 구현
    }
}3. Query Interface

- **목적**: Repository Interface와 Custom Repository Implementation 사이의 중간 계층
- **역할**:

  - 복잡한 쿼리 요구사항을 Custom Repository로 전달
  - 쿼리 파라미터 검증 및 전처리
  - 쿼리 결과의 후처리 로직 정의

public interface UserQueryInterface {
    List<UserDto> findUsersByComplexCondition(UserSearchCondition condition);
    PageResult<UserSummary> getUserSummaryWithPaging(SearchCriteria criteria);
}4. Custom Repository Implementation (핵심 처리 계층)

- **목적**: 모든 데이터 액세스 로직의 중앙 집중 처리
- **핵심 역할**:

  - QueryDSL을 활용한 동적 쿼리 생성 및 실행
  - Type Convert를 통한 엔티티-DTO 변환 관리
  - Data Mapper를 활용한 복잡한 데이터 매핑
  - Spring Data JPA 기본 기능 확장
- **기술 스택**: QueryDSL + JPA + 커스텀 매핑 로직

@Repository
@RequiredArgsConstructor
public class UserRepositoryImpl implements UserRepositoryCustom, UserQueryInterface {
    private final JPAQueryFactory queryFactory;
    private final UserTypeConverter typeConverter;
    private final UserDataMapper dataMapper;
     
    @Override
    public List<UserDto> findUsersByComplexCondition(UserSearchCondition condition) {
        // QueryDSL 쿼리 생성
        List<User> entities = queryFactory
            .selectFrom(user)
            .where(buildDynamicConditions(condition))
            .fetch();
             
        // Type Convert 적용
        return typeConverter.toDto(entities);
    }
     
    @Override
    public PageResult<UserSummary> getUserSummaryWithPaging(SearchCriteria criteria) {
        // Data Mapper를 활용한 복잡한 집계 쿼리
        return dataMapper.mapToSummaryPage(criteria);
    }
}5. Type Convert

- **목적**: 엔티티와 DTO 간 효율적인 변환 처리
- **위치**: Custom Repository Implementation 내에서 호출
- **기술**: MapStruct 또는 커스텀 컨버터
- **기능**:

  - 자동 타입 변환
  - 복합 객체 매핑
  - 성능 최적화된 변환

// MapStruct 방식
@Mapper(componentModel = "spring")
public interface UserConverter {
     
    @Mapping(source = "fullName", target = "name")
    @Mapping(source = "emailAddress", target = "email")
    UserEntity toEntity(UserDTO dto);
     
    @Mapping(source = "name", target = "fullName")
    @Mapping(source = "email", target = "emailAddress")
    UserDTO toDto(UserEntity entity);
     
    List<UserDTO> toDtoList(List<UserEntity> entities);
}
 
// 커스텀 컨버터 방식
@Component
public class UserTypeConverter {
     
    public UserEntity convertToEntity(UserCreateDTO dto) {
        return UserEntity.builder()
                .name(dto.getFullName())
                .email(dto.getEmailAddress())
                .age(dto.getAge())
                .status(UserStatus.valueOf(dto.getStatusCode()))
                .build();
    }
     
    public UserResponseDTO convertToResponseDto(UserEntity entity) {
        return UserResponseDTO.builder()
                .id(entity.getId())
                .fullName(entity.getName())
                .emailAddress(entity.getEmail())
                .age(entity.getAge())
                .statusCode(entity.getStatus().name())
                .createdAt(entity.getCreatedAt())
                .build();
    }
}
 
// Custom Repository에서 사용
@Repository
public class UserRepositoryImpl implements UserRepositoryCustom {
     
    @Autowired
    private UserConverter userConverter;
     
    public UserResponseDTO createUser(UserCreateDTO dto) {
        UserEntity entity = userConverter.toEntity(dto);
        UserEntity savedEntity = entityManager.merge(entity);
        return userConverter.toDto(savedEntity);
    }
}6. QueryDSL

- **목적**: 타입 안전한 동적 쿼리 생성
- **위치**: Custom Repository Implementation의 핵심 구성 요소
- **특징**:

  - Q클래스 기반 쿼리 빌딩
  - 동적 쿼리 지원
  - SQL, JPQL과 유사한 문법

// Q클래스 생성 (자동 생성됨)
public class QUserEntity extends EntityPathBase<UserEntity> {
    public static final QUserEntity userEntity = new QUserEntity("userEntity");
    public final StringPath name = createString("name");
    public final StringPath email = createString("email");
    public final NumberPath<Integer> age = createNumber("age", Integer.class);
}
 
// Custom Repository Implementation
@Repository
public class UserRepositoryImpl implements UserRepositoryCustom {
     
    @PersistenceContext
    private EntityManager entityManager;
     
    private JPAQueryFactory queryFactory;
     
    @PostConstruct
    public void init() {
        this.queryFactory = new JPAQueryFactory(entityManager);
    }
     
    @Override
    public List<UserEntity> findUsersWithConditions(UserSearchCondition condition) {
        QUserEntity user = QUserEntity.userEntity;
         
        return queryFactory
                .selectFrom(user)
                .where(
                    nameContains(condition.getName()),
                    ageGoe(condition.getMinAge()),
                    ageLoe(condition.getMaxAge()),
                    emailDomainEq(condition.getEmailDomain())
                )
                .orderBy(user.createdAt.desc())
                .limit(condition.getLimit())
                .fetch();
    }
     
    // 동적 쿼리 조건들
    private BooleanExpression nameContains(String name) {
        return StringUtils.hasText(name) ?
               QUserEntity.userEntity.name.containsIgnoreCase(name) : null;
    }
     
    private BooleanExpression ageGoe(Integer minAge) {
        return minAge != null ? QUserEntity.userEntity.age.goe(minAge) : null;
    }
     
    private BooleanExpression ageLoe(Integer maxAge) {
        return maxAge != null ? QUserEntity.userEntity.age.loe(maxAge) : null;
    }
     
    private BooleanExpression emailDomainEq(String domain) {
        return StringUtils.hasText(domain) ?
               QUserEntity.userEntity.email.endsWith(domain) : null;
    }
     
    @Override
    public Page<UserSummaryDTO> findUserSummariesWithPaging(
            UserSearchCondition condition, Pageable pageable) {
         
        QUserEntity user = QUserEntity.userEntity;
         
        List<UserSummaryDTO> content = queryFactory
                .select(Projections.constructor(
                    UserSummaryDTO.class,
                    user.id,
                    user.name,
                    user.email,
                    user.createdAt
                ))
                .from(user)
                .where(nameContains(condition.getName()))
                .orderBy(user.createdAt.desc())
                .offset(pageable.getOffset())
                .limit(pageable.getPageSize())
                .fetch();
         
        Long total = queryFactory
                .select(user.count())
                .from(user)
                .where(nameContains(condition.getName()))
                .fetchOne();
         
        return new PageImpl<>(content, pageable, total);
    }
}7. Data Mapper

- **목적**: 복잡한 데이터 매핑 및 집계 처리
- **역할**:

  - 여러 테이블 조인 결과 매핑
  - 집계 쿼리 결과 변환
  - 성능 최적화된 프로젝션 처리

@Component
public class UserDataMapper {
     
    @PersistenceContext
    private EntityManager entityManager;
     
    /\*\*
     \* 복잡한 조인 쿼리 결과를 DTO로 매핑
     \*/
    public List<UserOrderSummaryDTO> getUserOrderSummaries(Long userId) {
        String jpql = """
            SELECT new com.example.dto.UserOrderSummaryDTO(
                u.id,
                u.name,
                u.email,
                COUNT(o.id),
                SUM(o.totalAmount),
                MAX(o.orderDate)
            )
            FROM UserEntity u
            LEFT JOIN u.orders o
            WHERE u.id = :userId
            GROUP BY u.id, u.name, u.email
            """;
         
        return entityManager.createQuery(jpql, UserOrderSummaryDTO.class)
                .setParameter("userId", userId)
                .getResultList();
    }
     
    /\*\*
     \* Native Query 결과를 수동 매핑
     \*/
    public List<UserStatisticsDTO> getUserStatistics() {
        String nativeQuery = """
            SELECT
                u.id,
                u.name,
                u.email,
                COUNT(DISTINCT o.id) as order\_count,
                COALESCE(SUM(o.total\_amount), 0) as total\_spent,
                AVG(o.total\_amount) as avg\_order\_amount,
                RANK() OVER (ORDER BY COUNT(o.id) DESC) as user\_rank
            FROM users u
            LEFT JOIN orders o ON u.id = o.user\_id
            WHERE u.status = 'ACTIVE'
            GROUP BY u.id, u.name, u.email
            ORDER BY order\_count DESC
            """;
         
        List<Object[]> results = entityManager.createNativeQuery(nativeQuery)
                .getResultList();
         
        return results.stream()
                .map(this::mapToUserStatisticsDTO)
                .collect(Collectors.toList());
    }
     
    private UserStatisticsDTO mapToUserStatisticsDTO(Object[] row) {
        return UserStatisticsDTO.builder()
                .userId(((Number) row[0]).longValue())
                .userName((String) row[1])
                .email((String) row[2])
                .orderCount(((Number) row[3]).intValue())
                .totalSpent(((Number) row[4]).doubleValue())
                .avgOrderAmount(row[5] != null ? ((Number) row[5]).doubleValue() : 0.0)
                .userRank(((Number) row[6]).intValue())
                .build();
    }
     
    /\*\*
     \* 배치 처리를 위한 대용량 데이터 매핑
     \*/
    @Transactional
    public void processBulkUserUpdate(List<UserUpdateDTO> updates) {
        int batchSize = 50;
         
        for (int i = 0; i < updates.size(); i++) {
            UserUpdateDTO updateDto = updates.get(i);
             
            UserEntity entity = entityManager.find(UserEntity.class, updateDto.getId());
            if (entity != null) {
                mapUpdateDtoToEntity(updateDto, entity);
                entityManager.merge(entity);
            }
             
            if (i % batchSize == 0) {
                entityManager.flush();
                entityManager.clear();
            }
        }
    }
     
    private void mapUpdateDtoToEntity(UserUpdateDTO dto, UserEntity entity) {
        if (dto.getName() != null) {
            entity.setName(dto.getName());
        }
        if (dto.getEmail() != null) {
            entity.setEmail(dto.getEmail());
        }
        if (dto.getStatus() != null) {
            entity.setStatus(UserStatus.valueOf(dto.getStatus()));
        }
    }
}8. Spring Data JPA

- **목적**: 기본적인 CRUD 연산 자동 제공
- **연결**: Repository Interface에서 직접 호출 또는 Custom Repository에서 활용
- **제공 기능**:

  - 메서드 이름 기반 쿼리 자동 생성
  - 페이징 및 정렬 기본 지원
  - 트랜잭션 관리

// Repository Interface
public interface UserRepository extends JpaRepository<UserEntity, Long>, UserRepositoryCustom {
     
    // 메서드 이름 기반 쿼리 자동 생성
    List<UserEntity> findByNameContainingIgnoreCase(String name);
     
    List<UserEntity> findByEmailAndStatus(String email, UserStatus status);
     
    Page<UserEntity> findByAgeBetween(Integer minAge, Integer maxAge, Pageable pageable);
     
    @Query("SELECT u FROM UserEntity u WHERE u.createdAt >= :startDate")
    List<UserEntity> findUsersCreatedAfter(@Param("startDate") LocalDateTime startDate);
     
    // Native Query 사용
    @Query(value = "SELECT \* FROM users WHERE email LIKE %:domain%", nativeQuery = true)
    List<UserEntity> findByEmailDomain(@Param("domain") String domain);
     
    // 수정 쿼리
    @Modifying
    @Query("UPDATE UserEntity u SET u.status = :status WHERE u.lastLoginAt < :cutoffDate")
    int updateInactiveUsers(@Param("status") UserStatus status,
                           @Param("cutoffDate") LocalDateTime cutoffDate);
     
    // 삭제 쿼리
    @Modifying
    @Query("DELETE FROM UserEntity u WHERE u.status = :status")
    int deleteByStatus(@Param("status") UserStatus status);
     
    // 집계 쿼리
    @Query("SELECT COUNT(u) FROM UserEntity u WHERE u.status = :status")
    long countByStatus(@Param("status") UserStatus status);
     
    // DTO 프로젝션
    @Query("SELECT new com.example.dto.UserSummaryDTO(u.id, u.name, u.email) " +
           "FROM UserEntity u WHERE u.status = :status")
    List<UserSummaryDTO> findUserSummariesByStatus(@Param("status") UserStatus status);
}
 
// Service에서 사용
@Service
@Transactional
public class UserService {
     
    @Autowired
    private UserRepository userRepository;
     
    public Page<UserEntity> getActiveUsers(Pageable pageable) {
        return userRepository.findByStatus(UserStatus.ACTIVE, pageable);
    }
     
    public List<UserEntity> searchUsers(String keyword) {
        return userRepository.findByNameContainingIgnoreCase(keyword);
    }
     
    public UserEntity createUser(UserCreateDTO dto) {
        UserEntity entity = UserEntity.builder()
                .name(dto.getName())
                .email(dto.getEmail())
                .age(dto.getAge())
                .status(UserStatus.ACTIVE)
                .build();
         
        return userRepository.save(entity);  // Spring Data JPA의 save 메소드
    }
     
    public void deactivateInactiveUsers() {
        LocalDateTime cutoffDate = LocalDateTime.now().minusDays(90);
        int updatedCount = userRepository.updateInactiveUsers(
            UserStatus.INACTIVE, cutoffDate);
         
        log.info("Deactivated {} inactive users", updatedCount);
    }
}9. Entity Manager

- **목적**: JPA 영속성 컨텍스트 관리 및 엔티티 생명주기 제어
- **위치**: Custom Repository Implementation과 Spring Data JPA에서 공통으로 사용
- **역할**:

  - 엔티티의 영속성 상태 관리 (비영속, 영속, 준영속, 삭제)
  - 1차 캐시 관리 및 성능 최적화
  - 더티 체킹을 통한 자동 변경 감지
  - 지연 로딩 제어 및 연관관계 관리
  - 트랜잭션 범위 내에서 엔티티-DB 동기화
- **특징**:

  - JPA 표준 인터페이스로 구현체 독립적
  - 영속성 컨텍스트는 트랜잭션 생명주기와 동일
  - 애플리케이션과 데이터베이스 사이의 버퍼 역할

// Entity Manager 기본 사용법
@Repository
public class EntityManagerExampleRepository {
     
    @PersistenceContext
    private EntityManager entityManager;
     
    /\*\*
     \* 엔티티 영속성 상태 관리
     \*/
    @Transactional
    public void demonstrateEntityStates() {
        // 1. 비영속 상태 (Transient)
        UserEntity newUser = new UserEntity();
        newUser.setName("새로운 사용자");
        newUser.setEmail("new@example.com");
        // 아직 영속성 컨텍스트에 관리되지 않음
         
        // 2. 영속 상태 (Managed)
        entityManager.persist(newUser);
        // 이제 영속성 컨텍스트에서 관리됨, 아직 DB에는 저장되지 않음
         
        // 3. DB 동기화
        entityManager.flush(); // 강제로 DB에 반영
         
        // 4. 준영속 상태 (Detached)
        entityManager.detach(newUser);
        // 영속성 컨텍스트에서 분리됨
         
        // 5. 다시 영속 상태로 변경
        UserEntity managedUser = entityManager.merge(newUser);
         
        // 6. 삭제 상태 (Removed)
        entityManager.remove(managedUser);
    }
     
    /\*\*
     \* 1차 캐시 활용
     \*/
    @Transactional(readOnly = true)
    public void demonstrateFirstLevelCache() {
        Long userId = 1L;
         
        // 첫 번째 조회 - DB에서 가져와서 1차 캐시에 저장
        UserEntity user1 = entityManager.find(UserEntity.class, userId);
        System.out.println("첫 번째 조회: " + user1.getName());
         
        // 두 번째 조회 - 1차 캐시에서 가져옴 (DB 쿼리 없음)
        UserEntity user2 = entityManager.find(UserEntity.class, userId);
        System.out.println("두 번째 조회: " + user2.getName());
         
        // 같은 인스턴스임을 확인
        System.out.println("같은 객체인가? " + (user1 == user2)); // true
    }
     
    /\*\*
     \* 더티 체킹 (변경 감지)
     \*/
    @Transactional
    public void demonstrateDirtyChecking() {
        UserEntity user = entityManager.find(UserEntity.class, 1L);
         
        // 엔티티 속성 변경 (별도의 update 메서드 호출 불필요)
        user.setName("변경된 이름");
        user.setEmail("changed@example.com");
         
        // 트랜잭션 커밋 시 자동으로 UPDATE 쿼리 실행
        // entityManager.merge(user) 호출할 필요 없음
    }
     
    /\*\*
     \* 지연 로딩 제어
     \*/
    @Transactional(readOnly = true)
    public void demonstrateLazyLoading() {
        UserEntity user = entityManager.find(UserEntity.class, 1L);
         
        // 지연 로딩된 연관 관계에 접근
        // 이 시점에 orders에 대한 추가 쿼리 실행
        List<OrderEntity> orders = user.getOrders();
        System.out.println("주문 개수: " + orders.size());
         
        // 지연 로딩 강제 초기화
        Hibernate.initialize(user.getOrders());
    }
     
    /\*\*
     \* JPQL 사용
     \*/
    public List<UserEntity> findUsersWithJPQL(String namePattern) {
        String jpql = "SELECT u FROM UserEntity u WHERE u.name LIKE :pattern";
         
        return entityManager.createQuery(jpql, UserEntity.class)
                .setParameter("pattern", "%" + namePattern + "%")
                .getResultList();
    }
     
    /\*\*
     \* Criteria API 사용
     \*/
    public List<UserEntity> findUsersWithCriteria(String name, Integer minAge) {
        CriteriaBuilder cb = entityManager.getCriteriaBuilder();
        CriteriaQuery<UserEntity> query = cb.createQuery(UserEntity.class);
        Root<UserEntity> root = query.from(UserEntity.class);
         
        List<Predicate> predicates = new ArrayList<>();
         
        if (name != null) {
            predicates.add(cb.like(root.get("name"), "%" + name + "%"));
        }
         
        if (minAge != null) {
            predicates.add(cb.greaterThanOrEqualTo(root.get("age"), minAge));
        }
         
        query.where(predicates.toArray(new Predicate[0]));
         
        return entityManager.createQuery(query).getResultList();
    }
     
    /\*\*
     \* Native Query 사용
     \*/
    public List<UserEntity> findUsersWithNativeQuery(String email) {
        String sql = "SELECT \* FROM users WHERE email = ?1";
         
        return entityManager.createNativeQuery(sql, UserEntity.class)
                .setParameter(1, email)
                .getResultList();
    }
     
    /\*\*
     \* 배치 처리 최적화
     \*/
    @Transactional
    public void batchProcessUsers(List<UserEntity> users) {
        int batchSize = 50;
         
        for (int i = 0; i < users.size(); i++) {
            entityManager.persist(users.get(i));
             
            if (i % batchSize == 0) {
                // 배치 크기마다 플러시하고 클리어
                entityManager.flush();
                entityManager.clear();
            }
        }
    }
     
    /\*\*
     \* 영속성 컨텍스트 관리
     \*/
    @Transactional
    public void managePersistenceContext() {
        UserEntity user = entityManager.find(UserEntity.class, 1L);
         
        // 영속성 컨텍스트에 포함되어 있는지 확인
        boolean isManaged = entityManager.contains(user);
        System.out.println("영속성 컨텍스트 관리 여부: " + isManaged);
         
        // 특정 엔티티를 영속성 컨텍스트에서 분리
        entityManager.detach(user);
         
        // 모든 엔티티를 영속성 컨텍스트에서 분리
        entityManager.clear();
         
        // 변경사항을 즉시 데이터베이스에 동기화
        entityManager.flush();
         
        // 엔티티를 데이터베이스에서 다시 로드
        entityManager.refresh(user);
    }
}10. JPA Entity

- **목적**: 데이터베이스 테이블과 Java 객체 간의 객체-관계 매핑
- **위치**: 모든 데이터 액세스 구성요소에서 사용되는 핵심 도메인 객체
- **역할**:

  - 데이터베이스 테이블 구조를 Java 클래스로 표현
  - 엔티티 간 연관관계 매핑 및 관리
  - 도메인 비즈니스 로직 캡슐화
  - 엔티티 생명주기 이벤트 처리
  - 데이터 검증 규칙 정의
- **특징**:

  - JPA 어노테이션을 통한 선언적 메타데이터 정의
  - Hibernate에 의해 프록시 객체로 지연 로딩 지원
  - Entity Manager에 의해 영속성 상태 관리
  - 도메인 주도 설계(DDD)의 핵심 구성요소

// 기본 JPA Entity 정의
@Entity
@Table(name = "users",
       indexes = {
           @Index(name = "idx\_user\_email", columnList = "email"),
           @Index(name = "idx\_user\_status", columnList = "status")
       },
       uniqueConstraints = {
           @UniqueConstraint(name = "uk\_user\_email", columnNames = "email")
       })
@EntityListeners(AuditingEntityListener.class)
public class UserEntity extends BaseAuditEntity {
     
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "user\_id")
    private Long id;
     
    @Column(name = "user\_name", nullable = false, length = 100)
    @NotBlank(message = "사용자 이름은 필수입니다")
    private String name;
     
    @Column(name = "email", nullable = false, unique = true, length = 150)
    @Email(message = "올바른 이메일 형식이 아닙니다")
    @NotBlank(message = "이메일은 필수입니다")
    private String email;
     
    @Column(name = "age")
    @Min(value = 0, message = "나이는 0 이상이어야 합니다")
    @Max(value = 150, message = "나이는 150 이하여야 합니다")
    private Integer age;
     
    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false)
    private UserStatus status = UserStatus.ACTIVE;
     
    @Column(name = "profile\_image\_url", length = 500)
    private String profileImageUrl;
     
    @Column(name = "last\_login\_at")
    private LocalDateTime lastLoginAt;
     
    // 연관관계 매핑
    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true, fetch = FetchType.LAZY)
    private List<OrderEntity> orders = new ArrayList<>();
     
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "department\_id", foreignKey = @ForeignKey(name = "fk\_user\_department"))
    private DepartmentEntity department;
     
    @OneToOne(mappedBy = "user", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    private UserProfileEntity profile;
     
    @ManyToMany(fetch = FetchType.LAZY)
    @JoinTable(
        name = "user\_roles",
        joinColumns = @JoinColumn(name = "user\_id"),
        inverseJoinColumns = @JoinColumn(name = "role\_id"),
        foreignKey = @ForeignKey(name = "fk\_user\_roles\_user"),
        inverseForeignKey = @ForeignKey(name = "fk\_user\_roles\_role")
    )
    private Set<RoleEntity> roles = new HashSet<>();
     
    // 생성자
    protected UserEntity() {
        // JPA를 위한 기본 생성자
    }
     
    public UserEntity(String name, String email) {
        this.name = name;
        this.email = email;
        this.status = UserStatus.ACTIVE;
    }
     
    // 비즈니스 메서드
    public void updateProfile(String name, String email, Integer age) {
        this.name = name;
        this.email = email;
        this.age = age;
    }
     
    public void changeStatus(UserStatus newStatus) {
        if (this.status == UserStatus.DELETED) {
            throw new IllegalStateException("삭제된 사용자의 상태는 변경할 수 없습니다");
        }
        this.status = newStatus;
    }
     
    public void addOrder(OrderEntity order) {
        orders.add(order);
        order.setUser(this);
    }
     
    public void removeOrder(OrderEntity order) {
        orders.remove(order);
        order.setUser(null);
    }
     
    public void assignToDepartment(DepartmentEntity department) {
        this.department = department;
        department.getUsers().add(this);
    }
     
    public void addRole(RoleEntity role) {
        roles.add(role);
        role.getUsers().add(this);
    }
     
    public void removeRole(RoleEntity role) {
        roles.remove(role);
        role.getUsers().remove(this);
    }
     
    public boolean hasRole(String roleName) {
        return roles.stream()
                .anyMatch(role -> role.getName().equals(roleName));
    }
     
    public void updateLastLoginTime() {
        this.lastLoginAt = LocalDateTime.now();
    }
     
    // JPA 생명주기 이벤트
    @PrePersist
    public void prePersist() {
        if (status == null) {
            status = UserStatus.ACTIVE;
        }
    }
     
    @PreUpdate
    public void preUpdate() {
        // 업데이트 전 검증 로직
        if (status == UserStatus.DELETED && orders.stream().anyMatch(order -> !order.isCompleted())) {
            throw new IllegalStateException("완료되지 않은 주문이 있는 사용자는 삭제할 수 없습니다");
        }
    }
     
    @PostLoad
    public void postLoad() {
        // 엔티티 로드 후 초기화 로직
    }
     
    // equals & hashCode (중요: ID 기반으로 구현)
    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof UserEntity)) return false;
        UserEntity that = (UserEntity) o;
        return Objects.equals(getId(), that.getId());
    }
     
    @Override
    public int hashCode() {
        return Objects.hashCode(getId());
    }
     
    @Override
    public String toString() {
        return "UserEntity{" +
                "id=" + id +
                ", name='" + name + '\'' +
                ", email='" + email + '\'' +
                ", status=" + status +
                '}';
    }
     
    // Getter, Setter (Lombok @Getter, @Setter 사용 권장)
    // ... getter, setter methods
}
 
// Enum 정의
public enum UserStatus {
    ACTIVE("활성"),
    INACTIVE("비활성"),
    SUSPENDED("일시정지"),
    DELETED("삭제");
     
    private final String description;
     
    UserStatus(String description) {
        this.description = description;
    }
     
    public String getDescription() {
        return description;
    }
}
 
// 연관 엔티티 예시
@Entity
@Table(name = "orders")
public class OrderEntity extends BaseAuditEntity {
     
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
     
    @Column(name = "order\_number", unique = true)
    private String orderNumber;
     
    @Column(name = "total\_amount")
    private BigDecimal totalAmount;
     
    @Enumerated(EnumType.STRING)
    private OrderStatus status;
     
    @Column(name = "order\_date")
    private LocalDateTime orderDate;
     
    // 연관관계 주인
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user\_id", nullable = false)
    private UserEntity user;
     
    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderItemEntity> orderItems = new ArrayList<>();
     
    // 비즈니스 메서드
    public boolean isCompleted() {
        return status == OrderStatus.COMPLETED;
    }
     
    public void complete() {
        if (status != OrderStatus.PROCESSING) {
            throw new IllegalStateException("처리 중인 주문만 완료할 수 있습니다");
        }
        this.status = OrderStatus.COMPLETED;
    }
     
    // ... 기타 메서드들
}
 
// 값 타입 예시 (Embeddable)
@Embeddable
public class Address {
     
    @Column(name = "street\_address")
    private String street;
     
    @Column(name = "city")
    private String city;
     
    @Column(name = "postal\_code")
    private String postalCode;
     
    @Column(name = "country")
    private String country;
     
    // 기본 생성자
    protected Address() {}
     
    public Address(String street, String city, String postalCode, String country) {
        this.street = street;
        this.city = city;
        this.postalCode = postalCode;
        this.country = country;
    }
     
    // 불변 객체로 설계
    public Address changeStreet(String newStreet) {
        return new Address(newStreet, this.city, this.postalCode, this.country);
    }
     
    public String getFullAddress() {
        return String.format("%s, %s, %s, %s", street, city, postalCode, country);
    }
     
    // equals, hashCode, toString 구현
    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Address)) return false;
        Address address = (Address) o;
        return Objects.equals(street, address.street) &&
               Objects.equals(city, address.city) &&
               Objects.equals(postalCode, address.postalCode) &&
               Objects.equals(country, address.country);
    }
     
    @Override
    public int hashCode() {
        return Objects.hash(street, city, postalCode, country);
    }
}
 
// 컨버터 예시
@Converter
public class UserStatusConverter implements AttributeConverter<UserStatus, String> {
     
    @Override
    public String convertToDatabaseColumn(UserStatus userStatus) {
        if (userStatus == null) {
            return null;
        }
        return userStatus.name();
    }
     
    @Override
    public UserStatus convertToEntityAttribute(String dbData) {
        if (dbData == null) {
            return null;
        }
        return UserStatus.valueOf(dbData);
    }
}
```\_login\_at")
    private LocalDateTime lastLoginAt;
     
    // 연관관계 매핑
    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true, fetch = FetchType.LAZY)
    private List<OrderEntity> orders = new ArrayList<>();
     
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "department\_id", foreignKey = @ForeignKey(name = "fk\_user\_department"))
    private DepartmentEntity department;
     
    @OneToOne(mappedBy = "user", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    private UserProfileEntity profile;
     
    @ManyToMany(fetch = FetchType.LAZY)
    @JoinTable(
        name = "user\_roles",
        joinColumns = @JoinColumn(name = "user\_id"),
        inverseJoinColumns = @JoinColumn(name = "role\_id"),
        foreignKey = @ForeignKey(name = "fk\_user\_roles\_user"),
        inverseForeignKey = @ForeignKey(name = "fk\_user\_roles\_role")
    )
    private Set<RoleEntity> roles = new HashSet<>();
     
    // 생성자
    protected UserEntity() {
        // JPA를 위한 기본 생성자
    }
     
    public UserEntity(String name, String email) {
        this.name = name;
        this.email = email;
        this.status = UserStatus.ACTIVE;
    }
     
    // 비즈니스 메서드
    public void updateProfile(String name, String email, Integer age) {
        this.name = name;
        this.email = email;
        this.age = age;
    }
     
    public void changeStatus(UserStatus newStatus) {
        if (this.status == UserStatus.DELETED) {
            throw new IllegalStateException("삭제된 사용자의 상태는 변경할 수 없습니다");
        }
        this.status = newStatus;
    }
     
    public void addOrder(OrderEntity order) {
        orders.add(order);
        order.setUser(this);
    }
     
    public void removeOrder(OrderEntity order) {
        orders.remove(order);
        order.setUser(null);
    }
     
    public void assignToDepartment(DepartmentEntity department) {
        this.department = department;
        department.getUsers().add(this);
    }
     
    public void addRole(RoleEntity role) {
        roles.add(role);
        role.getUsers().add(this);
    }
     
    public void removeRole(RoleEntity role) {
        roles.remove(role);
        role.getUsers().remove(this);
    }
     
    public boolean hasRole(String roleName) {
        return roles.stream()
                .anyMatch(role -> role.getName().equals(roleName));
    }
     
    public void updateLastLoginTime() {
        this.lastLoginAt = LocalDateTime.now();
    }
     
    // JPA 생명주기 이벤트
    @PrePersist
    public void prePersist() {
        if (status == null) {
            status = UserStatus.ACTIVE;
        }
    }
     
    @PreUpdate
    public void preUpdate() {
        // 업데이트 전 검증 로직
        if (status == UserStatus.DELETED && orders.stream().anyMatch(order -> !order.isCompleted())) {
            throw new IllegalStateException("완료되지 않은 주문이 있는 사용자는 삭제할 수 없습니다");
        }
    }
     
    @PostLoad
    public void postLoad() {
        // 엔티티 로드 후 초기화 로직
    }
     
    // equals & hashCode (중요: ID 기반으로 구현)
    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof UserEntity)) return false;
        UserEntity that = (UserEntity) o;
        return Objects.equals(getId(), that.getId());
    }
     
    @Override
    public int hashCode() {
        return Objects.hashCode(getId());
    }
     
    @Override
    public String toString() {
        return "UserEntity{" +
                "id=" + id +
                ", name='" + name + '\'' +
                ", email='" + email + '\'' +
                ", status=" + status +
                '}';
    }
     
    // Getter, Setter (Lombok @Getter, @Setter 사용 권장)
    // ... getter, setter methods
}
 
// Enum 정의
public enum UserStatus {
    ACTIVE("활성"),
    INACTIVE("비활성"),
    SUSPENDED("일시정지"),
    DELETED("삭제");
     
    private final String description;
     
    UserStatus(String description) {
        this.description = description;
    }
     
    public String getDescription() {
        return description;
    }
}
 
// 연관 엔티티 예시
@Entity
@Table(name = "orders")
public class OrderEntity extends BaseAuditEntity {
     
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
     
    @Column(name = "order\_number", unique = true)
    private String orderNumber;
     
    @Column(name = "total\_amount")
    private BigDecimal totalAmount;
     
    @Enumerated(EnumType.STRING)
    private OrderStatus status;
     
    @Column(name = "order\_date")
    private LocalDateTime orderDate;
     
    // 연관관계 주인
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user\_id", nullable = false)
    private UserEntity user;
     
    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderItemEntity> orderItems = new ArrayList<>();
     
    // 비즈니스 메서드
    public boolean isCompleted() {
        return status == OrderStatus.COMPLETED;
    }
     
    public void complete() {
        if (status != OrderStatus.PROCESSING) {
            throw new IllegalStateException("처리 중인 주문만 완료할 수 있습니다");
        }
        this.status = OrderStatus.COMPLETED;
    }
     
    // ... 기타 메서드들
}
 
// 값 타입 예시 (Embeddable)
@Embeddable
public class Address {
     
    @Column(name = "street\_address")
    private String street;
     
    @Column(name = "city")
    private String city;
     
    @Column(name = "postal\_code")
    private String postalCode;
     
    @Column(name = "country")
    private String country;
     
    // 기본 생성자
    protected Address() {}
     
    public Address(String street, String city, String postalCode, String country) {
        this.street = street;
        this.city = city;
        this.postalCode = postalCode;
        this.country = country;
    }
     
    // 불변 객체로 설계
    public Address changeStreet(String newStreet) {
        return new Address(newStreet, this.city, this.postalCode, this.country);
    }
     
    public String getFullAddress() {
        return String.format("%s, %s, %s, %s", street, city, postalCode, country);
    }
     
    // equals, hashCode, toString 구현
    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Address)) return false;
        Address address = (Address) o;
        return Objects.equals(street, address.street) &&
               Objects.equals(city, address.city) &&
               Objects.equals(postalCode, address.postalCode) &&
               Objects.equals(country, address.country);
    }
     
    @Override
    public int hashCode() {
        return Objects.hash(street, city, postalCode, country);
    }
}
 
// 컨버터 예시
@Converter
public class UserStatusConverter implements AttributeConverter<UserStatus, String> {
     
    @Override
    public String convertToDatabaseColumn(UserStatus userStatus) {
        if (userStatus == null) {
            return null;
        }
        return userStatus.name();
    }
     
    @Override
    public UserStatus convertToEntityAttribute(String dbData) {
        if (dbData == null) {
            return null;
        }
        return UserStatus.valueOf(dbData);
    }
}11. Hibernate Core

- **목적**: JPA 구현체로서 실제 ORM 기능 제공 및 데이터베이스 연동
- **위치**: Entity Manager 하위에서 실제 데이터베이스 작업을 처리하는 구현체
- **역할**:

  - SQL 생성 및 최적화
  - 객체-관계 매핑 처리
  - 2차 캐시 관리 및 성능 최적화
  - 트랜잭션 관리 및 동시성 제어
  - 데이터베이스 방언(Dialect) 처리
- **특징**:

  - JPA 표준 구현체 중 가장 널리 사용
  - Entity Manager API 뒤에서 실제 작업 수행
  - 고급 성능 최적화 기능 제공
  - 다양한 데이터베이스 지원

// Hibernate 설정
@Configuration
@EnableTransactionManagement
public class HibernateConfig {
     
    @Bean
    @Primary
    public LocalSessionFactoryBean sessionFactory() {
        LocalSessionFactoryBean sessionFactory = new LocalSessionFactoryBean();
        sessionFactory.setDataSource(dataSource());
        sessionFactory.setPackagesToScan("com.example.entity");
        sessionFactory.setHibernateProperties(hibernateProperties());
        return sessionFactory;
    }
     
    private Properties hibernateProperties() {
        Properties properties = new Properties();
         
        // 기본 설정
        properties.put("hibernate.dialect", "org.hibernate.dialect.MySQL8Dialect");
        properties.put("hibernate.hbm2ddl.auto", "validate");
        properties.put("hibernate.show\_sql", "true");
        properties.put("hibernate.format\_sql", "true");
        properties.put("hibernate.use\_sql\_comments", "true");
         
        // 성능 최적화
        properties.put("hibernate.jdbc.batch\_size", "50");
        properties.put("hibernate.jdbc.fetch\_size", "50");
        properties.put("hibernate.order\_inserts", "true");
        properties.put("hibernate.order\_updates", "true");
        properties.put("hibernate.batch\_versioned\_data", "true");
         
        // 2차 캐시 설정
        properties.put("hibernate.cache.use\_second\_level\_cache", "true");
        properties.put("hibernate.cache.use\_query\_cache", "true");
        properties.put("hibernate.cache.region.factory\_class",
                      "org.hibernate.cache.jcache.JCacheRegionFactory");
        properties.put("hibernate.javax.cache.provider",
                      "org.ehcache.jsr107.EhcacheCachingProvider");
         
        // 통계 및 모니터링
        properties.put("hibernate.generate\_statistics", "true");
         
        return properties;
    }
     
    @Bean
    public HibernateTransactionManager transactionManager() {
        HibernateTransactionManager txManager = new HibernateTransactionManager();
        txManager.setSessionFactory(sessionFactory().getObject());
        return txManager;
    }
}
 
// Hibernate 직접 사용 (고급 기능이 필요한 경우)
@Repository
public class HibernateAdvancedRepository {
     
    @Autowired
    private SessionFactory sessionFactory;
     
    /\*\*
     \* Hibernate Session 직접 사용
     \*/
    public List<UserEntity> findUsersWithHibernateSession(String namePattern) {
        Session session = sessionFactory.getCurrentSession();
         
        return session.createQuery(
                "FROM UserEntity WHERE name LIKE :pattern ORDER BY createdAt DESC",
                UserEntity.class)
                .setParameter("pattern", "%" + namePattern + "%")
                .setMaxResults(100)
                .getResultList();
    }
     
    /\*\*
     \* Hibernate Criteria API 사용
     \*/
    public List<UserEntity> findUsersWithCriteria(UserSearchCondition condition) {
        Session session = sessionFactory.getCurrentSession();
        CriteriaBuilder cb = session.getCriteriaBuilder();
        CriteriaQuery<UserEntity> query = cb.createQuery(UserEntity.class);
        Root<UserEntity> root = query.from(UserEntity.class);
         
        List<Predicate> predicates = new ArrayList<>();
         
        if (condition.getName() != null) {
            predicates.add(cb.like(cb.lower(root.get("name")),
                          "%" + condition.getName().toLowerCase() + "%"));
        }
         
        if (condition.getStatus() != null) {
            predicates.add(cb.equal(root.get("status"), condition.getStatus()));
        }
         
        if (condition.getMinAge() != null) {
            predicates.add(cb.greaterThanOrEqualTo(root.get("age"), condition.getMinAge()));
        }
         
        if (condition.getMaxAge() != null) {
            predicates.add(cb.lessThanOrEqualTo(root.get("age"), condition.getMaxAge()));
        }
         
        query.where(predicates.toArray(new Predicate[0]));
        query.orderBy(cb.desc(root.get("createdAt")));
         
        return session.createQuery(query)
                .setFirstResult(condition.getOffset())
                .setMaxResults(condition.getLimit())
                .getResultList();
    }
     
    /\*\*
     \* Hibernate 배치 처리 최적화
     \*/
    @Transactional
    public void batchInsertUsers(List<UserEntity> users) {
        Session session = sessionFactory.getCurrentSession();
        int batchSize = 50;
         
        for (int i = 0; i < users.size(); i++) {
            session.persist(users.get(i));
             
            // 배치 크기마다 플러시/클리어로 메모리 최적화
            if (i > 0 && i % batchSize == 0) {
                session.flush();
                session.clear();
            }
        }
         
        // 남은 데이터 처리
        session.flush();
        session.clear();
    }
     
    /\*\*
     \* Hibernate 2차 캐시 활용
     \*/
    @Transactional(readOnly = true)
    public UserEntity findUserWithCache(Long id) {
        Session session = sessionFactory.getCurrentSession();
         
        // 2차 캐시에서 먼저 조회 시도
        UserEntity user = session.get(UserEntity.class, id);
         
        // 캐시 통계 확인 (개발/테스트 환경)
        Statistics statistics = sessionFactory.getStatistics();
        log.info("2차 캐시 히트율: {}",
                statistics.getSecondLevelCacheHitCount() /
                (double) statistics.getSecondLevelCacheRequestCount());
         
        return user;
    }
     
    /\*\*
     \* Hibernate Native SQL 활용
     \*/
    public List<UserStatisticsDTO> getUserStatisticsWithNativeSQL() {
        Session session = sessionFactory.getCurrentSession();
         
        String nativeQuery = """
            SELECT
                u.user\_id as userId,
                u.user\_name as userName,
                u.email,
                COUNT(DISTINCT o.order\_id) as orderCount,
                COALESCE(SUM(o.total\_amount), 0) as totalSpent,
                COALESCE(AVG(o.total\_amount), 0) as avgOrderAmount,
                RANK() OVER (ORDER BY COUNT(o.order\_id) DESC) as userRank
            FROM users u
            LEFT JOIN orders o ON u.user\_id = o.user\_id
            WHERE u.status = :status
              AND u.created\_at >= :startDate
            GROUP BY u.user\_id, u.user\_name, u.email
            ORDER BY orderCount DESC
            LIMIT :limit
            """;
         
        return session.createNativeQuery(nativeQuery)
                .setParameter("status", UserStatus.ACTIVE.name())
                .setParameter("startDate", LocalDateTime.now().minusMonths(6))
                .setParameter("limit", 100)
                .setResultTransformer(Transformers.aliasToBean(UserStatisticsDTO.class))
                .getResultList();
    }
     
    /\*\*
     \* Hibernate 멀티테넌시 지원
     \*/
    public List<UserEntity> findUsersByTenant(String tenantId) {
        Session session = sessionFactory.getCurrentSession();
         
        // 멀티테넌트 필터 적용
        session.enableFilter("tenantFilter").setParameter("tenantId", tenantId);
         
        return session.createQuery("FROM UserEntity ORDER BY createdAt DESC", UserEntity.class)
                .setMaxResults(1000)
                .getResultList();
    }
     
    /\*\*
     \* Hibernate 인터셉터 활용
     \*/
    @Component
    public static class CustomHibernateInterceptor extends EmptyInterceptor {
         
        @Override
        public boolean onSave(Object entity, Serializable id, Object[] state,
                             String[] propertyNames, Type[] types) {
             
            // 엔티티 저장 시 추가 로직 수행
            if (entity instanceof UserEntity) {
                log.info("새로운 사용자 저장: {}", ((UserEntity) entity).getName());
                 
                // 외부 시스템 연동, 이벤트 발행 등
                publishUserCreatedEvent((UserEntity) entity);
            }
             
            return super.onSave(entity, id, state, propertyNames, types);
        }
         
        @Override
        public boolean onFlushDirty(Object entity, Serializable id, Object[] currentState,
                                   Object[] previousState, String[] propertyNames, Type[] types) {
             
            // 엔티티 수정 시 추가 로직 수행
            if (entity instanceof UserEntity) {
                log.info("사용자 정보 수정: {}", ((UserEntity) entity).getName());
                 
                // 변경 이력 저장, 알림 발송 등
                trackUserChanges((UserEntity) entity, previousState, currentState, propertyNames);
            }
             
            return super.onFlushDirty(entity, id, currentState, previousState, propertyNames, types);
        }
         
        private void publishUserCreatedEvent(UserEntity user) {
            // 이벤트 발행 로직
        }
         
        private void trackUserChanges(UserEntity user, Object[] previousState,
                                    Object[] currentState, String[] propertyNames) {
            // 변경 추적 로직
        }
    }
     
    /\*\*
     \* Hibernate 성능 모니터링
     \*/
    @Component
    public class HibernatePerformanceMonitor {
         
        @Autowired
        private SessionFactory sessionFactory;
         
        @Scheduled(fixedRate = 60000) // 1분마다
        public void logHibernateStatistics() {
            Statistics statistics = sessionFactory.getStatistics();
             
            if (statistics.isStatisticsEnabled()) {
                log.info("=== Hibernate 성능 통계 ===");
                log.info("세션 열기: {}", statistics.getSessionOpenCount());
                log.info("세션 닫기: {}", statistics.getSessionCloseCount());
                log.info("트랜잭션 수: {}", statistics.getTransactionCount());
                log.info("성공한 트랜잭션: {}", statistics.getSuccessfulTransactionCount());
                log.info("쿼리 실행 횟수: {}", statistics.getQueryExecutionCount());
                log.info("평균 쿼리 실행 시간: {}ms", statistics.getQueryExecutionMaxTime());
                log.info("2차 캐시 히트율: {}%",
                        (statistics.getSecondLevelCacheHitCount() \* 100.0) /
                        Math.max(statistics.getSecondLevelCacheRequestCount(), 1));
                log.info("쿼리 캐시 히트율: {}%",
                        (statistics.getQueryCacheHitCount() \* 100.0) /
                        Math.max(statistics.getQueryCacheRequestCount(), 1));
                 
                // 통계 리셋 (선택적)
                // statistics.clear();
            }
        }
    }
}
 
// 커스텀 Hibernate 다이얼렉트 예시
public class CustomMySQLDialect extends MySQL8Dialect {
     
    public CustomMySQLDialect() {
        super();
         
        // 커스텀 함수 등록
        registerFunction("match\_against",
                        new StandardSQLFunction("match", StandardBasicTypes.DOUBLE));
         
        // 커스텀 타입 등록
        registerColumnType(Types.LONGVARCHAR, "text");
    }
     
    @Override
    public String getTableComment(String comment) {
        return " COMMENT='" + comment + "'";
    }
     
    @Override
    public boolean supportsLimit() {
        return true;
    }
}
 
// Entity에서 Hibernate 전용 기능 활용
@Entity
@Table(name = "users")
@Cache(usage = CacheConcurrencyStrategy.READ\_WRITE, region = "userCache")
@FilterDef(name = "tenantFilter", parameters = @ParamDef(name = "tenantId", type = "string"))
@Filter(name = "tenantFilter", condition = "tenant\_id = :tenantId")
public class CachedUserEntity extends BaseAuditEntity {
     
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
     
    @Column(name = "tenant\_id")
    private String tenantId;
     
    @Column(name = "user\_name")
    private String name;
     
    @Column(name = "email")
    private String email;
     
    // Hibernate 전용 어노테이션 활용
    @Formula("(SELECT COUNT(\*) FROM orders o WHERE o.user\_id = user\_id)")
    private Integer orderCount;
     
    @CreationTimestamp
    private LocalDateTime createdAt;
     
    @UpdateTimestamp
    private LocalDateTime updatedAt;
     
    // Hibernate 컬렉션 배치 크기 최적화
    @OneToMany(mappedBy = "user", fetch = FetchType.LAZY)
    @BatchSize(size = 50)
    private List<OrderEntity> orders = new ArrayList<>();
     
    // getter, setter...
}12. Auditing

- **목적**: 엔티티 생성/수정 정보 자동 관리
- **적용 범위**: 모든 JPA Entity
- **기능**:

  - 생성일시, 수정일시 자동 설정
  - 생성자, 수정자 정보 추적
  - 소프트 삭제 지원

// Auditing 설정
@EnableJpaAuditing
@Configuration
public class AuditingConfig {
     
    @Bean
    public AuditorAware<String> auditorProvider() {
        return () -> {
            Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
            if (authentication == null || !authentication.isAuthenticated()) {
                return Optional.of("SYSTEM");
            }
            return Optional.of(authentication.getName());
        };
    }
}
 
// 기본 Auditing Entity
@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
public abstract class BaseAuditEntity {
     
    @CreatedDate
    @Column(name = "created\_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;
     
    @LastModifiedDate
    @Column(name = "updated\_at", nullable = false)
    private LocalDateTime updatedAt;
     
    @CreatedBy
    @Column(name = "created\_by", length = 100, updatable = false)
    private String createdBy;
     
    @LastModifiedBy
    @Column(name = "updated\_by", length = 100)
    private String updatedBy;
     
    // getter, setter...
}
 
// 소프트 삭제 지원 Auditing Entity
@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
@SQLDelete(sql = "UPDATE {h-schema}#{h-table} SET deleted\_at = NOW() WHERE id = ?")
@Where(clause = "deleted\_at IS NULL")
public abstract class SoftDeleteAuditEntity extends BaseAuditEntity {
     
    @Column(name = "deleted\_at")
    private LocalDateTime deletedAt;
     
    @Column(name = "deleted\_by", length = 100)
    private String deletedBy;
     
    public void softDelete() {
        this.deletedAt = LocalDateTime.now();
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication != null && authentication.isAuthenticated()) {
            this.deletedBy = authentication.getName();
        }
    }
     
    public boolean isDeleted() {
        return deletedAt != null;
    }
     
    // getter, setter...
}
 
// 실제 Entity에서 상속
@Entity
@Table(name = "users")
public class UserEntity extends SoftDeleteAuditEntity {
     
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
     
    @Column(nullable = false, length = 100)
    private String name;
     
    @Column(nullable = false, unique = true)
    private String email;
     
    // 다른 필드들...
}
 
// 커스텀 Auditing Listener
@Component
public class CustomAuditingEntityListener {
     
    @PrePersist
    public void prePersist(Object entity) {
        if (entity instanceof BaseAuditEntity) {
            BaseAuditEntity auditEntity = (BaseAuditEntity) entity;
            LocalDateTime now = LocalDateTime.now();
            String currentUser = getCurrentUser();
             
            auditEntity.setCreatedAt(now);
            auditEntity.setUpdatedAt(now);
            auditEntity.setCreatedBy(currentUser);
            auditEntity.setUpdatedBy(currentUser);
             
            // 커스텀 로깅
            log.info("Entity created: {} by {}", entity.getClass().getSimpleName(), currentUser);
        }
    }
     
    @PreUpdate
    public void preUpdate(Object entity) {
        if (entity instanceof BaseAuditEntity) {
            BaseAuditEntity auditEntity = (BaseAuditEntity) entity;
            String currentUser = getCurrentUser();
             
            auditEntity.setUpdatedAt(LocalDateTime.now());
            auditEntity.setUpdatedBy(currentUser);
             
            // 변경 이력 로깅
            log.info("Entity updated: {} by {}", entity.getClass().getSimpleName(), currentUser);
        }
    }
     
    private String getCurrentUser() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !authentication.isAuthenticated()) {
            return "SYSTEM";
        }
        return authentication.getName();
    }
}
 
// Auditing 정보 활용 Service
@Service
@Transactional(readOnly = true)
public class AuditService {
     
    @Autowired
    private UserRepository userRepository;
     
    public List<UserEntity> findRecentlyModifiedUsers(int days) {
        LocalDateTime cutoffDate = LocalDateTime.now().minusDays(days);
        return userRepository.findByUpdatedAtAfter(cutoffDate);
    }
     
    public Map<String, Long> getUserCreationStatsByUser() {
        return userRepository.findAll().stream()
                .collect(Collectors.groupingBy(
                    user -> user.getCreatedBy() != null ? user.getCreatedBy() : "UNKNOWN",
                    Collectors.counting()
                ));
    }
     
    public List<UserEntity> findUsersCreatedByUser(String username) {
        return userRepository.findByCreatedBy(username);
    }
     
    @Transactional
    public void softDeleteUser(Long userId) {
        UserEntity user = userRepository.findById(userId)
                .orElseThrow(() -> new EntityNotFoundException("User not found"));
         
        user.softDelete();  // 소프트 삭제 수행
        userRepository.save(user);
    }
}

- 프로젝트 설정

1. Dependencies

gradle

dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-data-jpa'
    implementation 'com.querydsl:querydsl-jpa:5.0.0:jakarta'
    implementation 'com.querydsl:querydsl-apt:5.0.0:jakarta'
    annotationProcessor 'com.querydsl:querydsl-apt:5.0.0:jakarta'
    annotationProcessor 'jakarta.annotation:jakarta.annotation-api'
    annotationProcessor 'jakarta.persistence:jakarta.persistence-api'
}2. QueryDSL 설정

gradle

// build.gradle
def querydslDir = "$buildDir/generated/querydsl"
 
querydsl {
    jpa = true
    querydslSourcesDir = querydslDir
}
 
sourceSets {
    main.java.srcDir querydslDir
}
 
compileQuerydsl {
    options.annotationProcessorPath = configurations.querydsl
}
 
configurations {
    compileOnly {
        extendsFrom annotationProcessor
    }
    querydsl.extendsFrom compileClasspath
}3. QueryDSL Configuration@Configuration
public class QueryDslConfig {
     
    @PersistenceContext
    private EntityManager entityManager;
     
    @Bean
    public JPAQueryFactory jpaQueryFactory() {
        return new JPAQueryFactory(entityManager);
    }
}

- 엔티티 설계 가이드

1. 기본 엔티티 템플릿@Entity
@Table(name = "products")
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@Getter
public class Product extends BaseEntity {
     
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
     
    @Column(nullable = false, length = 100)
    private String name;
     
    @Column(precision = 10, scale = 2)
    private BigDecimal price;
     
    @Enumerated(EnumType.STRING)
    @Column(length = 20)
    private ProductStatus status;
     
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "category\_id")
    private Category category;
     
    @Builder
    private Product(String name, BigDecimal price, ProductStatus status, Category category) {
        this.name = name;
        this.price = price;
        this.status = status;
        this.category = category;
    }
     
    // 비즈니스 메서드
    public void updatePrice(BigDecimal newPrice) {
        if (newPrice.compareTo(BigDecimal.ZERO) <= 0) {
            throw new IllegalArgumentException("가격은 0보다 커야 합니다");
        }
        this.price = newPrice;
    }
}2. 공통 BaseEntity@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
@Getter
public abstract class BaseEntity {
     
    @CreatedDate
    @Column(name = "created\_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;
     
    @LastModifiedDate
    @Column(name = "updated\_at")
    private LocalDateTime updatedAt;
     
    @CreatedBy
    @Column(name = "created\_by", updatable = false)
    private String createdBy;
     
    @LastModifiedBy
    @Column(name = "updated\_by")
    private String updatedBy;
}3. 연관관계 설계 원칙@Entity
public class Order extends BaseEntity {
     
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
     
    // 1. 단방향 매핑으로 시작 (필수 관계)
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "customer\_id", nullable = false)
    private Customer customer;
     
    // 2. 컬렉션은 지연 로딩 + 영속성 전이
    @OneToMany(mappedBy = "order", fetch = FetchType.LAZY, cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderItem> items = new ArrayList<>();
     
    // 비즈니스 메서드로 연관관계 관리
    public void addItem(OrderItem item) {
        items.add(item);
        item.setOrder(this);
    }
     
    public void removeItem(OrderItem item) {
        items.remove(item);
        item.setOrder(null);
    }
}

- Repository 구현 패턴

1. Repository 인터페이스 구조// 1. 기본 JPA Repository
public interface ProductRepository extends JpaRepository<Product, Long>, ProductRepositoryCustom {
     
    // 간단한 쿼리 메서드
    List<Product> findByStatus(ProductStatus status);
    List<Product> findByCategoryName(String categoryName);
    Optional<Product> findByName(String name);
     
    // @Query 활용
    @Query("SELECT p FROM Product p WHERE p.price BETWEEN :min AND :max")
    List<Product> findByPriceRange(@Param("min") BigDecimal min, @Param("max") BigDecimal max);
     
    // 벌크 연산
    @Modifying
    @Query("UPDATE Product p SET p.status = :status WHERE p.category.id = :categoryId")
    int updateStatusByCategory(@Param("categoryId") Long categoryId, @Param("status") ProductStatus status);
}
 
// 2. 커스텀 Repository 인터페이스
public interface ProductRepositoryCustom {
    Page<Product> findProductsWithFilter(ProductSearchFilter filter, Pageable pageable);
    List<ProductStatistics> getProductStatistics();
    List<Product> findTopSellingProducts(int limit);
}2. QueryDSL Repository 구현체@Repository
@RequiredArgsConstructor
public class ProductRepositoryCustomImpl implements ProductRepositoryCustom {
     
    private final JPAQueryFactory queryFactory;
     
    @Override
    public Page<Product> findProductsWithFilter(ProductSearchFilter filter, Pageable pageable) {
        QProduct product = QProduct.product;
        QCategory category = QCategory.category;
         
        // 동적 쿼리 작성
        List<Product> results = queryFactory
            .selectFrom(product)
            .join(product.category, category).fetchJoin()  // N+1 방지
            .where(
                categoryEq(filter.getCategoryId()),
                nameContains(filter.getName()),
                priceGoe(filter.getMinPrice()),
                priceLoe(filter.getMaxPrice()),
                statusEq(filter.getStatus())
            )
            .orderBy(getOrderSpecifier(pageable))
            .offset(pageable.getOffset())
            .limit(pageable.getPageSize())
            .fetch();
         
        // 카운트 쿼리 (최적화)
        Long total = queryFactory
            .select(product.count())
            .from(product)
            .where(
                categoryEq(filter.getCategoryId()),
                nameContains(filter.getName()),
                priceGoe(filter.getMinPrice()),
                priceLoe(filter.getMaxPrice()),
                statusEq(filter.getStatus())
            )
            .fetchOne();
         
        return new PageImpl<>(results, pageable, total);
    }
     
    // 동적 조건 메서드
    private BooleanExpression categoryEq(Long categoryId) {
        return categoryId != null ? QProduct.product.category.id.eq(categoryId) : null;
    }
     
    private BooleanExpression nameContains(String name) {
        return StringUtils.hasText(name) ? QProduct.product.name.containsIgnoreCase(name) : null;
    }
     
    private BooleanExpression priceGoe(BigDecimal minPrice) {
        return minPrice != null ? QProduct.product.price.goe(minPrice) : null;
    }
     
    private BooleanExpression priceLoe(BigDecimal maxPrice) {
        return maxPrice != null ? QProduct.product.price.loe(maxPrice) : null;
    }
     
    private BooleanExpression statusEq(ProductStatus status) {
        return status != null ? QProduct.product.status.eq(status) : null;
    }
     
    // 정렬 조건 변환
    private OrderSpecifier<?> getOrderSpecifier(Pageable pageable) {
        if (pageable.getSort().isEmpty()) {
            return QProduct.product.id.desc();
        }
         
        for (Sort.Order order : pageable.getSort()) {
            switch (order.getProperty()) {
                case "name":
                    return order.isAscending() ? QProduct.product.name.asc() : QProduct.product.name.desc();
                case "price":
                    return order.isAscending() ? QProduct.product.price.asc() : QProduct.product.price.desc();
                case "createdAt":
                    return order.isAscending() ? QProduct.product.createdAt.asc() : QProduct.product.createdAt.desc();
            }
        }
         
        return QProduct.product.id.desc();
    }
}

- QueryDSL 활용 전략

1. 복잡한 조인 쿼리@Override
public List<OrderSummaryDto> getOrderSummaryWithDetails() {
    QOrder order = QOrder.order;
    QCustomer customer = QCustomer.customer;
    QOrderItem orderItem = QOrderItem.orderItem;
    QProduct product = QProduct.product;
     
    return queryFactory
        .select(Projections.constructor(OrderSummaryDto.class,
            order.id,
            customer.name,
            order.createdAt,
            order.items.size(),
            ExpressionUtils.as(
                JPAExpressions
                    .select(orderItem.price.multiply(orderItem.quantity).sum())
                    .from(orderItem)
                    .where(orderItem.order.eq(order)),
                "totalAmount"
            )
        ))
        .from(order)
        .join(order.customer, customer)
        .where(order.status.eq(OrderStatus.COMPLETED))
        .orderBy(order.createdAt.desc())
        .fetch();
}2. 서브쿼리 활용@Override
public List<Product> findProductsAboveAveragePrice() {
    QProduct product = QProduct.product;
    QProduct productSub = new QProduct("productSub");
     
    return queryFactory
        .selectFrom(product)
        .where(product.price.gt(
            JPAExpressions
                .select(productSub.price.avg())
                .from(productSub)
                .where(productSub.category.eq(product.category))
        ))
        .fetch();
}3. Case When 활용@Override
public List<ProductPriceGradeDto> getProductsWithPriceGrade() {
    QProduct product = QProduct.product;
     
    return queryFactory
        .select(Projections.constructor(ProductPriceGradeDto.class,
            product.id,
            product.name,
            product.price,
            new CaseBuilder()
                .when(product.price.lt(10000)).then("저가")
                .when(product.price.lt(50000)).then("중가")
                .otherwise("고가")
        ))
        .from(product)
        .fetch();
}4. 집계 함수와 Group By@Override
public List<CategoryStatistics> getCategoryStatistics() {
    QProduct product = QProduct.product;
    QCategory category = QCategory.category;
     
    return queryFactory
        .select(Projections.constructor(CategoryStatistics.class,
            category.name,
            product.count(),
            product.price.avg(),
            product.price.min(),
            product.price.max()
        ))
        .from(product)
        .join(product.category, category)
        .groupBy(category.id, category.name)
        .having(product.count().gt(0))
        .orderBy(product.count().desc())
        .fetch();
}

- 성능 최적화

1. N+1 문제 해결/// 1. Fetch Join 사용
@Override
public List<Order> findOrdersWithCustomerAndItems() {
    QOrder order = QOrder.order;
    QCustomer customer = QCustomer.customer;
     
    return queryFactory
        .selectFrom(order)
        .join(order.customer, customer).fetchJoin()
        .leftJoin(order.items).fetchJoin()  // 컬렉션 fetch join
        .where(order.status.eq(OrderStatus.PENDING))
        .fetch();
}
 
// 2. @EntityGraph 활용 (JPA Repository에서)
@EntityGraph(attributePaths = {"customer", "items", "items.product"})
List<Order> findByStatusWithDetails(OrderStatus status);
 
// 3. 배치 사이즈 설정 (application.yml)
spring:
  jpa:
    properties:
      hibernate:
        default\_batch\_fetch\_size: 1002. 쿼리 최적화// 1. Projection으로 필요한 컬럼만 조회
@Override
public List<ProductSummaryDto> getProductSummaries() {
    QProduct product = QProduct.product;
     
    return queryFactory
        .select(Projections.constructor(ProductSummaryDto.class,
            product.id,
            product.name,
            product.price
        ))
        .from(product)
        .fetch();
}
 
// 2. 페이징 최적화 (카운트 쿼리 분리)
@Override
public Page<Product> findProductsOptimized(Pageable pageable) {
    QProduct product = QProduct.product;
     
    List<Product> results = queryFactory
        .selectFrom(product)
        .offset(pageable.getOffset())
        .limit(pageable.getPageSize())
        .fetch();
     
    // 카운트가 필요 없는 경우 (첫 페이지이고 페이지 사이즈보다 적은 경우)
    if (pageable.getOffset() == 0 && results.size() < pageable.getPageSize()) {
        return new PageImpl<>(results, pageable, results.size());
    }
     
    Long total = queryFactory
        .select(product.count())
        .from(product)
        .fetchOne();
     
    return new PageImpl<>(results, pageable, total);
}3. 벌크 연산// 1. QueryDSL 벌크 업데이트
@Override
@Modifying
public long updateProductStatusBulk(List<Long> productIds, ProductStatus status) {
    QProduct product = QProduct.product;
     
    return queryFactory
        .update(product)
        .set(product.status, status)
        .set(product.updatedAt, LocalDateTime.now())
        .where(product.id.in(productIds))
        .execute();
}
 
// 2. 배치 처리
@Transactional
public void processBatchUpdate(List<Product> products) {
    int batchSize = 100;
     
    for (int i = 0; i < products.size(); i += batchSize) {
        List<Product> batch = products.subList(i, Math.min(i + batchSize, products.size()));
        productRepository.saveAll(batch);
        entityManager.flush();  // 강제 flush
        entityManager.clear();  // 1차 캐시 클리어
    }
}

- WebFlux → MVC 전환 가이드

1. 코드 변경 패턴Before: R2DBC + WebFlux// Repository
public interface UserRepository extends ReactiveCrudRepository<User, Long> {
    Flux<User> findByStatus(UserStatus status);
    Mono<User> findByEmail(String email);
}
 
// Service
@Service
public class UserService {
     
    public Mono<User> createUser(CreateUserRequest request) {
        return userRepository.save(User.builder()
                .name(request.getName())
                .email(request.getEmail())
                .build())
            .flatMap(user -> sendWelcomeEmail(user)
                .thenReturn(user));
    }
}
 
// Controller
@RestController
public class UserController {
     
    @PostMapping("/users")
    public Mono<UserResponse> createUser(@RequestBody CreateUserRequest request) {
        return userService.createUser(request)
            .map(UserResponse::from);
    }
}After: JPA + MVC// Repository
public interface UserRepository extends JpaRepository<User, Long>, UserRepositoryCustom {
    List<User> findByStatus(UserStatus status);
    Optional<User> findByEmail(String email);
}
 
// Custom Repository
@Repository
@RequiredArgsConstructor
public class UserRepositoryCustomImpl implements UserRepositoryCustom {
     
    private final JPAQueryFactory queryFactory;
     
    @Override
    public Page<User> findUsersWithFilter(UserSearchFilter filter, Pageable pageable) {
        QUser user = QUser.user;
         
        List<User> results = queryFactory
            .selectFrom(user)
            .where(
                statusEq(filter.getStatus()),
                nameContains(filter.getName())
            )
            .offset(pageable.getOffset())
            .limit(pageable.getPageSize())
            .fetch();
         
        Long total = queryFactory
            .select(user.count())
            .from(user)
            .where(
                statusEq(filter.getStatus()),
                nameContains(filter.getName())
            )
            .fetchOne();
         
        return new PageImpl<>(results, pageable, total);
    }
     
    private BooleanExpression statusEq(UserStatus status) {
        return status != null ? QUser.user.status.eq(status) : null;
    }
     
    private BooleanExpression nameContains(String name) {
        return StringUtils.hasText(name) ? QUser.user.name.containsIgnoreCase(name) : null;
    }
}
 
// Service
@Service
@Transactional
@RequiredArgsConstructor
public class UserService {
     
    private final UserRepository userRepository;
     
    public User createUser(CreateUserRequest request) {
        User user = User.builder()
            .name(request.getName())
            .email(request.getEmail())
            .build();
         
        User savedUser = userRepository.save(user);
         
        // 비동기 처리가 필요한 경우
        sendWelcomeEmailAsync(savedUser);
         
        return savedUser;
    }
     
    @Async
    public void sendWelcomeEmailAsync(User user) {
        // 이메일 발송 로직
    }
     
    @Transactional(readOnly = true)
    public Page<User> searchUsers(UserSearchFilter filter, Pageable pageable) {
        return userRepository.findUsersWithFilter(filter, pageable);
    }
}
 
// Controller
@RestController
@RequiredArgsConstructor
public class UserController {
     
    private final UserService userService;
     
    @PostMapping("/users")
    public ResponseEntity<UserResponse> createUser(@RequestBody CreateUserRequest request) {
        User user = userService.createUser(request);
        return ResponseEntity.ok(UserResponse.from(user));
    }
     
    @GetMapping("/users")
    public ResponseEntity<Page<UserResponse>> getUsers(
            @ModelAttribute UserSearchFilter filter,
            Pageable pageable) {
         
        Page<User> users = userService.searchUsers(filter, pageable);
        Page<UserResponse> response = users.map(UserResponse::from);
         
        return ResponseEntity.ok(response);
    }
}2. 설정 변경사항

#### application.yml 변경

# Before: R2DBC
spring:
  r2dbc:
    url: r2dbc:mysql://localhost:3306/database
    username: user
    password: password
 
# After: JPA
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/database
    username: user
    password: password
    hikari:
      maximum-pool-size: 20
      minimum-idle: 10
   
  jpa:
    hibernate:
      ddl-auto: validate
    properties:
      hibernate:
        dialect: org.hibernate.dialect.MySQL8Dialect
        format\_sql: true
        default\_batch\_fetch\_size: 100
    show-sql: false

- 트랜잭션 관리

1. 기본 설정
@Service
public class UserService {
     
    @Transactional
    public void createUser(User user) {
        userRepository.save(user);
        if (user.getAge() < 0) {
            throw new IllegalArgumentException("나이는 음수일 수 없습니다");
        }
    }
     
    @Transactional(readOnly = true)
    public User findUser(Long id) {
        return userRepository.findById(id).orElse(null);
    }
}2. 주요 속성

#### Propagation (전파 방식)

- **REQUIRED**: 기본값, 현재 트랜잭션 참여 또는 새로 생성
- **REQUIRES\_NEW**: 항상 새로운 트랜잭션 생성
- **NESTED**: 부모 트랜잭션에 종속적이지만 부분적 독립

#### Isolation (격리 수준)

- **READ\_UNCOMMITTED**: 최고 성능, 최저 일관성 (실무 사용 X)
- **READ\_COMMITTED**: 기본 설정, 실용적 선택
- **REPEATABLE\_READ**: 높은 일관성, MySQL InnoDB 기본값
- **SERIALIZABLE**: 완전한 일관성, 성능 저하 감수
3. 실무 가이드라인Propagation 선택// 기본 비즈니스 로직
@Transactional  // REQUIRED (기본값)
public void normalBusinessLogic() {
    // 일반적인 CRUD 작업
}
 
// 독립적 처리
@Transactional(propagation = Propagation.REQUIRES\_NEW)
public void independentProcessing() {
    // 로그, 알림, 통계 등
}
 
// 선택적 처리
@Transactional(propagation = Propagation.NESTED)
public void optionalProcessing() {
    // 할인, 이메일 등
}Isolation 선택// 기본 비즈니스 로직
@Transactional(isolation = Isolation.READ\_COMMITTED)
public void normalBusinessLogic() {
    // 일반적인 CRUD 작업
}
 
// 데이터 일관성 중요
@Transactional(isolation = Isolation.REPEATABLE\_READ)
public void criticalDataProcessing() {
    // 재고 관리, 결제 처리 등
}
 
// 절대적 일관성 필요
@Transactional(isolation = Isolation.SERIALIZABLE)
public void financialAuditing() {
    // 회계 마감, 감사 등
}

- 특수 트랜잭션 시나리오 예시

1. 금융 거래 시스템 - 분산 트랜잭션@Service
public class TransferService {
     
    @Transactional
    public void transfer(Long fromAccountId, Long toAccountId, BigDecimal amount) {
        // 2PC(Two-Phase Commit) 패턴
        TransferContext context = prepareTransfer(fromAccountId, toAccountId, amount);
         
        try {
            executeTransfer(context);
            logService.logSuccess(context);
        } catch (Exception e) {
            rollbackTransfer(context);
            throw new TransferFailedException("Transfer failed", e);
        }
    }
}2. 전자상거래 - 재고 관리@Service
public class OrderService {
     
    @Retryable(value = {OptimisticLockingFailureException.class}, maxAttempts = 3)
    @Transactional(isolation = Isolation.SERIALIZABLE)
    public Order createOrder(OrderRequest request) {
        // 비관적 락으로 재고 확보
        Product product = productRepository.findByIdForUpdate(request.getProductId());
         
        if (product.getStock() < request.getQuantity()) {
            throw new InsufficientStockException("재고 부족");
        }
         
        product.decreaseStock(request.getQuantity());
        productRepository.save(product);
         
        Order order = new Order(request);
        orderRepository.save(order);
         
        processPaymentAsync(order);
        return order;
    }
}3. 배치 처리 - 대용량 데이터@Service
public class BatchProcessingService {
     
    public void processBigData(List<DataRecord> records) {
        int chunkSize = 1000;
         
        for (int i = 0; i < records.size(); i += chunkSize) {
            List<DataRecord> chunk = records.subList(i, Math.min(i + chunkSize, records.size()));
             
            TransactionTemplate template = new TransactionTemplate(transactionManager);
            template.setTimeout(300);
             
            try {
                template.execute(status -> {
                    processChunk(chunk);
                    return null;
                });
            } catch (Exception e) {
                saveFailedChunk(chunk, e);
            }
        }
    }
}4. 메시지 큐 처리 - 중복 방지@Service
public class MessageProcessingService {
     
    @Transactional
    public void processMessage(Message message) {
        // 멱등성 확인
        if (processedMessageRepository.existsByMessageId(message.getId())) {
            return; // 이미 처리된 메시지
        }
         
        try {
            businessLogicService.process(message);
             
            processedMessageRepository.save(
                new ProcessedMessage(message.getId(), LocalDateTime.now())
            );
             
            messageProducer.sendToNextStep(message);
             
        } catch (Exception e) {
            deadLetterService.moveToDeadLetter(message, e);
            throw e;
        }
    }
}5. 캐시 일관성 보장@Service
public class CacheConsistencyService {
     
    @Transactional
    public void updateWithCacheInvalidation(EntityUpdateRequest request) {
        Entity entity = entityRepository.findById(request.getId());
        entity.update(request);
        entityRepository.save(entity);
         
        // 트랜잭션 커밋 후 캐시 무효화
        TransactionSynchronizationManager.registerSynchronization(
            new TransactionSynchronization() {
                @Override
                public void afterCommit() {
                    cacheManager.evict("entities", entity.getId());
                    distributedCacheService.invalidateAll("entities", entity.getId());
                }
            }
        );
    }
}

---

## 💡 핵심 포인트

1. **ORM 선택**: Spring Data JPA + QueryDSL 조합 추천
2. **성능 최적화**: 트랜잭션 범위 최소화, 읽기 전용 트랜잭션 활용
3. **격리 수준**: 대부분의 경우 READ\_COMMITTED 사용
4. **전파 방식**: 독립적 처리가 필요한 경우 REQUIRES\_NEW 사용
5. **실무 적용**: 비즈니스 도메인에 맞는 트랜잭션 전략 수립

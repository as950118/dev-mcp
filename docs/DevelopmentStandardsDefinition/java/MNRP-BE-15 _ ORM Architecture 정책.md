# MNRP-BE-15 : ORM Architecture 정책

**페이지 ID**: 2107245058  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245058/MNRP-BE-15+ORM+Architecture  
**최종 수정**: 2025-08-13T10:02:11.661Z  
**작성자**: 최두영  
**경로**: MNRP-BE-15 : ORM Architecture 정책

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.07.10 |  |
|  | 2025.07.16 |  |
|  | 2025.07.21 | 아케텍처 및 구성요소 사용성 추가 |

none

## 1. 개요

ORM 기술의 특성과 설계 패턴을 이해하여 개발 표준을 수립하고, 이를 바탕으로 효율적이고 일관된 개발 환경을 조성하기 위함입니다.

---

## 2. ORM 기술 비교

|  | **장점** |
| --- | --- |
| JPA  (Java Persistence API) | - 표준 API로 vendor lock-in 없음 - 객체지향적 개발 가능 - 자동 DDL 생성 및 관리 - 캐싱 지원 (1차, 2차 캐시) - 복잡한 연관관계 매핑 지원 |
| QueryDSL | - 타입 안전한 쿼리 작성 - IDE 자동완성 지원 - 컴파일 시점 오류 검출 - 복잡한 동적 쿼리 작성 용이 - JPA와 함께 사용 시 시너지 효과 |

---

## 3. 논리적 아키텍처

2100200733499919597887461JPA\_QueryDSL논리아키텍처.drawio22https://okestro.atlassian.net/wikiJPA\_QueryDSL논리아키텍처.drawio0959.1199999999999480

---

## 4. 내부적인 처리 흐름

1. 간단한 처리 경로

```
상위 레이어 요청
    ↓
Repository Interface (Data Contract)
    ↓
Spring Data JPA
    ↓
Entity Manager
    ↓
JPA Entity ←→ Auditing
    ↓
Hibernate Core ←→ Auditing
    ↓
Database
```

**실제 동작:**

```java
// 사용자가 호출
userRepository.save(userEntity);

// 내부 흐름
1. Repository Interface → Spring Data JPA 자동 구현체 호출
2. Spring Data JPA → Entity Manager.persist() 호출
3. Entity Manager → JPA Entity를 영속성 컨텍스트에 등록
4. Auditing → JPA Entity의 @CreatedDate, @CreatedBy 자동 설정
5. 트랜잭션 커밋 시점에 Hibernate Core가 SQL 생성/실행
6. Auditing → Hibernate Core를 통해 감사 정보 DB 저장
```

2. 복잡한 로직 처리(custom)

```
상위 레이어 요청
    ↓
Repository Interface (Data Contract)
    ↓
Custom Repository Impl
    ↓ (필요에 따라 조합 사용)
┌─ Type Convert ─┐
├─ QueryDSL ─────┤
└─ Data Mapper ──┘
    ↓
Entity Manager
    ↓
JPA Entity ←→ Auditing
    ↓
Hibernate Core ←→ Auditing
    ↓
Database
```

**실제 동작:**

```java
// 사용자가 호출
userRepository.findUsersWithComplexCondition(searchDto);

// 내부 흐름
1. Repository Interface → Custom Repository Impl 메서드 호출
2. Custom Repository Impl에서 필요한 유틸리티 조합:
   - Type Convert: DTO → Entity 변환
   - QueryDSL: 동적 쿼리 생성
   - Data Mapper: 복잡한 매핑 처리
3. Entity Manager → 쿼리 실행 및 결과 관리
4. JPA Entity → 결과 객체 생성, Auditing 정보 포함
5. Hibernate Core → 실제 SQL 실행 및 최적화
6. 결과를 다시 역순으로 전달
```

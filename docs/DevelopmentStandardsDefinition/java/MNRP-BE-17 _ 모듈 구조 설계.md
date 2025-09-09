# MNRP-BE-17 : 모듈 구조 설계

**페이지 ID**: 2107245159  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245159/MNRP-BE-17  
**최종 수정**: 2025-08-13T10:02:33.630Z  
**작성자**: 최두영  
**경로**: MNRP-BE-17 : 모듈 구조 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.15 | 초안 작성 |
|  | 2025.07.21 | 모듈 구조 작성 |

---

none

---

# 1. 모듈 구조 아키텍처

## 1-1. 아키텍처 원칙

### 1). 모듈 독립성 원칙

- 각 거버넌스 모듈은 독립적으로 배포 가능
- 공통 모듈을 통한 코드 재사용성 극대화

### 2). 관심사 분리 원칙

| **상위 계층** | **의미** | **비고** |
| --- | --- | --- |
| Infrastructure | 기술적 관심사 | 기술 선택적 사용 |
| Common | 공통 관심사 | 전체적인 공통 |
| Domain | 비즈니스 관심사 | 각 비즈니스 관점이 중심, ex : governance |
| Application | 조합 관심사 | 모든 비즈니스를 하나로 통합 |

## 1-2. 논리적 구조

## 1-3. 물리적 구조

```
okestro-cmp-java/                      # 루트 프로젝트
│
├── 📁 infrastructure/                     # 인프라스트럭처 계층
│   ├── 📁 database/                       # 데이터베이스 관련
│   │   ├── 📁 database-core/              # 데이터베이스 핵심 기능
│   │   ├── 📁 iam-mariadb-jpa-starter/    # IAM MariaDB JPA 스타터
│   │   └── 📁 maestro-mariadb-jpa-starter/# maestro MariaDB JPA 스타터
│   │
│   ├── 📁 external/                       # 외부 시스템 연동
│   │   └── (외부 API, 서드파티 연동)
│   │
│   └── 📁 messaging/                      # 메시징 시스템
│       └── (Kafka, RabbitMQ 등)
│
├── 📁 governance/                     # 거버넌스 계층
│   ├── 📁 user/                       # 사용자 관리
│   └── 📁 notification/               # 알림 관리
├── 📁 inventory(cloud)/               # 클라우드 계층
│   ├── 📁 aws/                        # AWS 클라우드 관리
│   │   └── (AWS 리소스 관리 모듈)
│   └── 📁 ncp/                        # NCP 클라우드 관리
│       └── (NCP 리소스 관리 모듈)
├── 📁 common/                         # 공통 모듈
│   ├── 📁 common-core/                # 핵심 공통 기능
│   └── 📁 common-security/            # 웹 공통 기능
│
└── 📁 src/                           # 메인 애플리케이션 - Application Layer
    └──  main/
        ├── java/
        │   └── com.okestro/
        │       ├── config/         # 애플리케이션 설정
        │       └── OkestroApplication.java
        └── resources/
            └── application.yml        # 애플리케이션 설정
```

**루트 프로젝트 기준 하위 모듈**

| **module** | **Description** | **비고** |
| --- | --- | --- |
| common | Okestro 전체 팀이 공통으로 사용할 기능들이 포함된 모듈 |  |
| infrastructure | Okestro 전체 팀이 공통으로 인프라에 접근할 때 사용하는 기능들이 포함된 모듈 |  |
| 대분류 도메인 | Okestro 서비스를 나누는 대분류 도메인 | governance, monitoring… |

## 1-4. 내부 처리 흐름

---

# 2. 모듈 구조 구성

## 2-1. 모듈 계층 정의

```java
okestro-cmp-java
├── 상위 도메인 (governance, infrastructure, common)
│   └── 하위 도메인 (user, notification, ncp, aws)
│       └── 세부 도메인 (ncp-storage, ncp-network)
└──────────────────────────────────────────────
```

| **계층** | **역할** | **비고** |
| --- | --- | --- |
| **루트 프로젝트** | 전체 프로젝트 설정 및 공통 빌드 스크립트 관리 | MonoRepo |
| **상위 도메인** | 비즈니스 영역별 최상위 그룹핑 |  |
| **하위 도메인** | 상위 도메인 내 세부 비즈니스 영역 |  |
| **세부 도메인** | 하위 도메인의 구체적 기능 영역 | 도메인 특징에 따른 선택 ncp(ncp-storage, ncp-network) |

## 2-2. 모듈명

### 1) 기본 원칙

- **중복 방지**: 모든 모듈명은 프로젝트 내에서 고유해야 함
- **계층 반영**: 상위 도메인-하위 도메인 형식으로 명명
- **일관성**: 동일한 패턴을 모든 모듈에 적용

### 2) 명명 패턴

#### 상위 도메인 모듈
```
governance, infrastructure, common
```

#### 하위 도메인 모듈
```
governance:user, governance:notification
```

#### 세부 도메인 모듈
```
inventory:ncp:ncp-storage, inventory:ncp:ncp-network
```

### 3) 명명 규칙 상세

1. **소문자 사용**: 모든 모듈명은 소문자로 작성
2. **하이픈 구분**: 단어 구분 시 하이픈(-) 사용
3. **접두사 포함**: 리프 모듈은 전체 경로를 접두사로 포함
4. **약어 허용**: 일반적인 약어는 허용 (api, db, jpa 등)

## 2-3. Root Project setting.gradle 관리

### 1). 구조 원칙

- **주석 그룹핑**: 각 상위 도메인 기준 자식 모듈 주석으로 그룹 구분
- **계층별 정렬**: 상위 → 하위 → 세부로 정렬
- **일관된 형식**: 모든 include 문은 동일한 형식으로 작성

### 2). 표준 템플릿
```
//[{상위도메인}]
include '{상위도메인}'
include '{상위도메인}:{하위도메인}'
include '{상위도메인}:{하위도메인}'
//[{상위도메인}-{하위도메인}]
include '{상위도메인}:{하위도메인}:{세부도메인}'
include '{상위도메인}:{하위도메인}:{세부도메인}'
```

**[예시]**
```
rootProject.name = 'okestro-cmp-java'

//[governance]
include 'governance'
include 'governance:governance-user'
include 'governance:governance-notification'

//[inventory]
include 'inventory'
include 'inventory:ncp'
include 'inventory:aws'


//[inventory-aws]
include 'inventory:aws:inventory-aws-storage'
include 'inventory:aws:inventory-aws-network'
include 'inventory:aws:inventory-aws-ec2'


//[inventory-ncp]
include 'inventory:ncp:inventory-ncp-storage'
include 'inventory:ncp:inventory-ncp-network'
include 'inventory:ncp:inventory-ncp-server'

//[common]
include 'common'
include 'common:common-core'
include 'common:common-web'
```

## 2-4. 모듈 상속 정책

### 1). 의존성 방향

```
1. 세부 도메인으로 나누지 않는 경우
루트 프로젝트 → 상위 도메인 → 하위 도메인

2. 세부 도메인으로 나누는 경우 
루트 프로젝트 → 상위 도메인 → 하위 도메인 → 세부 도메인
```

### 2). 상속 규칙

1. **하위 모듈은 상위 모듈의 설정을 상속해야 한다.**
2. **공통 의존성은 상위 레벨에서 관리해야 한다.**
3. **특화 의존성은 해당 모듈에서만 정의해야 한다.**

### 3). build.gradle 구조 및 정책

#### **의존성 구성**

| **계층** | **특징** | **용도** |
| --- | --- | --- |
| **implementation** | 다른 모듈에 전파되지 않습니다.  해당 모듈에서만 사용합니다. | 내부 구현에만 사용되는 의존성  대부분의 일반적인 의존성 |
| **api** | 다른 모듈에 전파됩니다.  의존하는 모듈에서 사용이 가능합니다. | 다른 모듈에서 사용해야 하는 의존성 |
| **compileOnly** | 다른 모듈에 전파되지 않습니다.  컴파일에만 포함됩니다. | 컴파일 시간에만 필요한 도구 (Lombok, Configuration Processor) |
| **runtimeOnly** | 다른 모듈에 전파되지 않습니다.  런타임에만 포함됩니다. | 런타임에 필요한 구현체  (logback, 데이터베이스 드라이버) |
| **testImplementation / testRuntimeOnly** | 테스트 코드에서만 사용합니다.  프로덕션 코드에 영향이 없습니다. |  |

#### **구성 선택 가이드**

| **상황** | **사용할 구성** | **이유** |
| --- | --- | --- |
| **도메인 객체를 다른 모듈에서 사용** | `implementation` | 전이적 의존성 필요 |
| **내부 구현 로직** | `implementation` | 캡슐화 및 빌드 성능 |
| **데이터베이스 드라이버** | `runtimeOnly` | 런타임에만 필요 |
| **Lombok** | `compileOnly` + `annotationProcessor` | 컴파일 시 코드 생성 |
| **테스트 라이브러리** | `testImplementation` | 테스트 전용 |
| **공통 유틸리티** | `api` | 여러 모듈에서 사용 |

#### 사용 원칙

1. **api 사용 최소화**: 불필요한 재컴파일 방지
2. **implementation 우선 사용**: 캡슐화 및 빌드 성능 향상
3. **runtimeOnly 적극 활용**: 컴파일 시간 단축
4. **compileOnly 적절한 사용**: 불필요한 런타임 의존성 제거

### 4). 모듈 생성 절차

#### **생성 순서**

1. 모듈 디렉토리 생성
2. build.gradle 파일 생성
3. settings.gradle에 모듈 등록
4. 패키지 구조 생성

#### **체크리스트**

✅ 모듈명이 명명 규칙을 준수하는가?

✅ settings.gradle에 올바른 위치에 등록되었는가?

✅ 주석 그룹핑이 적절한가?

✅ 의존성 방향이 올바른가?

✅ 패키지 구조가 표준을 따르는가?

### 5). 예외 케이스

**공통 및 인프라 관련 모듈은 도메인으로 인한 중복된 모듈 이름이 발생하는 가능성이 매우 희박하기 때문에 각 모듈 특성에 따른 모듈명을 사용합니다.**

```
common:common-core
common:common-web
infrastructure:database:database-core
```

### 6). 유지보수

#### **모듈 추가 시**

1. 명명 규칙 검토
2. settings.gradle 업데이트
3. 의존성 검토
4. 문서 업데이트

#### **모듈 삭제 시**

1. 의존성 확인
2. settings.gradle에서 제거
3. 관련 문서 업데이트

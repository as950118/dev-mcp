# OpenStack 메타데이터 수집 개발가이드

## 목차
1. [개요](#개요)
2. [시스템 아키텍처](#시스템-아키텍처)
3. [프로젝트 구조 및 기술 스택](#프로젝트-구조-및-기술-스택)
4. [데이터베이스 스키마](#데이터베이스-스키마)
5. [수집 대상 및 매핑 전략](#수집-대상-및-매핑-전략)
6. [프로세스 흐름](#프로세스-흐름)
7. [환경 설정](#환경-설정)
8. [개발 컨벤션](#개발-컨벤션)
9. [개발 고려사항](#개발-고려사항)

## 개요

OpenStack 환경에서 클라우드 리소스의 메타데이터를 주기적으로 수집하여 dp_common 데이터베이스에 표준화된 형태로 적재하는 시스템의 설계 가이드입니다.

### 목적
- OpenStack의 다양한 리소스 메타데이터를 통합적으로 관리
- 표준화된 데이터 모델을 통한 멀티 클라우드 지원 기반 구축
- 실시간에 가까운 메타데이터 동기화

### 범위
- 컴퓨팅 리소스 (인스턴스, 플레이버, 이미지)
- 네트워킹 리소스 (네트워크, 서브넷, 라우터, 보안그룹)
- 스토리지 리소스 (볼륨, 스냅샷)
- 프로젝트 및 사용자 정보

## 시스템 아키텍처

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────────────┐
│   job-producer  │───▶│  Redis Queue    │───▶│      job-worker         │
│                 │    │  (Scheduler)    │    │   (Metadata Collector)  │
└─────────────────┘    └─────────────────┘    └─────────────────────────┘
                                                          │
                                                          ▼
                                               ┌─────────────────────────┐
                                               │    OpenStack APIs       │
                                               │  - Nova (Compute)       │
                                               │  - Neutron (Network)    │
                                               │  - Cinder (Block Store) │
                                               │  - Keystone (Identity)  │
                                               └─────────────────────────┘
                                                          │
                                                          ▼
                                               ┌─────────────────────────┐
                                               │ cmp-data-common-process │
                                               │   (Data Processor)      │
                                               └─────────────────────────┘
                                                          │
                                                          ▼
                                               ┌─────────────────────────┐
                                               │      dp_common DB       │
                                               │   (Metadata Storage)    │
                                               └─────────────────────────┘
```

## 프로젝트 구조 및 기술 스택

### 디렉토리 구조
```
/Users/developer/go/src/example-app-go/
├── job-producer/                    # 작업 스케줄링 서비스
│   ├── cmd/                        # 메인 애플리케이션
│   ├── internal/
│   │   ├── config/                 # 설정 관리
│   │   ├── scheduler/              # Redis 큐 스케줄러
│   │   └── models/                 # 데이터 모델
│   └── go.mod
│
├── job-worker/                      # 메타데이터 수집 워커
│   ├── cmd/                        # 메인 애플리케이션
│   ├── internal/
│   │   ├── config/                 # 설정 관리
│   │   ├── handlers/               # 작업 핸들러
│   │   ├── collectors/             # 클라우드별 수집기
│   │   │   ├── openstack/          # OpenStack 수집기
│   │   │   └── common/             # 공통 인터페이스
│   │   ├── models/                 # 데이터 모델
│   │   └── utils/                  # 유틸리티
│   ├── go.mod
│   └── Dockerfile
│
├── cmp-data-common-process/         # 데이터 적재 서비스
│   ├── cmd/
│   ├── internal/
│   │   ├── processor/              # 데이터 처리기
│   │   ├── repository/             # 데이터베이스 액세스
│   │   └── kafka/                  # Kafka 컨슈머
│   └── go.mod
│
└── shared/                          # 공통 라이브러리
    ├── database/                   # DB 연결 및 모델
    ├── logging/                    # 로깅 유틸리티
    └── messaging/                  # 메시징 클라이언트
```

### 필수 의존성 라이브러리

#### OpenStack 관련
- **gophercloud**: OpenStack Go SDK

#### 작업 큐 및 메시징
- **asynq**: Redis 기반 작업 큐 (hibiken/asynq)
- **kafka-go**: Kafka 클라이언트 (segmentio/kafka-go)
- **go-redis**: Redis 클라이언트

#### 데이터베이스
- **gorm**: ORM 라이브러리
- **mysql driver**: MySQL/MariaDB 드라이버

#### 설정 및 CLI
- **viper**: 설정 관리
- **cobra**: CLI 애플리케이션 프레임워크

#### 유틸리티
- **logrus**: 구조화된 로깅
- **json-iterator**: 고성능 JSON 처리
- **resty**: HTTP 클라이언트

## 데이터베이스 스키마

### 주요 테이블 및 역할

#### 1. Provider 관련 테이블
| 테이블명 | 역할 | OpenStack 매핑 |
|---------|------|--------------|
| `cm_provider_type` | 클라우드 제공자 타입 | "OpenStack" 타입 정의 |
| `cm_provider` | OpenStack 인스턴스 정보 | 각 OpenStack 클러스터 |

#### 2. Configuration 관련 테이블
| 테이블명 | 역할 | OpenStack 매핑 |
|---------|------|--------------|
| `cm_config_type` | 설정 카테고리 | 인증정보, 엔드포인트, 프로젝트 설정 |
| `cm_config` | 설정 정보 | Keystone 인증, 프로젝트별 설정 |
| `cm_config_attr` | 설정 상세 속성 | Username, Password, Project ID 등 |

#### 3. Device 관련 테이블 (물리 인프라)
| 테이블명 | 역할 | OpenStack 매핑 |
|---------|------|--------------|
| `cm_device_type_kind` | 물리 디바이스 카테고리 | 컴퓨팅, 네트워킹, 스토리지 |
| `cm_device_type` | 디바이스 타입 | 물리서버, 스위치, 스토리지 어레이 |
| `cm_device` | 물리 디바이스 | 하이퍼바이저 호스트 |
| `cm_device_attr` | 디바이스 속성 | CPU, Memory, 네트워크 인터페이스 |

#### 4. Resource 관련 테이블 (가상 리소스)
| 테이블명 | 역할 | OpenStack 매핑 |
|---------|------|--------------|
| `cm_resource_type_kind` | 가상 리소스 카테고리 | Compute, Network, Storage |
| `cm_resource_type` | 리소스 타입 | Server, Volume, Network 등 |
| `cm_resource` | 가상 리소스 | 인스턴스, 볼륨, 네트워크 |
| `cm_resource_attr` | 리소스 속성 | 상태, 스펙, 메타데이터 |

### ERD 다이어그램

```mermaid
erDiagram
    cm_provider_type ||--o{ cm_provider : "클라우드 타입"
    cm_provider ||--o{ cm_config : "제공자별 설정"
    cm_provider ||--o{ cm_device : "물리 인프라"
    cm_provider ||--o{ cm_resource : "가상 리소스"
    
    cm_config_type ||--o{ cm_config : "설정 타입"
    cm_config ||--o{ cm_config_attr : "설정 속성"
    
    cm_device_type_kind ||--o{ cm_device_type : "디바이스 카테고리"
    cm_device_type ||--o{ cm_device : "디바이스 타입"
    cm_device ||--o{ cm_device_attr : "디바이스 속성"
    cm_device ||--o{ cm_device_relation : "디바이스 관계"
    
    cm_resource_type_kind ||--o{ cm_resource_type : "리소스 카테고리"
    cm_resource_type ||--o{ cm_resource : "리소스 타입"
    cm_resource ||--o{ cm_resource_attr : "리소스 속성"
    cm_resource ||--o{ cm_resource_relation : "리소스 관계"
```

## 수집 대상 및 매핑 전략

### 1. 컴퓨팅 리소스

#### Instances (Nova Servers)
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_instance"
- **수집 API**: `/v2.1/servers/detail`
- **주요 속성**:
  - 기본 정보: name, status, flavor, image
  - 네트워크: addresses, security_groups
  - 메타데이터: metadata, tags
  - 시간 정보: created, updated, launched_at

#### Flavors
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_flavor"
- **수집 API**: `/v2.1/flavors/detail`
- **주요 속성**:
  - 스펙: vcpus, ram, disk, swap
  - 정책: is_public, disabled

#### Images (Glance)
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_image"
- **수집 API**: `/v2/images`
- **주요 속성**:
  - 이미지 정보: name, status, visibility
  - 메타데이터: properties, tags
  - 크기: size, min_disk, min_ram

### 2. 네트워킹 리소스

#### Networks (Neutron)
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_network"
- **수집 API**: `/v2.0/networks`
- **주요 속성**:
  - 네트워크 정보: name, status, admin_state_up
  - 설정: shared, external, provider_network_type

#### Subnets
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_subnet"
- **수집 API**: `/v2.0/subnets`
- **주요 속성**:
  - CIDR: cidr, ip_version, gateway_ip
  - 설정: enable_dhcp, dns_nameservers

#### Security Groups
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_security_group"
- **수집 API**: `/v2.0/security-groups`
- **주요 속성**:
  - 규칙: security_group_rules
  - 메타데이터: description, tags

### 3. 스토리지 리소스

#### Volumes (Cinder)
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_volume"
- **수집 API**: `/v3/{project_id}/volumes/detail`
- **주요 속성**:
  - 볼륨 정보: name, status, size, volume_type
  - 연결: attachments, availability_zone
  - 메타데이터: metadata, bootable

### 4. 프로젝트 정보

#### Projects (Keystone)
- **매핑 테이블**: `cm_resource`
- **resource_type**: "openstack_project"
- **수집 API**: `/v3/projects`

**OpenStack API 응답 예시**:
```json
{
  "project": {
    "id": "project-12345",
    "name": "web-development",
    "description": "Project for web development team",
    "enabled": true,
    "domain_id": "default",
    "parent_id": null,
    "tags": ["development", "web"]
  }
}
```

**속성 매핑 규칙**:
```
cm_resource 테이블:
- uuid: project.id
- resource_name: project.name
- resource_desc: project.description

cm_resource_attr 테이블:
- enabled (boolean): project.enabled
- domain_id (string): project.domain_id
- parent_id (string): project.parent_id
- tags (json): JSON.stringify(project.tags)
```

**리소스 관계**:
- Parent: parent_id가 있는 경우 부모 프로젝트와 관계 설정

## 데이터 변환 및 처리 규칙

### 1. value_type 결정 규칙
```
- string: 문자열 값
- int: 정수형 값  
- float: 실수형 값
- boolean: true/false 값
- datetime: ISO 8601 형식 날짜/시간
- json: 객체나 배열 형태의 복합 데이터
```

### 2. JSON 직렬화 규칙
```
- 복합 객체: JSON.stringify() 사용
- null 값: 빈 문자열("")로 변환
- undefined: 속성에서 제외
```

### 3. 리소스 관계 설정 규칙
```
- Instance → Flavor: flavor.id 기반 관계 설정
- Instance → Image: image.id 기반 관계 설정
- Subnet → Network: network_id 기반 관계 설정
- Volume → Instance: attachments의 server_id 기반 관계 설정
- Project → Parent Project: parent_id 기반 관계 설정
```

### 4. 데이터 업데이트 정책
```
- UPSERT 방식: UUID 기준으로 기존 데이터 업데이트 또는 신규 생성
- 속성 전체 교체: 기존 cm_resource_attr 삭제 후 새로 생성
- 관계 재설정: 기존 cm_resource_relation 삭제 후 새로 생성
- 히스토리 보관: 변경사항을 히스토리 테이블에 기록
```

## 프로세스 흐름

### 1. 작업 스케줄링 (job-producer)
```
1. 스케줄러가 주기적으로 실행 (예: 5분마다)
2. dp_common.cm_provider 테이블에서 OpenStack 제공자 조회
3. 각 제공자별로 수집 작업을 Redis Queue에 등록
   - 작업 타입: "openstack_metadata_collection"
   - 페이로드: provider_id, collection_type, timestamp
```

### 2. 메타데이터 수집 (job-worker)
```
1. Redis Queue에서 작업 수신
2. Provider 정보 및 인증 설정 로드
3. OpenStack 클라이언트 초기화
4. 각 서비스별 메타데이터 수집:
   - Nova API → 인스턴스, 플레이버
   - Neutron API → 네트워크, 서브넷, 보안그룹
   - Cinder API → 볼륨, 스냅샷
   - Glance API → 이미지
   - Keystone API → 프로젝트, 사용자
5. 수집된 데이터를 표준 포맷으로 변환
6. Kafka로 데이터 전송
```

### 3. 데이터 적재 (cmp-data-common-process)
```
1. Kafka 메시지 수신
2. 데이터 검증 및 정제
3. 기존 데이터와 비교하여 변경사항 식별
4. dp_common 데이터베이스에 UPSERT 수행:
   - cm_resource: 리소스 기본 정보
   - cm_resource_attr: 리소스 상세 속성
   - cm_resource_relation: 리소스 간 관계
```

## 환경 설정

### OpenStack 연결 정보
```bash
# 인증 정보
JOB_WORKER_OPENSTACK_USERNAME=cmp-data-user
JOB_WORKER_OPENSTACK_PASSWORD=cloud1234
JOB_WORKER_OPENSTACK_DOMAIN_NAME=default

# 엔드포인트
JOB_WORKER_OPENSTACK_KEYSTONE_URL=http://192.168.31.7:15000

# 프로젝트 정보
JOB_WORKER_OPENSTACK_PROJECT_ID=openstackClient
JOB_WORKER_OPENSTACK_PROJECT_NAME=cmp-data
```

### 데이터베이스 연결
```bash
JOB_WORKER_DP_COMMON_DSN=maestro:changeme2024@tcp(127.0.0.1:3306)/dp_common?charset=utf8mb4&parseTime=True&loc=Local
```

### 큐 및 메시징
```bash
# Redis 큐
JOB_WORKER_REDIS_ADDR=127.0.0.1:6379
JOB_WORKER_ASYNQ_QUEUES=cloud-collector,priority-collector

# Kafka 브로커
JOB_WORKER_KAFKA_BROKERS=127.0.0.1:9092
```

## 개발 컨벤션

### 1. 모듈 및 패키지 명명 규칙
- **모듈명**: `example-app-go/job-worker`
- **패키지명**: 소문자, 단어 구분은 없음 (예: `openstack`, `collector`)
- **파일명**: 소문자, 언더스코어 구분 (예: `openstack_collector.go`)

### 2. 구조체 및 인터페이스 명명 규칙
- **구조체**: PascalCase (예: `OpenStackCollector`, `ResourceAttr`)
- **인터페이스**: PascalCase + `er` suffix (예: `Collector`, `Processor`)
- **메서드**: PascalCase (public), camelCase (private)

### 3. 데이터베이스 태그 규칙
- **GORM 태그 사용**: `gorm:"column:table_column_name"`
- **JSON 태그**: `json:"snake_case_field_name"`
- **테이블명**: `TableName()` 메서드로 명시적 정의

### 4. 환경 변수 규칙
- **접두사**: `JOB_WORKER_`로 시작
- **구분자**: 언더스코어 (`_`)
- **대문자**: 모든 문자 대문자

### 5. 로깅 규칙
- **로그 레벨**: DEBUG, INFO, WARN, ERROR
- **구조화 로깅**: logrus의 Fields 사용
- **컨텍스트**: 요청 ID 또는 작업 ID 포함

### 6. 에러 처리 규칙
- **에러 래핑**: `pkg/errors`의 `Wrap` 함수 사용
- **에러 체인**: 원본 에러 정보 보존
- **로깅**: 에러 발생 시점에서 로깅

## 개발 고려사항

### 1. 데이터 모델링 전략

#### Provider 설정
- **cm_provider_type**: id=1, name="OpenStack"으로 미리 등록
- **cm_provider**: 각 OpenStack 클러스터별로 등록
- **cm_config**: 인증정보는 암호화하여 저장 권장

#### Resource Type 정의
```sql
-- Resource Type Kind 예시
INSERT INTO cm_resource_type_kind (id, name, description) VALUES 
(1, 'compute', 'Computing Resources'),
(2, 'network', 'Networking Resources'),
(3, 'storage', 'Storage Resources');

-- Resource Type 예시
INSERT INTO cm_resource_type (id, resource_type_kind_id, name, description) VALUES 
(1, 1, 'openstack_instance', 'OpenStack Virtual Machine'),
(2, 1, 'openstack_flavor', 'OpenStack Instance Flavor'),
(3, 2, 'openstack_network', 'OpenStack Network'),
(4, 3, 'openstack_volume', 'OpenStack Block Volume');
```

### 2. 성능 고려사항

#### 수집 최적화
- **페이징 처리**: 대량 데이터는 페이지별로 수집
- **병렬 처리**: 서비스별 API 호출을 병렬로 처리
- **변경 감지**: 마지막 업데이트 시간 기준으로 델타 수집
- **연결 풀링**: OpenStack 클라이언트 연결 재사용

#### 데이터 저장 최적화
- **배치 처리**: 다량의 INSERT/UPDATE를 배치로 처리
- **인덱싱**: provider_id, uuid 조합에 복합 인덱스
- **파티셔닝**: 대용량 데이터 시 날짜별 파티셔닝 고려

### 3. 오류 처리 및 복구

#### API 호출 실패 처리
- **재시도 로직**: 네트워크 오류 시 지수 백오프로 재시도
- **Circuit Breaker**: 연속 실패 시 일정 시간 API 호출 중단
- **부분 실패 허용**: 일부 리소스 수집 실패 시에도 전체 작업 계속

#### 데이터 일관성
- **트랜잭션 관리**: 리소스와 속성 저장을 하나의 트랜잭션으로 처리
- **중복 제거**: UUID 기반 UPSERT로 중복 데이터 방지
- **히스토리 관리**: 변경 이력을 위한 히스토리 테이블 활용

### 4. 모니터링 및 알림

#### 수집 상태 모니터링
- **메트릭 수집**: Prometheus를 통한 수집 성공률, 소요시간 모니터링
- **로그 분석**: 구조화된 로그를 통한 오류 패턴 분석
- **알림 설정**: 수집 실패 시 Slack/이메일 알림

#### 데이터 품질 모니터링
- **데이터 검증**: 필수 속성 누락 여부 확인
- **일관성 검사**: OpenStack과 DB 간 데이터 일관성 주기적 검증
- **성능 모니터링**: 수집/저장 성능 지표 추적

---

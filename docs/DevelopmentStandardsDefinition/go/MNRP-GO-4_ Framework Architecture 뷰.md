# MNRP-GO-4: Framework Architecture 뷰

**페이지 ID**: 2107310158  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310158/MNRP-GO-4+Framework+Architecture  
**최종 수정**: 2025-08-13T10:24:45.200Z  
**작성자**: 최두영  
**경로**: MNRP-GO-4: Framework Architecture 뷰

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.07.23 |  |
|  | 2025.07.25 | 논리 아키텍처 뷰에 카프카 어뎁터 추가 |

none

## 1. 논리 아키텍처 뷰

2100201280792120120869871golang\_프레임워크\_구조.drawio66https://okestro.atlassian.net/wikigolang\_프레임워크\_구조.drawio01240.76000000000021110.5

---

## 2. 설명

### 2.1 Interface Adapter Layer

| **속성값** | **설명** |
| --- | --- |
| Gin Middleware (e.g. Auth, Logger) | - 인증, 로깅 등 공통 처리를 위한 Gin 기반 미들웨어. 요청 전/후 공통 로직 삽입에 사용됨. |
| Gin Engine | - HTTP 요청을 처리하는 핵심 엔진. 라우터 및 미들웨어를 등록하여 서버를 실행함. |
| Gin Router Register | - 각 API 엔드포인트에 대한 핸들러를 Gin 엔진에 등록하는 컴포넌트. |
| Exception Handler (Custom Middleware + Error Handler) | - 공통 예외 처리 미들웨어. 에러 발생 시 일괄 처리 및 로깅, 응답 포맷 설정 역할. |
| Request DTO / Response DTO | - 요청(Request)과 응답(Response) 데이터 구조를 정의한 객체. 외부와 통신 시 사용하는 명확한 구조체. |
| Controller (Handler Adapter) | - 요청을 받아 유스케이스(서비스 핸들러)를 호출하는 어댑터. 계층 간 연결을 담당. |
| Kafka Consumer Adapter | - Kafka 메시지 수신 및 핸들러 호출 (e.g. franz-go) |
| Kafak Evnet Handler | - Kafka 메세지를 수신 받아 유스케이스(서비스 핸들러)를 호출하는 어뎁터. 계층 간 연결을 담당당 |

### 2.2 Use Case Layer

| **속성값** | **설명** |
| --- | --- |
| Service Interface | - 서비스 로직을 추상화한 인터페이스. 의존성 역전을 통해 테스트 및 확장을 용이하게 만듦. |
| Service Handler | - 실제 비즈니스 유스케이스를 구현한 구조체. 컨트롤러로부터 호출되어 도메인 로직을 실행함. |
| Business Rule | - 핵심 비즈니스 규칙을 정의하는 영역. 정책, 조건, 계산 로직 등 도메인 고유 규칙을 처리함. |
| Domain Model | - 비즈니스 개체(Entity, VO 등)를 표현하는 구조체. 도메인 행위와 데이터를 캡슐화함. |
| Business Logic | - 도메인 모델을 활용한 실제 처리 로직. 외부 입출력과 무관한 순수한 내부 연산 중심. |
| Repository Interface | - 데이터 접근을 추상화한 인터페이스. 서비스는 이 인터페이스만 알며 구현체에는 의존하지 않음. |
| Repository Handler | - Repository Interface를 실제로 구현한 구조체. DB, OpenSearch, Prometheus 등의 데이터소스 접근 책임. |

### 2.3 Infrastructure Layer

| **속성값** | **설명** |
| --- | --- |
| Kafka | - 메시지 브로커 클라이언트. 비동기 이벤트 처리 또는 데이터 전송에 활용. |
| AWS Client | - AWS SDK를 통한 S3, CloudWatch, EC2 등 AWS 자원 접근을 위한 클라이언트. |
| NCP Client | - Naver Cloud Platform(NCP) API 호출을 위한 클라이언트. VM, 네트워크 등 자원 제어에 사용. |
| vSphere Client | - VMware vSphere의 메타데이터 및 이벤트 수집을 위한 클라이언트. VM, 디스크, 이벤트 조회 기능 포함. |
| Vault Client | - HashiCorp Vault와 연동하여 보안 자격증명(Secrets, Token 등)을 안전하게 조회할 수 있도록 지원. |

### 2.4 Common Package Layer

| **속성값** | **설명** |
| --- | --- |
| Gorm | - Go 언어 ORM(Object Relational Mapping) 라이브러리. MariaDB 등 관계형 DB 연동 시 사용. |
| OpenSearch / ElasticSearch | - 로그 및 메트릭 데이터 저장소와 연동하는 클라이언트. 검색 및 집계 처리 기능 담당. |
| Redis | - 캐시, 세션 저장소, 큐 처리 등에 사용되는 인메모리 데이터 저장소 클라이언트. |
| Scheduler | - 주기적으로 반복 작업을 수행하는 스케줄러 기능을 제공. Cron 또는 타이머 기반 트리거 구성에 사용. |
| WorkerPool | - goroutine을 효율적으로 관리하기 위한 워커풀 유틸리티. 병렬 처리 및 리소스 최적화를 위해 사용됨. |

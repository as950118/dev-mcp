# MNRP-BE-3 : 어플리케이션 설정

**페이지 ID**: 2107244632  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244632/MNRP-BE-3  
**최종 수정**: 2025-08-13T09:39:11.359Z  
**작성자**: 최두영  
**경로**: MNRP-BE-3 : 어플리케이션 설정

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.10 | 초안 작성 |

none

## 1. 목적

본 문서는 내부 어플리케이션의 구성 통일성과 운영 효율성을 위해 설정 파일의 기본 정책을 정의합니다.
환경별 관리 용이성, CI/CD 자동화, 모니터링 및 장애 대응 효율을 고려하여 작성되었습니다.

---

## 2. 설정 방식

- 설정 파일은 기본적으로 `application.yaml`을 사용한다.
- 환경별 설정은 configmap 기반 외부에 주입하는 방식으로 분리하고, `application.yaml`로 분리 관리한다.

---

## 3. 설정 항목

### 3.1 어플리케이션 버전

```yml
application:
  name: maestro-finops
  version: 1.0.3  # CI/CD 시 자동 반영, git commit 주소 등 활용
```

- 버전은 git tag 또는 CI 환경변수에서 주입(환경변수 범위 : 전체 제품)
- 배포 추적 및 롤백 시 중요 정보로 활용됨

---

### 3.2 포트 설정

```yml
server:
  port: 8080 
```

- 기본 포트는 `8080` 사용
- 충돌 우려 시 서비스별 포트 정책 가이드에 따라 지정

---

### 3.3 로깅 정책

```yml
logging:
  level:
    root: INFO
    com.example: DEBUG
  pattern:
    console: "%d{yyyy-MM-dd HH:mm:ss} [%thread] %-5level %logger{36} - %msg%n"
  file:
    name: /var/log/app/app.log
```

- 기본 로그 레벨은 `INFO`, 일부 환경 `DEBUG` 조정
- 운영 환경에서는 `DEBUG` 지양
- 로그는 파일 및 표준 출력 모두 기록
- 상세한 로그 포맷, 레벨은 MNRP-BE-6 참고

  - MNRP-BE-6 : Logging & Transaction Policy

---

### 3.4 프로파일 구분

```yml
spring:
  profiles:
    active: dev
```
- `dev`, `stage`, `prd` 구분
- 운영 배포 시 `prd` 외 다른 프로파일 비활성화
- 필요시 `local` 추가 정의 가능

---

### 3.5 개발환경/빌드 정보

```yml
build:
  time: ${BUILD_TIME}  # CI 시점 주입
  commit: ${GIT_COMMIT}
  branch: ${GIT_BRANCH}
```

- git 정보는 CI 파이프라인에서 주입되도록 설정
- `/actuator/info` 엔드포인트에서 조회 가능

---

### 3.6 헬스 체크 설정

```yml
management:
  endpoints:
    web:
      exposure:
        include: "health,info"
  health:
    livenessstate:
      enabled: true
    readinessstate:
      enabled: true

```

- `/actuator/health` 기반 liveness/readiness 체크 활성화(적용범위 : Java, Go, Vue)
- Kubernetes 및 모니터링 연동 고려

---

### 3.7 보안 및 접근 제어

```yml
server:
  forward-headers-strategy: native

spring:
  security:
    csrf:
      enabled: false
```
- 내부 서비스에 대해서는 CSRF 비활성화
- 외부 노출 시 Security Layer 적용 필수

---

## 4. 설정 파일 예외 처리

- 환경 변수와 충돌하거나, 서비스별 특수 요구사항이 있는 경우 예외 설정 가능
- 예외사항은 별도 문서(예: `service-config-exceptions.md`)에 기록 및 승인 후 적용하고, 각 모듈에 대한 Readme 파일에 기록한다.

---

## 5. 기타 권고 사항

- 설정 파일은 Git 저장소 내 관리하되, 시크릿 정보는 `.gitignore` 및 시크릿 매니저 활용
- 환경 변수(`ENV VAR`) 우선순위를 고려한 구조 설계

---

# 참고 사항

## 1.로드맵 검토

- 설정 정책에 따른 정적 분석 도구 연동 검토
- 통합 설정 검증 툴 적용 (예: `Spring Cloud Config + Consul` 등)

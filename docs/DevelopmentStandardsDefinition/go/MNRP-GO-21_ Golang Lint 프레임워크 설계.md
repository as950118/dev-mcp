# MNRP-GO-21: Golang Lint 프레임워크 설계

**페이지 ID**: 2107310699  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310699/MNRP-GO-21+Golang+Lint  
**최종 수정**: 2025-08-13T10:28:09.016Z  
**작성자**: 최두영  
**경로**: MNRP-GO-21: Golang Lint 프레임워크 설계

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.07.31 | 초안 작성 |
|  | 2025.08.12 | 린트 설치 최신버전 가이드 작성 |

none

## 1. 개요

코드 품질과 일관성을 보장하기 위해 golangci-lint 기반의 통합 Lint 프레임워크를 도입하였습니다.
CI 파이프라인뿐 아니라, **커밋 전 모든 개발자가 로컬에서 lint를 실행**하여 사전에 코드 품질을 확보하는 것을 목표로 합니다.

---

## 2. 목적

- 코드 스타일, 버그, 오타, 불필요한 코드 등 사전 감지
- 팀 내 코드 일관성 및 가독성 향상
- 리뷰어와 개발자 모두의 피로도 감소, 생산성 향상

---

## 3. Lint 프레임워크 구성도

---

## 4. 주요 Linter 및 정책

- **govet**: Go 내장 정적 분석
- **errcheck**: error 체크 누락 감지
- **staticcheck**: 신뢰도 높은 버그 탐지
- **revive**: 스타일/명명 규칙 검사 (revive.toml로 세부 설정)
- **gosimple, unused, typecheck, ineffassign, gocritic, gofmt**: 코드 단순화, 미사용 변수, 타입, 대입, 포맷 등

### 4.1 revive.toml 주요 정책

- 패키지/Export 함수 주석 필수
- 팀 약어(예: id, db, api) 허용
- 에러 네이밍/문장 규칙
- 테스트 파일 내 blank import 허용 등

---

## 5. golangci-lint 설치 방법

```sh
# 특정 버전(예: v2.3.1)
go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.3.1
```

설치 확인:
```sh
golangci-lint --version
```

---

## 6. 개발자 권장 워크플로우

1. 코드 작성/수정
2. 커밋 전
```sh
golangci-lint run
```
   명령으로 전체 코드 lint 검사
3. Lint 에러 발생 시 즉시 수정 후 재검사
4. Lint 통과 후 커밋 및 푸시 진행
5. PR 생성 시 CI에서 lint 자동 검증

> *⚠️ **반드시 커밋 전 로컬에서 lint를 실행**하여 CI 실패를 사전에 방지하세요.*

---

## 7. 예시: golangci-lint 실행 방법

```sh
# 전체 프로젝트 검사
golangci-lint run

# 특정 디렉토리만 검사
golangci-lint run ./<돌리고자 하는 디렉토리 하위>... --config <config 파일 경로>
```

---

## 8. 참고

- [.golangci.yml] : lint 종류, 옵션 통합 관리

```yml
# .golangci.yml  (for golangci-lint v2.x)
version: "2"

run:
  timeout: 5m
  tests: true
  concurrency: 0
  modules-download-mode: readonly

linters:
  # v2: disable-all 대신 default 사용 (none|fast|standard|all)
  default: none
  enable:
    - govet
    - errcheck
    - staticcheck
    - unused
    - ineffassign
    - gocritic
    - revive
  settings:
    gocritic:
      enabled-tags: [performance, style, diagnostic]
    revive:
      severity: warning
      rules:
        - name: atomic
        - name: line-length-limit
          severity: error
          arguments: [150]
        - name: unexported-return

  # v2: 제외 규칙은 exclusions.rules 로 작성
  exclusions:
    rules:
      # 테스트 파일에서 errcheck만 제외
      - path: _test\.go
        linters: [errcheck]
      # 생성/모킹/프로토/스트링거 등 광역 제외
      - path: ".*_mock\\.go|.*\\.pb\\.go|.*\\.pb\\.gw\\.go|.*_string\\.go|.*generated.*\\.go"
        linters: [govet, errcheck, staticcheck, unused, ineffassign, gocritic, revive]

# v2: 포매터 분리
formatters:
  enable:
    - gofmt
```

- [golangci-lint 공식 문서](https://golangci-lint.run/usage/)

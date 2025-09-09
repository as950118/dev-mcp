# MNRP-GO-19: 날짜/공통 설계

**페이지 ID**: 2107310659  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310659/MNRP-GO-19  
**최종 수정**: 2025-08-13T10:27:09.987Z  
**작성자**: 최두영  
**경로**: MNRP-GO-19: 날짜/공통 설계

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.08.04 | 초안 작성 |

none

## 1. 개요

본 모듈은 시스템 전반에서 일관된 시간(Timestamp) 처리와 포맷, 유효성 검증, 변환 기능을 제공합니다.
Java 진영의 TimestampConverter, Formatter, Validator, DTO 구조와 동일한 목적과 역할을 수행하며, Go 언어 환경에 맞게 단순화 및 최적화되었습니다.
공통 시간 처리 로직의 중복을 방지하고, 유지보수성과 테스트 용이성을 높이기 위해 설계되었습니다.

---

## 2. 디렉토리 구조

```
time/
├── README.md
├── time.go
├── converter/
│   ├── converter.go
│   └── converter_test.go
├── formatter/
│   ├── formatter.go
│   └── formatter_test.go
├── validator/
│   ├── validator.go
│   └── validator_test.go
├── vo/
│   └── time.go
```
---

## 3. 주요 기능

- **converter**
  타임스탬프와 time.Time 간 상호 변환 함수 제공
  (예: ToTimestampFromLocal, ToLocalDateTime 등)
- **formatter**
  타임스탬프를 로그/화면/파일명 등 다양한 포맷 문자열로 변환
- **validator**
  타임스탬프의 유효성, 범위, 미래/과거 여부 검증
- **vo**
  시간 관련 Value Object 및 타입 정의
- **constant**
  시간 포맷, 범위 등 상수 정의

---

## 4. 사용 예시

```go
import (
    "pkg/time/formatter"
    "pkg/time/validator"
    "pkg/time/converter"
)

// 유효성 검사
if validator.IsValid(ts) { ... }

// 로그 포맷 변환
logStr := formatter.ToLogFormat(ts)

// time.Time <-> timestamp 변환
nowTs := converter.GetCurrentTimestamp()
localTime, _ := converter.ToLocalDateTime(nowTs)
```

---

## 5. 테스트 및 품질

- 각 하위 패키지별로 단위 테스트 파일(\*\_test.go) 제공
- 정상/비정상/경계값/예외 케이스까지 폭넓게 커버
- `go test ./...`

  명령으로 전체 자동화 테스트 가능

---

## 6. 코드 스타일

- 변수명은 명확하게, 예외 처리는 꼼꼼하게
- 주석은 한글, 로그는 영어

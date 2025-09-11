# MNRP-BE-12: 날짜 및 시간 표시 정책

**페이지 ID**: 2107244860  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244860/MNRP-BE-12  
**최종 수정**: 2025-08-13T09:39:14.768Z  
**작성자**: 최두영  
**경로**: MNRP-BE-12: 날짜 및 시간 표시 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.08 | 초안 작성 |

none

## 1. 목적

시스템에서 날짜 및 시간을 **일관되고 정확하게 관리**하기 위해, DB 및 API, 화면단에서 `TIMESTAMP`를 기준으로 처리하는 표준 정책을 정의합니다.

---

## 2. 표준 포맷 TIMESTAMP 정책

- UNIX 시간으로, **1970년 1월 1일 00:00:00 UTC**로부터의 경과 시간을 초(또는 밀리초)로 표현한 정수 값 표시
- 시간대(타임존)와 독립적으로 시간 비교, 정렬이 가능하여 **서버, 어플리케이션 간 일관성 유지**

## 3. 표준 포맷 정의

| 항목 | 포맷 | 예시 | 설명 |
| --- | --- | --- | --- |
| DB 저장 | `TIMESTAMP` | 1720516200 | 초 단위, UTC 기준 |
| JSON 응답 | `number` | 1720516200000 | 밀리초 단위, 클라이언트가 직접 포맷 변환 |
| 로그/파일명 | `yyyyMMdd_HHmmss` | 20250709\_142000 | 디버깅 및 정렬 목적의 시각 표시 |
| 사용자 화면 | `yyyy-MM-dd HH:mm:ss` | 2025-07-09 14:20:00 | 타임존 적용된 가독성 포맷 |

## 4. API 응답/요청 정책

### ✅ 응답

- 모든 `LocalDateTime`, `ZonedDateTime` 등 시간 객체는 `timestamp`로 변환하여 반환
- \*\*밀리초 기준 (`Long`)\*\*으로 응답
```json
{
  "createdAt": 1720516200000
}
```

### ✅ 요청

- 클라이언트는 `timestamp` (밀리초)로 전달

```json
{
  "from": 1720430000000,
  "to": 1720516200000
}
```

## 5. 화면 처리 정책

| 항목 | 설명 |
| --- | --- |
| 변환 시점 | 클라이언트에서 `timestamp`를 가독성 있는 시간 포맷으로 변환 |
| 타임존 적용 여부 | 기본적으로 사용자의 브라우저/설정 타임존을 기준으로 표시 |

## 6. 장점 및 주의사항

### ✅ 장점

- 타임존에 영향을 받지 않음
- 시간 비교, 정렬 연산이 간단
- API 간 통신 시 직관적이고 일관된 처리 가능

### ⚠️ 주의사항

- 클라이언트 화면에 직접 timestamp를 표시하지 않도록 주의
- `timestamp` → 로컬 시각으로 변환 시 타임존 반드시 고려
- Java21 을 사용함에 따라 Thread-safe

### ‼️ Thread-Safe하지 않은 메소드 사용 주의 사항 ‼️

Java 21은 멀티스레드(특히 Virtual Thread) 환경에서 높은 동시성을 지원하지만, 다음과 같은 Thread-safe하지 않은 메소드를 사용할 경우 다음과 같은 문제가 발생할 수 있으므로 주의가 필요하다.

### ⛔️ Thread-safe 하지 않은 날짜/시간 관련 클래스 및 메서드

| 클래스 | 설명 |
| --- | --- |
| `java.text.SimpleDateFormat` | **Thread-safe 하지 않음.** 내부적으로 `Calendar` 객체를 공유하며, 다중 쓰레드 환경에서 동시 접근 시 예기치 않은 결과를 반환할 수 있음. |
| `java.util.Calendar` | 자체적으로 mutable하며, 쓰레드 간 공유 시 동기화가 필요함. |
| `java.util.Date` | 대부분의 메서드가 deprecated 되었으며, mutable 특성상 동기화 이슈 존재. |

---

## ✅ Thread-safe한 대안

| 클래스 | 설명 |
| --- | --- |
| `java.time.format.DateTimeFormatter` | **Thread-safe**, immutable 구조. Java 8 이상의 `java.time` 패키지 사용 권장 |
| `java.time.LocalDate`, `LocalDateTime`, `ZonedDateTime` | 모두 immutable하며 Thread-safe |
| `java.time.Instant` | 타임스탬프 표현용, Thread-safe |

## 7. 예외처리

- `0`, `null`, 음수값은 유효한 시각이 아니므로 **예외 처리** 필요
- `9999999999999`처럼 지나치게 큰 값은 의도치 않은 오버플로우 발생 가능

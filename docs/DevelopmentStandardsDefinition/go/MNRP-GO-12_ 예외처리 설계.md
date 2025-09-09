# MNRP-GO-12: 예외처리 설계

**페이지 ID**: 2107310480  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310480/MNRP-GO-12  
**최종 수정**: 2025-08-13T10:25:44.703Z  
**작성자**: 최두영  
**경로**: MNRP-GO-12: 예외처리 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |
|  | 2025.07.25 | 구성도 추가 및 정리 |

---

# 목차

none

---

# 1. 개요

본 문서는 Golang 기반 프로젝트에서 발생하는 예외 및 에러 상황에 대한 처리 절차를 명확히 하여, 서비스의 신뢰성을 높이고 일관된 에러 응답 체계를 갖추는 것을 목적으로 합니다.

---

# 2. 에러 처리 절차

## 2.1 에러 발생 및 감지

에러는 비즈니스 로직 또는 외부 시스템과의 연동 과정에서 발생할 수 있습니다. Golang에서는 에러를 반환 값(`error`)으로 명시적으로 전달하고, panic은 예기치 못한 심각한 오류 상황에만 사용하도록 합니다.

## 2.2 표준적인 에러 반환 방식

에러 함수(`Error`/`Errorf`)는 반드시 명시적으로 에러를 반환하며, 다음과 같은 방식으로 에러를 생성하고 처리합니다.

```go
// 표준 에러 생성 및 반환 예시
if err != nil {
  return fmt.Errorf("작업 설명: %w", err)
} 
```

## 2.3 Panic 발생 시 복구 절차

HTTP 핸들러나 별도의 고루틴에서 발생하는 panic을 복구하기 위해 **defer-recover(지연된 복구)** 패턴을 사용합니다. 예시는 다음과 같습니다.

```go
func PrometheusMiddleware() gin.HandlerFunc {
  return func(c *gin.Context) {
    // ...기타 로직...
    
    defer func() {
      if r := recover(); r != nil {
        log.Errorf("Panic 발생: %v", r)
        httpPanics.WithLabelValues(c.HandlerName()).Inc() // 메트릭 수집
        c.AbortWithStatus(http.StatusInternalServerError) // HTTP 500 반환
      }
    }()

    // ...기타 로직...
  }
}
```

- 미들웨어 진입 시 이 익명 함수가 defer로 등록됩니다.
- 이후 핸들러 실행 도중 panic이 발생하면 스택이 **언와인드(unwind)되면서 이 defer가 호출\***됩니다.
- panic 발생 시 메트릭을 통해 모니터링 시스템(Prometheus)에 기록합니다.
- HTTP 상태코드 500과 함께 즉각적으로 사용자에게 에러를 반환합니다.

> 💡**unwind되면서 defer 호출\*** 이란?
>
> panic이 발생했을 때 호출 스택(call stack)을 아래 방향으로 하나씩 풀어 내려가며(=함수에서 빠져나오며) 각 프레임에 등록된 defer 문들을 실행하는 과정을 말합니다.
>
> 구체적인 절차를 설명하면 다음과 같습니다.
>
> 1. 어떤 함수에서 panic이 발생하면 그 즉시 해당 함수의 실행이 중단됩니다.
> 2. 그 함수에 등록되어 있던 defer들이 **역순(LIFO)** 으로 실행됩니다.
> 3. `recover()`를 호출하지 않는 한, panic은 바로 아래 호출한 함수로 “전파”되고, 그 함수 역시 2단계를 반복합니다.
> 4. 이렇게 스택 프레임이 차례로 해제되면서(=unwind) defer들이 모두 실행되고, 중간에 `recover()`가 호출되면 panic 전파가 멈추고 복구됩니다.
> 5. 끝까지 `recover()`가 없으면 최종적으로 프로그램이 비정상 종료합니다.
>
> 따라서 **“스택 언와인드하면서 defer를 호출한다”**는 표현은 **“위에서부터 차례로 함수 호출을 종료하면서 defer들을 실행하고, 필요하면** `recover()`**로 panic을 잡는 과정”**을 가리킵니다.

---

# 3. 에러 처리 구조 (예외 처리 패키지)

프로젝트에서는 `lib/pkg`의 예외 처리 관련 패키지(`exception`)를 통해 공통적으로 사용 가능한 커스텀 에러와 헬퍼를 제공합니다.

- 패키지 경로: `lib/pkg/exception`
- 주요 역할

  - 커스텀 에러 타입 정의
  - 공통적인 에러 처리 헬퍼 제공

## 3.1 커스텀 에러 타입

비즈니스 로직에서 의미 있는 에러를 보다 명확하게 나타내기 위해 커스텀 에러 타입을 정의합니다.

```go
type ResourceNotFoundError struct {
    Resource string
    ID       string
}

func (e *ResourceNotFoundError) Error() string {
    return fmt.Sprintf("%s with ID %s not found", e.Resource, e.ID)
}
```

---

# 4. HTTP 계층 에러 처리

프로젝트에서 HTTP 계층의 에러 처리는 Gin 프레임워크 기반으로 이루어집니다.

## 4.1 HTTP 서버의 Lifecy

```go
lc.Append(fx.Hook{
    OnStart: func(ctx context.Context) error {
        log.Info("Gin HTTP 서버 시작")
        go func() {
            if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
                log.Fatalf("Gin 서버 오류: %v", err)
            }
        }()
        return nil
    },
    OnStop: func(ctx context.Context) error {
        log.Info("Gin HTTP 서버 종료")
        return server.Shutdown(ctx)
    },
})
```

## 4.2 Gin에서의 표준 에러 응답

Gin에서는 에러 발생 시 일관된 형태의 JSON 응답을 제공합니다.

```go
c.JSON(http.StatusInternalServerError, gin.H{
    "status":  "error",
    "message": "서버 내부 에러가 발생했습니다.",
})
```

---

# 5. 외부 시스템 연동 시 에러 처리

외부 시스템 연동 과정에서 HTTP 통신 에러가 발생하면 명확한 에러 메시지와 함께 로그를 남깁니다.

```go
resp, err := client.Do(req)
if err != nil {
    return fmt.Errorf("HTTP 요청 실패: %v", err)
}
if resp.StatusCode != http.StatusOK {
    body, _ := io.ReadAll(resp.Body)
    return fmt.Errorf("HTTP 요청 실패 [%d]: %s", resp.StatusCode, string(body))
}
```

---

# 6. 로깅과 모니터링

- 모든 에러 및 예외 상황은 반드시 로그로 기록되어야 하며, 수준(Info, Warn, Error)에 맞게 적절히 구분하여 기록합니다.
- 메트릭 시스템(Prometheus)을 통해 에러 빈도 및 유형을 모니터링하여, 시스템의 상태를 지속적으로 점검할 수 있도록 합니다.

---

# 7. 개발 시 유의사항

- Panic은 비즈니스 로직의 정상적인 흐름에서 사용을 지양하고, 시스템이 복구 불가능한 상태에 빠졌을 때만 한정적으로 사용합니다.
- 함수 호출 시 반환된 에러는 절대로 무시하지 말고, 반드시 처리하거나 명시적으로 로그로 기록해야 합니다.
- 에러 메시지는 문제의 원인을 명확히 전달할 수 있도록 상세히 작성합니다.

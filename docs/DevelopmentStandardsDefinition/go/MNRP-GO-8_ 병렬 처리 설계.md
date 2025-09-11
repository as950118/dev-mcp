# MNRP-GO-8: 병렬 처리 설계

**페이지 ID**: 2107310303  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310303/MNRP-GO-8  
**최종 수정**: 2025-08-13T10:25:25.224Z  
**작성자**: 최두영  
**경로**: MNRP-GO-8: 병렬 처리 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |

none

## 1. 개요

Go 언어는 CSP(Communicating Sequential Processes) 모델에 기반한 병행성(concurrency)을 제공하며, `goroutine`과 `channel`을 핵심 구성요소로 사용하여 고성능 병렬 시스템을 단순하게 설계할 수 있도록 지원합니다.

본 문서는 Go 기반 시스템에서 병렬 처리 설계를 체계화하고 goroutine leak 방지, context 기반 제어, 동기화 기법, 패턴 활용, 실전 예제 및 테스트 전략까지 아우르는 실무 설계 가이드를 제공합니다.

---

## 2. 병렬 처리 개념 및 원칙

### 2.1 병렬 vs 병행

- **Concurrency (병행성)**: 논리적으로 동시에 실행되는 흐름 (Go가 기본 제공)
- **Parallelism (병렬성)**: 물리적으로 동시에 실행되는 흐름 (CPU 코어 수 활용)

### **2.2 OS 스레드와 goroutine의 차이점**

- goroutine은 경량 스레드, Go 런타임이 M:N 스케줄링 (GOMAXPROCS)
- syscall 등에서 OS 스레드 블록 주의

  - goroutine 내부에서 장시간 걸리는 파일/네트워크 작업은 반드시 **context timeout, cancel 등으로 제어**해줘야 함.
  - 너무 많은 goroutine이 동시에 블로킹 syscall에 진입하면, Go의 경량성 이점을 잃고 OS 스레드 폭증 현상이 발생할 수 있음.
  - 예를 들어, "동시에 수백만 개의 파일을 goroutine에서 한 번에 open/read"하는 구조는 매우 위험함.

### **2.3 Go의 메모리 모델**

- happens-before 보장

  - "A라는 작업이 끝난 뒤 B라는 작업이 실행된다는 것이 메모리/프로그램적으로 반드시 보장되는 순서"

### 2.4 설계 원칙

- goroutine은 반드시 종료 가능하게 설계할 것
- context를 통한 제어 흐름 유지
- channel, mutex, WaitGroup 등의 동기화 도구의 명확한 목적 구분
- 외부 자원 호출 시 timeout 강제

---

## 3. goroutine과 context 설계

### 3.1 goroutine 생성

```go
go func() {
   // 비동기 작업
}()
```

### 3.2 goroutine 제어: context

```go
ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
defer cancel()

go func(ctx context.Context) {
    select {
    case <-ctx.Done():
        fmt.Println("cancelled")
        return
    case data := <-someCh:
        fmt.Println("received:", data)
    }
}(ctx)
```

### 3.3 goroutine leak 방지 체크리스트

- goroutine은 반드시 종료 조건을 가지는가?
- `defer wg.Done()` 또는 종료 시점 제어가 명확한가?
- `select { case <-ctx.Done(): ... }` 처리가 포함되어 있는가?
- goroutine 내부의 블로킹 작업(API, 채널 수신 등)이 `context`로 제한되는가?
- 공유 자원 접근 시 lock 또는 동기화가 필요한가?
- 채널 송수신이 닫히거나 영원히 대기 상태가 되지 않도록 설계되어 있는가?

---

## 4. 동기화 도구

### 4.1 sync.WaitGroup

- 여러 개의 goroutine의 종료를 동시에 기다릴 때 사용합니다.
- goroutine이 모두 종료될 때까지 메인 흐름을 블로킹하여 안전한 종료를 보장합니다.

### 4.2 sync.Mutex / RWMutex

- 동시에 여러 goroutine이 접근하는 공유 자원(map, slice 등)의 데이터 일관성을 위해 사용합니다.
- Mutex는 읽기/쓰기에 모두 잠금을 걸고, RWMutex는 읽기는 여러 goroutine에서 동시에 가능하게 최적화할 수 있습니다.

### 4.3 channel

- goroutine 간 안전하고 직관적인 데이터 전달 및 동기화 수단입니다.
- 채널을 통해 메시지나 이벤트를 전달하고, 흐름 제어나 병렬 작업 결과 수집에도 사용됩니다.

```go
ch := make(chan int, 10)
ch <- 1
val := <-ch
```

### 4.4 sync.Once, sync.Cond

- sync.Once는 여러 goroutine에서 한 번만 특정 초기화 코드가 실행되도록 보장합니다.
- sync.Cond는 조건 변수 패턴으로, 여러 goroutine이 조건이 만족될 때까지 기다렸다가 일괄적으로 깨어날 수 있게 합니다.

---

## 5. 병렬 처리 디자인 패턴

### 5.1 Fan-out / Fan-in

- 하나의 입력 소스를 여러 goroutine에 분배(fan-out)하여 처리 효율을 높이고,
  처리 결과를 다시 하나의 채널이나 데이터 구조로 모으는(fan-in) 패턴입니다.

2100202021278720162814351fan\_out\_fan\_in11https://okestro.atlassian.net/wikifan\_out\_fan\_in01091691

### 5.2 Worker Pool

- 고정된 수의 goroutine(워커)로 대량의 작업을 처리하여,
  과도한 goroutine 생성에 의한 리소스 낭비를 방지하고 안정적인 성능을 유지합니다.

2100202027839220162814351worker\_pool11https://okestro.atlassian.net/wikiworker\_pool01393.0000000000002518.0000000000001

### 5.3 Pipeline 패턴

- 여러 단계의 데이터 처리 과정을 각 goroutine과 채널로 연결하여,
  스트림 형태로 데이터를 순차적이면서 병렬로 처리할 수 있게 만드는 구조입니다.

201020162814352021720066pipeline\_패턴111https://okestro.atlassian.net/wikipipeline\_패턴01418.9999999999995212.00000000000006

### 5.4 Context Propagation

- 각 작업 단계에 context를 명시적으로 전달해,
  전체 흐름에 timeout이나 cancel 신호를 일관되게 전파하고 리소스 정리를 쉽게 할 수 있습니다.

201020162814352021818371context\_propagation111https://okestro.atlassian.net/wikicontext\_propagation0879531

### 5.5 Errgroup 패턴

- golang.org/x/sync/errgroup 패키지를 이용해,
  여러 goroutine의 실행 중 하나라도 에러가 발생하면 즉시 취소 신호를 전파하고 에러를 모아 관리할 수 있습니다.

201020162814352021949443에러\_그룹\_패턴111https://okestro.atlassian.net/wiki에러\_그룹\_패턴01285583

---

## 6. 실전 예제: goroutine을 이용한 워커풀 구현

```go
type Job struct {
    ID int
}

type WorkerPool struct {
    Jobs chan Job
    Workers int
}

func (wp *WorkerPool) Run(ctx context.Context) {
    var wg sync.WaitGroup
    for i := 0; i < wp.Workers; i++ {
        wg.Add(1)
        go func() {
            defer wg.Done()
            for {
                select {
                case <-ctx.Done():
                    return
                case job := <-wp.Jobs:
                    fmt.Printf("Working on job %d\n", job.ID)
                }
            }
        }()
    }
    wg.Wait()
}
```

---

## 7. 테스트 전략 및 안정성

### 7.1 유닛 테스트

- goroutine 내부 로직 분리하여 테스트 용이하게 구성

### 7.2 race detector 사용

```go
go test -race ./...
```

### 7.3 context timeout 테스트

```go
ctx, cancel := context.WithTimeout(context.Background(), 100*time.Millisecond)
defer cancel()
```

### 7.4 benchmark 및 프로파일링

```go
go test -bench . -benchmem
```

---

## 8. 참고문헌/링크

- [Go 공식 동시성 패턴 문서](https://go.dev/doc/effective_go#concurrency)
- [Uber Go Style Guide](https://github.com/uber-go/guide/blob/master/style.md)
- [Banksalad Go Best Practice](https://blog.banksalad.com/tech/go-best-practice-in-banksalad/)
- [Go Concurrency Patterns: Pipelines and cancellation](https://go.dev/blog/pipelines)

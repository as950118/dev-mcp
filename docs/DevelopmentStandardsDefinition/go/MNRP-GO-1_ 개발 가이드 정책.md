# MNRP-GO-1: 개발 가이드 정책

**페이지 ID**: 2107310085  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310085/MNRP-GO-1  
**최종 수정**: 2025-08-13T10:05:24.724Z  
**작성자**: 최두영  
**경로**: MNRP-GO-1: 개발 가이드 정책

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.07.21 | 초안 작성 |
|  | 2025.08.01 | 문구 정리 |
|  | 2025.08.06 | 1.6, 1.7, 1.9 추가 설명 추가 |

none

## 1. 코딩 프랙티스

### 1.1 Don’t panic

- 프로덕션 런타임(서버가 올바르게 시작되어 요청을 처리할 수 있는 상태)에선 절대 panic을 발생시키지 않음
- 프로세스를 종료시키는 fatal도 마찬가지로 사용하지 않음
- panic은 다른 언어의 try, catch 문법처럼 예외처리를 위한 것이 아님
- 대신 모든 fatal, panic은 `main.go`같은 서버 애플리케이션 초기화 시점에만 빠른 실패를 위해 사용함
- 의도치 않은 panic에 대비해 서버 인터셉터 혹은 미들웨어로 recovery 체인을 추가하는게 권장됨 (e.g. [echo의 미들웨어](https://echo.labstack.com/docs/middleware/recover), [grpc 인터셉터](https://pkg.go.dev/github.com/grpc-ecosystem/go-grpc-middleware/recovery))
- 같이 보면 좋을 문서

  - [Effective Go - Panic](https://go.dev/doc/effective_go#panic)
  - panic과 recover에 관한 자세한 내용은 [Recover function in Go (Golang)](https://gosamples.dev/recover/) 참고

---

### 1.2 Panic을 낼 수 있는 함수는 must prefix 붙이기

- 내부에서 panic이 발생할 수 있다면 must prefix를 붙이는게 관례 (e.g. `regexp.MustCompile()`, `netip.MustParseAddr()`)
- must 류 함수는 주로 `main.go`같은 초기화 시점에서만 사용
```go
// MustAtoi parses the string value as an int value.
// This function panics on error.
func MustAtoi(s string) int {
	i, err := strconv.Atoi(s)
	if err != nil {
		panic(err)
	}
	return i
}
```
---

### 1.3 Panic vs Fatal

- Go 언어에서 `panic`과 `fatal`은 프로그램 실행 중 치명적인 오류를 처리할 때 사용되지만, 동작 방식과 사용 목적에 차이가 있습니다.

  - **출력 방식**

    - `panic`: 스택 트레이스를 포함하여 `stderr`에 출력합니다.
    - `fatal`: 스택 트레이스 없이 현재 설정된 `output`에만 출력하며, `os.Exit(1)`을 호출합니다.
  - **defer 함수 실행 여부**

    - `panic`: 종료 전에 `defer`로 등록된 함수를 실행합니다.
    - `fatal`: `os.Exit(1)`로 즉시 종료되므로 `defer` 함수가 실행되지 않습니다.
  - **사용 시 고려 사항**

    - 런타임 로직에서 `panic`이나 `fatal`을 직접 호출하는 상황은 일반적으로 바람직하지 않으며, 이는 오류 처리가 적절히 설계되지 않았음을 의미할 수 있습니다.
    - 특정 상황에서는 스택 트레이스가 간결한 `fatal`이 유용할 수 있으며,
      테스트 코드에서는 문제 원인 파악을 위해 스택 트레이스를 남기는 `panic`을 활용하기도 합니다.

---

### 1.4 Panic safe goroutine

Go의 goroutine은 기본적으로 fire-and-forget(죽어도 아무도 책임지지 않음) 방식입니다.
즉, 고루틴 내부에서 panic이 발생하더라도 명시적으로 처리하지 않으면 프로그램 전체가 종료될 수 있습니다.

이를 해결하기 위해 panic-safe한 goroutine 관리 방식이 필요하며, 본 문서에서는 단계별 진화 과정을 설명하고, PanicSafeGroup 유틸리티를 통해 안전하게 goroutine을 실행하는 방법을 설명합니다.

**처리 방식 진화 흐름**

| 단계 | 설명 |
| --- | --- |
| 단순 goroutine | panic 발생 시 복구되지 않음, 전체 프로세스가 crash |
| `sync.WaitGroup` | goroutine 종료를 기다릴 수 있으나 panic 복구는 불가 |
| ✅ `PanicSafeGroup` | panic + error 모두 안전하게 수집 가능 |

---

#### 1.4.1 고루틴 Panic: 복구 실패 (fire and forgot 상황)

**테스트 코드:**

```go
func Test_GoroutinePanic(t *testing.T) {
	t.Log("❌ goroutine에서 panic 발생 시 복구되지 않음 - 프로그램 전체가 죽을 수 있음")

	go func() {
		panic("this will crash the process")
	}()

	time.Sleep(1 * time.Second)
	t.Log("실행됨 - 하지만 panic은 복구되지 않았음")
}
```

**실행 결과:**

```sh
=== RUN   Test_GoroutinePanic
    panic_group_test.go:16: ❌ goroutine에서 panic 발생 시 복구되지 않음 - 프로그램 전체가 죽을 수 있음
panic: this will crash the process

goroutine 21 [running]:
goroutineTest.Test_GoroutinePanic.func1()
	C:/Users/wo420/GolandProjects/goroutineTest/panic_group_test.go:19 +0x25
created by goroutineTest.Test_GoroutinePanic in goroutine 20
	C:/Users/wo420/GolandProjects/goroutineTest/panic_group_test.go:18 +0x51
```

**결과 분석:**

- goroutine은 별도의 실행 흐름이며 panic이 나도 recover 하지 않으면 프로그램 전체가 중단
- `testing.T`는 panic을 감지하고 테스트 실패로 처리

---

#### 1.4.2 자식 goroutine panic → 부모 goroutine도 크래시 (`sync.WaitGroup` 한계)

**테스트 코드:**

```go
func Test_WaitGroupPanic(t *testing.T) {
	t.Log("⚠️ WaitGroup을 사용하면 goroutine 대기는 가능하지만 panic 복구는 불가능")

	var wg sync.WaitGroup
	wg.Add(1)

	go func() {
		defer wg.Done()
		panic("this panic is not recovered") // 이 panic은 recover되지 않음
	}()

	wg.Wait()
	t.Log("goroutine 대기는 완료되었지만 panic 복구는 되지 않음")
}
```

**실행 결과:**

```sh
=== RUN   Test_WaitGroupPanic
    panic_group_test.go:27: ⚠️ WaitGroup을 사용하면 goroutine 대기는 가능하지만 panic 복구는 불가능
panic: this panic is not recovered

goroutine 21 [running]:
goroutineTest.Test_WaitGroupPanic.func1()
	C:/Users/wo420/GolandProjects/goroutineTest/panic_group_test.go:34 +0x51
created by goroutineTest.Test_WaitGroupPanic in goroutine 20
	C:/Users/wo420/GolandProjects/goroutineTest/panic_group_test.go:32 +0xa5
```

**결과 분석:**

- `WaitGroup`은 단순히 goroutine이 종료되기를 기다릴 뿐
- goroutine 내부의 `panic`은 **recover** 되지 않으면 상위까지 전파되어 **crash** 발생

---

#### 1.4.3 PanicSafeGroup - panic + error 모두 안전하게 수집

**목적**

- `panic`을 안전하게 복구
- `error`도 수집
- `multierror`로 다수 에러 관리

**구현 코드 요약**

```go
type PanicSafeGroup struct {
	mu  sync.Mutex
	err *multierror.Error
	wg  sync.WaitGroup
}

func (g *PanicSafeGroup) Go(f func() error) {
	g.wg.Add(1)
	go func() {
		defer g.wg.Done()
		defer func() {
			var err error
			if x := recover(); x != nil {
				switch x := x.(type) {
				case error:
					err = x
				default:
					err = errors.Errorf("%s", x)
				}
			}
			if err != nil {
				g.mu.Lock()
				g.err = multierror.Append(g.err, errors.Wrap(err, "recovered"))
				g.mu.Unlock()
			}
		}()
		if err := f(); err != nil {
			g.mu.Lock()
			g.err = multierror.Append(g.err, err)
			g.mu.Unlock()
		}
	}()
}

func (g *PanicSafeGroup) Wait() error {
	g.wg.Wait()
	g.mu.Lock()
	defer g.mu.Unlock()
	return g.err.ErrorOrNil()
}
```

**테스트 코드:**

```go
func Test_PanicSafeGroup(t *testing.T) {
	t.Log("✅ PanicSafeGroup을 사용하면 panic + error 모두 안전하게 수집 가능")

	var g safegroup.PanicSafeGroup

	// panic 발생 goroutine
	g.Go(func() error {
		panic("this panic is safely recovered")
	})

	// 에러 반환하는 goroutine
	g.Go(func() error {
		return errors.New("this is a normal error")
	})

	err := g.Wait()
	require.Error(t, err)
	t.Logf("PanicSafeGroup 결과: %v", err)
}
```


**실행 결과:**

```sh
=== RUN   Test_PanicSafeGroup
    panic_group_test.go:68: ✅ PanicSafeGroup을 사용하면 panic + error 모두 안전하게 수집 가능
    panic_group_test.go:84: PanicSafeGroup 결과: 2 errors occurred:
        	* this is a normal error
        	* recovered panic: panic: this panic is safely recovered
```

**결과 분석:**

`PanicSafeGroup`은 단순히 goroutine을 기다리는 것을 넘어서, goroutine 안에서 발생할 수 있는 `panic`과 일반 `error`를 모두 안전하게 수집합니다. 이로써 병렬 작업 중 발생할 수 있는 예외 상황을 효과적으로 관리할 수 있습니다.

---

### 1.5 Concurrent safe한 결과 모으기

- 위처럼 여러 고루틴을 기다리고 끝이 아니라 그 안의 결과를 한 곳으로 모아야 할 때가 있음
- 그렇다고 직관적으로 떠오르는 slice append를 사용하면 data race 에러가 발생함
- 이를 mutex를 사용해 해결해도 되고
- 혹은 `for i, id := range ids` 이런식으로 고루틴을 시작해 `results[i] = result`처럼 slice assign으로 해결해도 됨
- sync map을 쓰거나 채널로 모으는 것도 가능

---

### 1.6 Error stacking

Go 언어에서 에러가 발생한 위치를 추적할 수 있도록 스택 트레이스를 포함하는 것은 디버깅 및 로깅 관점에서 매우 중요합니다. 이를 위해 본 프로젝트에서는 <http://github.com/pkg/errors> 패키지를 **사실상 표준(de facto standard)** 으로 채택하여 사용합니다.

#### 1.6.1 스택트레이스 추가 방식

- `errors.WithStack(err)` 함수를 사용하면, 해당 에러가 발생한 **시점의 호출 스택(Call Stack)** 을 함께 포함시킬 수 있습니다.
- 에러 체이닝(Chaining) 구조에서는 **가장 하위(Inner-most) 레이어에서 한 번만 스택을 추가**하는 것을 원칙으로 합니다.

  - 이중으로 스택이 추가되면 추적 정보가 중복되어 가독성을 떨어뜨릴 수 있습니다.

#### 1.6.2 `errors.New()`와의 차이

- `errors.New("...")`는 호출 시점에 자동으로 스택 트레이스를 포함하므로,
  `errors.WithStack(errors.New("..."))`처럼 중첩해서 사용할 필요는 없습니다.
- 반면, 패키지 레벨 상수로 선언한 **Sentinel Error**는 생성 시 스택이 고정되므로, **최초 반환 시점**에서 `errors.WithStack()`으로 감싸야 정확한 위치를 추적할 수 있습니다.

```go
// Sentinel Error 예시
var ErrTimeout = errors.New("i/o timeout")

// 에러 반환 시점에서 스택을 덧붙여야 함
return errors.WithStack(ErrTimeout)
```

---

### 1.7 Error handling

#### 1.7.1 Sentinel Error 선언 원칙

- **Sentinel Error**는 다음과 같은 경우에 한하여 선언합니다:

  - 해당 에러가 다른 곳에서 **특별한 분기 처리나 조건 분기**가 필요한 경우
  - 예: `var ErrInvalidToken = errors.New("invalid token")` 등
- 일반적인 에러 흐름에서는 별도의 Sentinel Error를 선언하지 않으며, 아래와 같이 처리합니다:
  ```go
  return errors.Wrap(err, "read file failed")
  return errors.WithStack(err)
  ```

#### 1.7.2 에러 비교 (에러 판별) 방식

- 특정 에러 값을 기준으로 분기 처리가 필요한 경우에는 다음과 같은 방식으로 비교합니다:
```go
if errors.Cause(err) == sql.ErrNoRows {
    // Cause를 추출한 뒤 비교
}
```

#### 1.7.3 에러 메시지 네이밍 규칙

- 에러 메시지는 **소문자 시작**, **마침표 없이 작성**합니다.
- "failed to", "cannot", "unable to" 등의 **결과 중심 문구는 사용하지 않습니다.**
- 예외 메시지 자체는 간결한 원인 중심의 설명으로 작성합니다.

❌ Bad

```go
return errors.New("failed to open file.")
return errors.New("cannot read from input.")
```

✅ Good

```go
return errors.New("file open error")
return errors.New("input read error")
```

- 다만, **최상위 에러 로깅 시점**에서는 원인과 액션을 포함한 형태로 로깅하는 것이 바람직합니다.

```go
log.WithError(err).Error("failed to close db")
```

---

### 1.8 Error logging

- 핸들러 내부에서 발생한 에러는 인터셉터 혹은 미들웨어에 의해 로깅하길 권장
- defer에서 발생한 에러는 무시하지 않고 에러 레벨로 로깅함

```go
// ❌
defer db.Close()
// ✅
defer func() {
	if err := db.Close(); err != nil {
		logrus.WithError(err).Error("failed to close db")
	}
}()
// ✅
defer logutil.CloseWithLog(db, "close db")
```

- 에러 로깅은 parent에게 맡기는게 원칙

```go
// ❌
if err := nil {
	log.Println("failed to get user id: %d", userID)
	return err
}
// ✅
if err := nil {
	return err
}
```

---

### 1.9 No named return

Go 언어에서는 반환값에 이름을 지정할 수 있는 **Named Return** 문법을 제공하지만, 다음과 같은 이유로 해당 기능의 사용을 **지양**합니다.

#### 1.9.1 Named Return의 특징

- 함수 시그니처에서 반환 변수명을 명시하면, 함수 내부에서 해당 변수들이 **기본값(zero value)** 으로 자동 선언됩니다.
- 이후 `return` 구문만으로 명명된 변수들의 값을 암묵적으로 반환할 수 있습니다.

```go
// Named return 예시
func nextInt(b []byte, pos int) (value, nextPos int) {
    value = int(b[pos])
    nextPos = pos + 1
    return // value, nextPos 가 암묵적으로 반환됨
}
```

- 위 예시와 같이 함수의 반환값이 어떤 의미를 가지는지 직관적으로 전달될 수 있다는 장점이 있습니다.

#### 1.9.2 사용을 지양하는 이유

1. **코드 흐름 추적이 어려움**

   - 함수의 길이가 길어질수록, 중간에 어떤 값을 어떤 시점에서 반환하는지를 파악하기 어렵습니다.
   - `return`만 존재할 경우, 어느 값이 어떤 의미로 반환되는지 혼동을 줄 수 있습니다.
2. **의미 명확성을 파라미터명에 의존**

   - 반환 값의 의미를 시그니처에서만 판단해야 하며, 로직 내에서는 명시적인 할당과 리턴이 보이지 않아 유지보수에 불리합니다.
3. **불필요한 스타일 고민 유발**

   - 간단한 함수에서는 Named Return이 간결해 보일 수 있으나, 팀 내 일관된 스타일 유지 관점에서 ‘이 경우엔 써도 될까?’라는 불필요한 판단을 만들게 됩니다.

#### 1.9.3 프로젝트 권장 방식

- **반환값은 항상 명시적으로 리턴합니다.**
- 반환값의 의미가 필요한 경우에는, 호출부나 주석을 통해 설명하거나 구조체를 반환합니다.

```go
// Named return 지양 (권장 방식)
func nextInt(b []byte, pos int) (int, int) {
    value := int(b[pos])
    nextPos := pos + 1
    return value, nextPos
}
```

---

### 1.10 HTTP client 설정

외부 서드파티 API 또는 내부 HTTP 기반 서비스와 통신할 경우, Go의 `http.Client`를 **명시적으로 재사용 가능한 형태로 선언**하여 사용하는 것이 바람직합니다.
기본 제공되는 `http.DefaultClient`는 설정 커스터마이징이 어렵고,
요청 시마다 새로운 `http.Client`를 생성하는 방식은 **심각한 비효율과 오류의 원인**이 되므로 지양해야 합니다.

#### 1.10.1 요청마다 `http.Client`를 생성하면 안 되는 이유

`http.Client`는 내부적으로 TCP 커넥션 풀(`http.Transport`)을 관리하며, 성능 최적화를 위해 **keep-alive 커넥션을 재사용**합니다.
하지만 매 요청마다 클라이언트를 새로 생성하면 이 이점이 모두 사라집니다.

| 문제점 | 설명 |
| --- | --- |
| 커넥션 재사용 불가 | Keep-Alive 커넥션을 활용하지 못해 매 요청마다 3-way handshake 발생 |
| 성능 저하 | 불필요한 TCP 연결/종료로 네트워크 비용 증가 |
| 리소스 누수 | 커넥션이 GC되기 전까지 살아있어 `too many open files` 등 오류 유발 가능 |
| 예측 불가한 에러 | 커넥션 초과, timeout, 소켓 고갈 등 운영 이슈 발생 가능 |

> 📌 `http.Client`는 thread-safe 구조이므로, 여러 고루틴에서 동시에 재사용해도 안전합니다.

#### 1.10.2 권장 사용 방식

```go
// 전역 또는 서비스 레벨에서 1회만 생성 후 재사용
var customHTTPClient = NewCustomHTTPClient()

func callExternalAPI() error {
	req, _ := http.NewRequest("GET", "https://api.example.com/data", nil)
	resp, err := customHTTPClient.Do(req)
	// ...
}
```

> 필요한 경우 서비스별로 `MyService{httpClient *http.Client}` 형태로 주입하거나 DI Container를 통해 관리하세요.

---

### 1.11 HTTP connection 재사용

Go의 `http.Client`는 내부적으로 **TCP Keep-Alive 커넥션 풀을 재사용**하여 성능을 최적화합니다.
하지만 **커넥션을 재사용하기 위해 반드시 지켜야 할 두 가지 조건**이 존재합니다

#### 1.11.1 커넥션을 재사용하기 위한 조건

1. `resp.Body`**를 끝까지 읽을 것**

   - 읽지 않으면 Go 런타임은 해당 커넥션이 사용 중인 것으로 간주하여 풀에 반납하지 않음
2. `resp.Body.Close()`**를 호출할 것**

   - 명시적으로 닫아야만 커넥션이 정상 종료되고 풀에 반환됨

> `response.Body`를 읽지 않거나 닫지 않으면 커넥션이 누적되어 **"too many open files"**, **"connection leak"** 등의 문제가 발생합니다.

- 아래처럼 코드를 구성해 사용 함. (DOS 공격을 고려해 `io.CopyN`을 사용해도 좋음)

```go
resp, err := httpClient.Do(req)
if err != nil {
	return nil, errors.WithStack(err)
}
defer func() {
	if _, err := io.Copy(io.Discard, resp.Body); err != nil {
		log.WithError(err).Error("failed to drain http response body")
	}
	if err := resp.Body.Close(); err != nil {
		log.WithError(err).Error("failed to close http response body")
	}
}()
```

---

### 1.12 Slice 선언 시 len, cap 설정

Slice 또는 Map을 선언할 때 **예상되는 크기(capacity)를 명시적으로 설정**하면, 메모리 할당 및 복사 비용을 줄여 성능을 개선할 수 있습니다.
이러한 최적화는 **가독성 저하 없이** 성능 이득을 제공하므로, 적극 활용을 권장합니다.

#### 1.12.1 Slice 초기화 시 권장 방식

- **추가될 항목 수를 미리 알고 있다면** `len`**을 설정**
- **정확한 길이는 몰라도 예상 용량이 있다면** `cap`**만이라도 설정**

**❌ 비효율적인 방식**

```go
var ids []string
for _, u := range users {
	ids = append(ids, u.id)
}
```

**✅ 권장 방식**
```go
ids := make([]string, len(users))
for i, u := range users {
	ids[i] = u.id
}
```

✅ `append`를 써야 할 경우라도 `cap` 설정

```go
results := make([]int, 0, 1000) // 최대 1000개 예상
for _, v := range values {
	results = append(results, v)
}
```

✅ Map 초기화 시에도 `cap` 설정 권장

```go
userMap := make(map[string]string, 500) // 약 500개 예상
```
> 📌 `map`의 capacity 설정은 성능에 직접적으로 영향을 주며, 초기 해시 버킷 재배치를 줄일 수 있습니다.

---

### 1.13 Nil slice vs Empty slice

#### 1.13.1 원칙

항상 nil slice를 사용합니다.

필요 시 `nil` 상태 그대로 유지하거나, `append`를 통해 값을 추가합니다.

#### 1.13.2 Empty Slice를 만들지 않는 이유

- `var s []T` 로 선언하면 기본값은 `nil`이며, 이는 Go에서 유효한 slice입니다.
- `s := []T{}`와 같은 empty slice는 실제 메모리를 점유하고 있으나 `len(s) == 0`임은 동일합니다.
- 대부분의 상황에서 `nil` slice는 empty slice처럼 동작하며, 가독성과 메모리 측면에서 더 효율적입니다.

```go
var results []string // ✅ nil slice 권장
// ❌ 메모리 할당 발생
// results := []string{}
```

#### 1.13.3 slice/map의 비어있음을 확인할 땐 `len()` 사용

- `nil`과 `[]T{}`는 `len() == 0`으로 동등하게 취급됩니다.
- 따라서 비어있는지 확인할 땐 **항상** `len()`**을 사용**합니다.

❌ 잘못된 방식

```go
if results == nil {
    // 비어있다고 판단 ❌
}
```

✅ 올바른 방식

```go
if len(results) == 0 {
    // 비어있음 ✅
}
```

---

### 1.14 Bool map과 struct{} map

- `map[type]bool` 또는 `map[type]struct{}`는 유니크 값 체크에 사용
- `map[type]struct{}`가 메모리 면에서 약간 유리

```go
// ✅
m := make(map[string]bool{})
if m["key"] {
    // ...
}

// ✅
v := make(map[string]struct{}{})
if _, ok := v["key"]; ok {
    // ...
}
```

---

### 1.15 Map 조회 시 ok 체크

- 항상 v, ok := m[k] 방식 사용 권장
- 확실히 존재한다고 판단되는 상황 외엔 방어적으로 코딩할 것

---

### 1.16 Avoid map loop

- [Go는 map의 순회 순서를 보장해주지 않음](https://go.dev/blog/maps#iteration-order)
- 순서가 중요한 작업 시 반드시 `append` 후 `sort` 하거나 map 순회 자체를 피할 것

```go
// ❌ unstable
names := make([]string, 0)
for n := range uniqNames {
    names = append(names, n)
}

// ✅ stable
names := make([]string, 0)
uniqNames := make(map[string]bool)
for _, n := range allNames {
    if uniqNames[n] {
        continue
    }
    uniqNames[n] = true
    names = append(names, n)
}
```

---

### 1.17 문자열 loop 시 range 사용

- 문자열은 `range`를 통해 루닉(rune) 단위로 순회해야 함

```go
// ❌ 바이트 단위
for i := 0; i < len(s); i++ {
    fmt.Println(i, s[i], string(s[i]))
}

// ✅ 유니코드 문자 단위
for i, r := range s {
    fmt.Println(i, r, string(r))
}
```

---

### 1.18 문자열 길이

- 우리가 직관적으로 이해하는 그 문자열의 길이를 알아내려고 할 때는 `unicode/utf8` 패키지의 `utf8.RuneCountInString`를 사용해야 함

```go
// ❌
len("abc")      // 3
len("última")   // 7
len("世界")     // 6
len("안녕")     // 6
len("✨🍰✨") // 10

// ✅
utf8.RuneCountInString("abc")      // 3
utf8.RuneCountInString("última")   // 6
utf8.RuneCountInString("世界")     // 2
utf8.RuneCountInString("안녕")     // 2
utf8.RuneCountInString("✨🍰✨") // 3
```

---

### 1.19 `context.TODO()` 보다 `context.Background()` 사용

- 특별한 이유가 없다면 `context.Background()` 사용 권장

---

### 1.20 Early return 애용

- nested보단 flatten한 구조 선호
- validation 로직은 early return으로 처리

---

### 1.21 `time.Duration` 사용

- `const timeoutInSeconds = 5` 보단 `const timeout = 5 * time.Second`처럼 사용해야 함
- 함수 인자로는 언제나 `time.Duration` 사용
- 환경변수는 `os.Getenv("TIMEOUT_IN_SECONDS")`로 받되 가능한 한 빨리 `time.Duration`으로 변환하길 권장

---

### 1.22 타임존

- `time.Now()는 로컬 타임존 기준이므로 명확하게 .UTC() 또는 .In(kst)를 붙일 것`

```go
// MustLoadKST returns KST timezone.
// This function panics on error.
func MustLoadKST() *time.Location {
    loc, err := time.LoadLocation("Asia/Seoul")
    if err != nil {
        panic(err)
    }
    return loc
}

var kst = MustLoadKST()
```

---

### 1.23 테이블 기반 테스트

반복되는 테스트 케이스를 **하나의 테이블(배열, 슬라이스)** 로 정리하고,
`for` **루프**로 순회하며 실행하는 테스트 패턴입니다.

#### 1.23.1 given / when / then 구조란?

테스트 시나리오를 **3단계로 명확히 구분**하는 형식입니다:

| 섹션 | 설명 | 예시 |
| --- | --- | --- |
| **Given** | 어떤 초기 조건이 주어졌을 때 | 날짜가 2024년 2월 1일일 때 |
| **When** | 어떤 행동이 수행되면 | `LastDay()` 함수를 호출하면 |
| **Then** | 어떤 결과가 나와야 한다 | 2월 29일이 반환되어야 한다 |

→ 이 구조를 테이블 기반 테스트에 적용하면 **읽기 쉬운 테스트 코드**가 됩니다.

```go
func TestLastDay(t *testing.T) {
    cases := []struct {
        name     string
        t        time.Time
        expected time.Time
    }{
        {
            name:     "마지막 일이 28일",
            t:        date(2023, 2, 1),
            expected: date(2023, 2, 28),
        },
        {
            name:     "마지막 일이 29일인 윤년",
            t:        date(2020, 2, 1),
            expected: date(2020, 2, 29),
        },
        {
            name:     "주어진 날이 첫 날이 아니어도 잘 찾아줌",
            t:        date(2023, 1, 21),
            expected: date(2023, 1, 31),
        },
        // ...
    }
    for _, tc := range cases {
        tc := tc
        t.Run(tc.name, func(t *testing.T) {
            actual := LastDay(tc.t)
            assert.Equal(t, tc.expected, actual)
        })
    }
}
```

---

### 1.24 No monkey patch

- 외부 환경(시간, 난수 등)은 핸들러 내부에서 직접 호출하지 말고 외부에서 주입할 것
- 핸들러 내부에서 `time.Now()`, `rand.Int()`를 직접 호출하기 보단 `nowFunc func() time.Time()`, `rander func() int`를 인자로 넘김

---

### 1.25 Avoid reflect

- reflect는 런타임 비용이 크며, 제너레이터 또는 테스트 코드 외에서는 피할 것

---

### 1.26 Functional options

- Go엔 optional parameter가 없음
- 필수 파라미터를 분리하며 기본 값을 설정하거나 함수 시그니쳐의 하위 호환성 보장을 위해 라이브러리에 권장하는 패턴

```go
// ❌
_ = NewAESCipher(key, nil, nil, nil, nil)

// ✅
_ = NewAESCipher(key, WithGCM(nonce))
_ = NewAESCipher(key, WithEncoding(euckr))
```

---

## 2. 코딩 스타일

코딩 스타일에 정해진 정답은 없으며 Go 생태계에서 널리 받아들여진 내용도 있겠지만 주로 뱅크샐러드에서 일관성을 위해 권장하는 규칙을 다룹니다. 각 항목은 그대로 따르기보단 코드의 일관성을 위해 각 조직과 개인의 기호에 맞게 정해야 합니다.

일반적인 네이밍 규칙은 [Go 네이밍 룰](https://docs.google.com/document/d/1cBxRMfJm43U25akrLLRj6P4O3TsCk2lqYBeK4D9oCWM/mobilebasic) 문서를 참고하면 좋습니다.

### 2.1 함수의 인자 순서

- 이후 db client, service client를 앞으로 넘기며
- 여러 결과를 들고 있는 slice나 map같은 무거운 인자를 앞에, `userID string`이나 `now time.Time`같은 가벼운 인자를 뒤로 넘김

### 2.2 테스트 함수 네이밍

```go
func TestPublicFunc(t *testing.T) {}
func Test_privateFunc(t *testing.T) {}
func TestPublicStruct_PublicFunc(t *testing.T) {}
func TestPublicStruct_privateFunc(t *testing.T) {}
func Test_privateStruct_PublicFunc(t *testing.T) {}
func Test_privateStruct_privateFunc(t *testing.T) {}
```

### 2.3 파일 내 선언 순서

- interface - type - const - var - new func - public receiver func - private receiver func - public func - private func 순서를 따름
- [우버팀의 Function Grouping and Ordering 스타일](https://github.com/uber-go/guide/blob/master/style.md#function-grouping-and-ordering)을 참고함
- type construct 패턴으로 주로 사용되는 new func는 [Go Pointers: Why I Use Interfaces | Medium](https://medium.com/@kent.rancourt/go-pointers-why-i-use-interfaces-in-go-338ae0bdc9e4) 글 참고

### 2.4 import 순서

- 세 그룹으로만 나눔

```go
import (
    "standard/lib"
    
    "github.com/thrid-party/lib"
    
    "github.com/banksalad/lib"
)
```

- 이는 [goimports 도구](https://pkg.go.dev/golang.org/x/tools/cmd/goimports) 만으로 정렬되지 않기에 [gci](https://github.com/daixiang0/gci) 혹은 [goimports-reviser](https://github.com/incu6us/goimports-reviser) 도구를 추천함

### 2.5 단수는 get 복수는 list

- 여러 값을 가져오는 함수는 `getXxxs` 보단 `listXxxs` 네이밍을 권장
- 가산명사 불가산명사를 엄격하게 구분하지 않고 관용적으로 사용

### 2.6 모호한 단어 피하기

- information, details, summary같은 모호한 단어를 쓰지 않음
- user information 대신 user가, experiment information보단 experiment가 권장됨

  - 항상 쓰지 않는건 아니고 information을 사용해 뜻이 더 명확해질 땐 사용
- summary와 details는 어느 필드까지가 요약이고 어느 필드까지가 상세 내용인지 시간에 따라 달라지기 쉽기에 선호되지 않음

### 2.7 const 네이밍

- 언제나 MixedCaps로 작성 `const DefaultPageSize = 20`
- screaming snake case로 작성하지 않음 `const DEFAULT_PAGE_SIZE = 20`
- [Go naming conventions for const](https://stackoverflow.com/questions/22688906/go-naming-conventions-for-const) 참고

### 2.8 패키지 네이밍

- core, util, helper, common, infra같은 네이밍을 피함
- 대부분의 함수는 parser, timeconv, testutil 등 적절한 패키지 네이밍이 존재
- 따로 분리할 만큼 함수가 많지 않다면 함수 1개짜리 shallow한 패키지를 여럿 만들기 보단 해당 함수를 사용하는 패키지에 같이 두고 나중에 사용 사례가 확장되면 분리하길 권장
- 같이 보면 좋을 문서

  - [Ashley McNamara + Brian Ketelsen. Go best practices.](https://www.youtube.com/watch?v=MzTcsI6tn-0&t=1155s)
  - [Avoid package names like base, util, or common | Dave Cheney](https://dave.cheney.net/2019/01/08/avoid-package-names-like-base-util-or-common)
  - [Google Styleguide](https://google.github.io/styleguide/go/best-practices.html#util-packages)

### 2.9 프로젝트 구조

- 꼭 필요한 패키지 폴더만 최소한으로 유지하려 함

```
.
├── cmd/
│     └── main.go             # 애플리케이션 진입점, 초기화, 의존성 주입
├── internal/
│   ├── constants/             # 상수 및 설정
│   ├── aws/                   # AWS 도메인
│   │     ├── controller        # 외부 입력 검증 
│   │     ├── service           # 비즈니스 로직, 도메인 규칙
│   │     └── repo              # 데이터 접근 계층 (Repository Pattern)
│   ├── vsphere/               # vSphere 도메인
│   ├── openstack/             # OpenStack 도메인
│   ├── worker/                # 워커 도메인
│   └── scheduler/             # 스케줄러 도메인
└── pkg/
    ├── config/                # 공통 설정 로직 (env, 파일 등)
    ├── log/                   # 공통 로깅 유틸리티
    ├── kafka/                 # Kafka 클라이언트/유틸
    ├── redis/                 # Redis 클라이언트/유틸
    ├── prometheus/            # Prometheus 클라이언트/유틸
    ├── infrastructure/        # 외부 시스템 연동(메시지큐, DB, 스토리지 등) 및 인프라 관련 어댑터
    └── (기타 공통 라이브러리)
```

## 3. 주석

### 3.1 패키지 주석

- 패키지 파일 중 하나에 반드시 패키지 설명을 주석으로 작성해야 합니다.
- **"Package 이름은 ~한다"** 형식 권장.

```go
// Package auth는 인증 및 권한 부여 기능을 제공합니다.
package auth
```

### 3.2 함수/메서드 주석

- **함수명으로 시작하는 한 문장 설명**이 기본입니다.
- 대문자로 시작, 마침표로 끝.
- `godoc` 문서 생성시 사용되므로 형식 매우 중요.
- **비공개 함수라 하더라도** 되도록 주석 작성 권장.

```go
// EncryptPassword는 주어진 평문 비밀번호를 해시로 암호화합니다.
func EncryptPassword(password string) (string, error) {
    // ...
}
```

### 3.3 **변수 및 상수 주석**

- 전역 변수나 상수는 주석을 통해 설명 추가.
- 변수명으로 시작하는 설명.

```go
// MaxRetry는 API 호출 실패 시 재시도 횟수를 정의합니다.
const MaxRetry = 3
```

### 3.4 **타입 및 인터페이스 주석**

- 타입명으로 시작해서 간결하고 명확하게 설명.

```go
// User는 시스템 내 사용자를 나타냅니다.
type User struct {
    ID   int
    Name string
}
```

### 3.5 **라인 주석 (코드 내부)**

- 로직 설명, 예외 처리 이유 등 중요한 부분 설명 시 사용.
- 한글 주석 가능 (한국어 컨벤션이라면 권장됨).

```go
// 인증 토큰이 없는 경우, 에러 반환
if token == "" {
    return nil, errors.New("missing token")
}
```

### 3.6 예시: 바람직한 주석 스타일

```go
// LoginHandler는 사용자 로그인 요청을 처리합니다.
// 내부적으로 사용자 인증과 JWT 발급을 수행합니다.
func LoginHandler(w http.ResponseWriter, r *http.Request) {
    // 요청 본문 파싱
    // ...
}
```

---

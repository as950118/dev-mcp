# MNRP-GO-7: 메모리 관리 설계

**페이지 ID**: 2107310263  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310263/MNRP-GO-7  
**최종 수정**: 2025-08-13T10:25:20.016Z  
**작성자**: 최두영  
**경로**: MNRP-GO-7: 메모리 관리 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.23 | 초안 작성 |

none

## 1. 개요

Go 언어는 GC 기반 언어이지만, **불필요한 메모리 할당, 복사, 객체 생성**은 시스템 성능에 영향을 미친다. 본 문서는 프로젝트 전반에서 메모리 효율성을 높이기 위한 **코딩 컨벤션 및 설계 원칙**을 정의한다.

---

## 2. 기본 원칙

| 원칙 | 설명 |
| --- | --- |
| 최소 복사 | `[]byte → string`, 구조체 복사 등은 최소화 |
| 객체 재사용 | 반복 사용되는 구조체, 버퍼는 `sync.Pool`로 재사용 |
| 명시적 해제 | 슬라이스, 맵 등 대용량 객체는 `nil` 처리 권장 |
| GC 친화 코드 | 불필요한 Goroutine 남발, 채널 누수 금지 |

---

## 3. 메모리 관리 가이드

### 3.1 슬라이스 복사 지양

```go
// Bad
copy := make([]byte, len(src))
copy(copy, src)

// Good
dst := src[:len(src)] // 복사 없이 슬라이싱
```

### 3.2 `sync.Pool` 기반 객체 재사용

```go
var bufPool = sync.Pool{
	New: func() interface{} { return new(bytes.Buffer) },
}
```

- `Get` → 사용 → `Reset()` → `Put`
- JSON Decoder, Buffer, 구조체 재사용에 활용

### 3.3 불필요한 메모리 보관 금지

```go
// Bad: 사용 끝난 데이터를 계속 보유
cache := make([]byte, 1024*1024)

// Good: nil 처리
cache = nil
```

### 3.4 string 변환 시 주의사항

```go
b := []byte("data")
// 안전하지만 복사 발생
s := string(b)
// zero-copy는 위험하므로 제한적으로만 사용
s := \*(\*string)(unsafe.Pointer(&b)) // ⚠️ 읽기 전용일 때만
```

### 3.5 깊은 복사(Deep Copy) vs 얕은 복사(Shallow Copy)

| 구분 | 설명 | 예시 | 유의사항 |
| --- | --- | --- | --- |
| 얕은 복사 | 참조만 복사됨 → 원본과 복사본이 같은 메모리 | 슬라이스 할당 `dst := src` | 원본 변경 시 복사본도 영향 받음 |
| 깊은 복사 | 데이터까지 복사됨 → 메모리 완전히 분리 | `copy(dst, src)` 또는 수동 복사 | 성능 비용 큼, 필요할 때만 사용 |

```go
src := []int{1, 2, 3}

// 얕은 복사 (참조)
shallow := src
shallow[0] = 99
fmt.Println(src)     // [99 2 3] ← 원본도 변함

// 깊은 복사
deep := make([]int, len(src))
copy(deep, src)
deep[0] = 42
fmt.Println(src)     // [99 2 3]
fmt.Println(deep)    // [42 2 3]
```

### 3.6 명시적 메모리 해제 전략

Go 언어는 GC 기반이지만, **대용량 객체를 참조 상태로 오래 유지할 경우 GC 회수가 지연**되어 메모리 누수가 발생할 수 있습니다. 아래는 명시적으로 메모리 해제를 유도하는 전략입니다.

#### 3.6.1 슬라이스/맵 해제

- 슬라이스나 맵은 참조를 유지하고 있으면 GC가 수거하지 않음
- 사용 후 반드시 `nil` 또는 `make([]T, 0)`으로 초기화 권장

```go
// Bad: 참조 유지로 GC 미수거
large := make([]int, 10_000_000)
// 사용 후 아무 처리 없음

// Good: 참조 끊기
large = nil // or large = make([]int, 0)
```

#### 3.6.2 구조체 포인터 필드 해제

- 구조체 내부에 참조형 필드가 있는 경우, 해당 필드도 `nil` 처리 필요

```go
type Result struct {
	RawData []byte
}

func clearResult(r *Result) {
	r.RawData = nil
}
```

#### 3.6.3 sync.Pool 객체 초기화/재사용

- `Put` 전에 `.Reset()`을 호출하여 내부 데이터 초기화

```go
buf := bufPool.Get().(*bytes.Buffer)
buf.Reset()            // 내부 메모리 초기화
bufPool.Put(buf)       // 재사용을 위해 반납
```

#### 3.6.4 context.Cancel 호출

```go
ctx, cancel := context.WithTimeout(context.Background(), time.Second*5)
defer cancel() // 반드시 호출하여 타이머, 채널 해제
```

# MNRP-GO-9: Logging/Tracing

**페이지 ID**: 2107310394  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310394/MNRP-GO-9+Logging+Tracing  
**최종 수정**: 2025-08-13T10:25:29.989Z  
**작성자**: 최두영  
**경로**: MNRP-GO-9: Logging/Tracing

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.22 | 초안 작성 |

---

# 목차

none

---

# 1. 개요 및 목적

본 가이드는 Golang + Gin 프레임워크 또는 순수 Golang 바이너리 모듈을 개발하는 모든 서비스에서 표준화된 로깅 방식을 제공하여, 시스템의 장애 대응력과 가독성을 향상시키고 개발 및 운영 과정에서의 효율성을 극대화하기 위함입니다.

---

# 2. 로깅 구조 및 흐름

## 2.1 로깅 구조

공통으로 정의된 구조는 다음과 같습니다.
```
lib/pkg/log/
 ├─ log.go            : 핵심 Logger 래퍼 (전역 `log.Logger`)
 ├─ file_writer.go    : 로테이션 파일 Writer(Lumberjack)
 ├─ formatter.go      : 커스텀 Logrus Formatter
 ├─ gorm_logger.go    : GORM 전용 Logrus 래퍼
 └─ cron_logger.go    : cron 모듈용 Logger
```

- 모든 도메인 패키지에서 `pkg/log`를 import 후 `log.Infof/Errorf …` 등 래퍼 함수를 호출해 사용합니다.
- 서드파티 라이브러리(GORM, kafka, cron 등)는 별도의 어댑터를 통해 동일 Logger를 사용합니다.

## 2.2 로깅 흐름

### 2.2.1 Gin 기반 모듈

- HTTP 서버를 갖는 모듈(예를 들어, `job-producer`, `data-selector`, `cmp-data-metric-collector` 등)에서는 `DefaultMiddlewares()`를 통해 Logger가 등록돼, 모든 요청은 Gin Middleware를 통해 로깅 컨텍스트를 전받습니다.
- 컨텍스트에 저장된 정보는 각 서비스의 요청 흐름 내에서 전달됩니다.

### 2.2.2 Gin을 활용하지 않는 순수 바이너리 모듈

- `pkg/log.Logger`는 전역 싱글톤 객체이기 때문에, 핸들러에서 추가 인수 없이 바로 `log.Infof` 와 같이 로거 호출이 가능합니다.

---

# 3. 로깅 포맷 규칙

| **항목** | **설명** | **예시** |
| --- | --- | --- |
| time | `YYYY-MM-DD HH:MM:SS.mmm` 형식 (로컬 TimeZone)밀리초까지 표기 | `2025-07-22 13:35:22.123` |
| level | 로그 수준 (PANIC, FATAL, ERROR, WARN, INFO, DEBUG, TRACE) | `INFO` |
| caller | 호출 위치 — 패키지.함수:라인 | `redis.connect:71` |
| gid | Goroutine ID (`GID:<number>`) | `GID:1` |
| message | 실제 로그 메시지 | ✅ Redis 연결 성공 |

#### 예시

```
[2025-07-08 13:54:26.067] [INFO] [pkg/redis.connect:71] [GID:1] ✅ Redis 연결 성공
```

---

# 4. 로그 레벨 정의

| **레벨** | **목적 및 설명** | **적용 환경** | **함수 예시** |
| --- | --- | --- | --- |
| PANIC | 즉시 프로그램을 중단할 심각한 에러가 발생한 경우 | 모든 환경 | `log.Panicf("...")` |
| FATAL | 프로그램 종료를 초래하는 심각한 오류 발생 | 모든 환경 | `log.Fatalf("...")` |
| ERROR | 시스템이나 서비스가 비정상적 상태에 빠진 경우 | 모든 환경 | `log.Errorf("...")`, `log.Error("...")` |
| WARN | 잠재적인 문제 상황이 발생했으나 서비스가 정상적으로 동작할 수 있는 경우 | 모든 환경 | `log.Warnf("...")`, `log.Warn("...")` |
| INFO | 일반적인 정보 전달이나 서비스 처리 진행 상황을 알림 | 모든 환경 | `log.Infof("...")`, `log.Info("...")` |
| DEBUG | 상세 디버깅 및 로직 흐름 점검 | 개발 환경 | `log.Debugf("...")`, `log.Debug("...")` |
| TRACE | 가장 상세한 로깅을 통해 문제를 정확하게 추적할 때 사용 | 개발 환경 | `log.Tracef("...")`, `log.Trace("...")` |

---

# 5. 로그 작성 시 권장사항

- **메시지 명확성**: 불필요한 약어/줄임말/오타는 줄이고, 의도 파악이 쉽도록 합니다.
- **민감 정보 금지**: 개인정보, 비밀번호, 토큰, 서버 인증정보 등 민감한 정보는 기록하지 않습니다.
- **일관성**: 일관된 메시지 패턴을 통해 전체 로그 메시지의 일관성을 유지합니다.

---

# 6. 로그 파일 관리 정책

| **환경** | **LOG\_DIR** | **LOG\_LEVEL** | **LOG\_MAX\_AGE** | **LOG\_MAX\_BACKUPS** | **LOG\_MAX\_SIZE(MB)** | **LOG\_COMPRESS** | **설명** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEV  (LOCAL) | (개발 PC 지정 경로)예: `C:/Users/okestro/Desktop/workspace/log` | debug/info | 7 | 3 | 100 | true | 개발 환경의 로그 보관 |
| QA | `/var/log/cmp` 또는 테스트 서버 지정 경로 | info | 15 | 5 | 500 | true | 테스트 환경의 로그 보관 |
| PRD | `/var/log/cmp` 등 운영 서버 표준 경로 | info/warn | 30 | 10 | 2048 | true | 운영 환경의 로그 보관 |

- **LOG\_DIR**: DEV는 개발자 환경에 맞는 경로, QA/PRD는 운영 표준 로그 경로 권장합니다.
- **LOG\_FILE**: 모듈명을 지정합니다. (예: `worker`, `producer` 등)
- **LOG\_LEVEL**:

  - **DEV**: 디버깅 편의를 위해 `debug` 또는 `info` 등을 사용을 권장합니다.
  - **QA**: `info` 사용을 권장합니다. (테스트 시 불필요한 debug 출력 최소화)
  - **PRD**: 기본 `info`, 필요시 `warn` 이상 사용을 권장합니다. (장애 분석 등 특수 상황에서만 `debug` 오픈)
- **LOG\_MAX\_AGE**: DEV 7일, QA 15일, PRD 30일 보관을 권장합니다.
- **LOG\_MAX\_BACKUPS**: 운영/테스트는 백업 수를 늘려 장애 대응력을 향상시킬 것을 권장합니다.
- **LOG\_MAX\_SIZE(MB)**: DEV,PRD는 100MB을 권장합니다.
- **LOG\_COMPRESS**: 모든 환경에서 기본 압축 사용을 권장합니다.

---

# 7. Goroutine ID 기반 Tracing 표준

**Goroutine ID**를 활용해 호출 흐름을 추적/디버깅하는 내부 규칙을 정의합니다.

## 7.1 목적

- 복잡한 외부 라이브러리 도입 없이 **추적(Tracing)**을 제공합니다.
- 동시성 환경에서 **각 Goroutine 흐름**을 빠르게 식별합니다.
- 장애 분석/성능 병목 파악 시 **로그만으로 각 고루틴의 호출 스택**을 분석할 수 있습니다.

## 7.2 Tracing 구조

| 항목 | 설명 |
| --- | --- |
| **Goroutine ID (GID)** | 런타임이 Goroutine마다 부여하는 고유 정수 모든 함수 호출은 동일 GID로 기록됨 |
| **Trace 이름** | 하나의 Goroutine = 하나의 Trace 로 간주 |
| **Span ID** | 추가 구현 없이도 GID 단일 값으로 충분, 함수 호출(스택프레임) 자체가 암묵적 Span 역할을 하므로 별도 Span ID 불필요 |

---

# 8. 구현 예제

## 8.1 Logger 초기화 흐름

```go
fx.New(
    // ... DI 설정 ...
    fx.Invoke(log.NewPrefixConfigLogger), // <- Logger 초기화
    // ...
).Run()
```

각 GO 모듈의 진입점 main.go에서 uber/fx를 활용해 애플리케이션 시작 시점에 Logger가 초기화 될 수 있도록 합니다.

## 8.2 Logger 초기화 함수

```go
func NewPrefixConfigLogger(p LogParams) *logrus.Logger {
	logrusLevel := getLoguslLevel(config.Get(LogLevel)) // [1]
	Logger = SetupLogrusLogger( // [2]
		config.Get(LogFile),    // 로그 파일명(prefix)
		&CustomFormatterf{},    // 포맷터
		logrusLevel,            // 로그 레벨
	)
	Infof("New Logger '%s' created (path:%s)", config.Get(LogFile), config.Get(LogDir))
	return Logger
}

func SetupLogrusLogger(fileName string, formatter logrus.Formatter, level logrus.Level) *logrus.Logger {
	logger := logrus.New()
	logger.SetFormatter(formatter)
	logger.SetOutput(io.MultiWriter(NewLumberjackLogger(fileName), os.Stdout)) // [3]
	logger.SetLevel(level)
	return logger
}

func NewLumberjackLogger(fileName string) io.Writer {
	return &lumberjack.Logger{
		Filename:   filepath.ToSlash(config.Get(LogDir) + "/" + fileName + ".log"),
		MaxSize:    config.GetInt(LogMaxSize),
		MaxBackups: config.GetInt(LogMaxBackups),
		MaxAge:     config.GetInt(LogMaxAge),
		Compress:   config.GetBool(LogCompress),
	}
}
```

- **[1]**: **Viper**를 통해 로그 레벨 설정 값을 가져옵니다. ([**로그 레벨 정의**](https://okestro.atlassian.net/wiki/spaces/OC3/pages/2107310394/MNRP-GO-9+Logging+Tracing#4.-%EB%A1%9C%EA%B7%B8-%EB%A0%88%EB%B2%A8-%EC%A0%95%EC%9D%98))
- **[2]**: **Logrus Logger**를 생성합니다.
- **[3]**: 로그 파일 Writer를 위해 **Natefinch** **Lumberjack**를 활용합니다.

# MNRP-BE-22 : Logging 설계

**페이지 ID**: 2107245382  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245382/MNRP-BE-22+Logging  
**최종 수정**: 2025-08-13T10:03:14.284Z  
**작성자**: 최두영  
**경로**: MNRP-BE-22 : Logging 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.22 | 초안 작성 |
|  | 2025.07.23 | 각 환경 xml 정보 추가 |

---

none

---

# 구조

## Logging 프로세스

| **요소** | **역할** |
| --- | --- |
| **API Gateway** | Trace/사용자 정보 Header 적재 |
| **LoggingHttpMdcFilter** | Request에 따른 Trace/사용자 정보 MDC 적제 |
| **MDC Thread Local Storage** | MDC 정보 보관 |
| **PatternLayout** | Pattern, Appender 기반 로깅 출력 및 파일 관리 |

## Logging 파일 구조

```
logs/
├── user/
│   ├── api-current.log          # 현재 활성 로그
│   └── api-2025-07-21.log      # 롤링된 과거 로그
├── product/
│   ├── api-current.log
│   └── api-2025-07-21.log
└── system/
    ├── api-current.log
    └── api-2025-07-21.log
```

# Format

### 일반 로그(General Log)

- **목적**: 개발자가 서버 상황, 예외 상황을 확인하기 위한 기록
- **적용 대상**: 애플리케이션 로직 실행, 에러 처리, 성능 모니터링
- **포맷**: `[time][level][trace][actor][thread][message]`
```
2025-02-14 11:26:44.657 ERROR [trace:1a2b3c4d5e6f7890,parent:2as231wdq234124] [user:admin] [thread:http-nio-8080-exec-1] 데이터베이스 연결 실패: Connection timeout
```

**로그 포멧 요소 정의**

| **키워드** | **설명** | **예시** |
| --- | --- | --- |
| **time** | 로그 발생 시각 (ISO 8601 형식) | 2025-02-14 11:26:44.657 |
| **level** | 로그 레벨 (TRACE, DEBUG, INFO, WARN, ERROR) | INFO |
| **trace**  **(dev 전용)** | 분산 추적 정보 Trace ID(traceId, parentId )   - API Gateway에서 x-datadog-trace-id, x-datadog-parent-id 헤더 설정  - 애플리케이션 간 전파를 통한 End-to-End 추적 가능 | [trace:1a2b3c4d5e6f7890,parent:2as231wdq234124] |
| **actor** | 작업 수행 사용자 또는 시스템 | user:admin, user:system |
| **thread** | 스레드 정보 | http-nio-8080-exec-1 |
| **message** | 상세 메시지 | 사용자 계정 생성 완료 |

# 구현

### **[logback-spring.xml]**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>

  <!-- 로그 패턴 정의 -->
  <property name="LOG_PATTERN"
    value="%d{yyyy-MM-dd HH:mm:ss.SSS} %highlight(%-5level) [trace:%X{traceId:-NONE},parent:%X{parentId:-NONE}] [user:%X{actor:-system}] [thread:%thread] %msg%n"/>

  <!-- 로그 패턴 정의 - 파일용 (색상 없음) -->
  <property name="FILE_LOG_PATTERN"
    value="%d{yyyy-MM-dd HH:mm:ss.SSS} %-5level [trace:%X{traceId:-NONE},parent:%X{parentId:-NONE}] [user:%X{actor:-system}] [thread:%thread] %msg%n"/>

  <!-- Profile별 설정 파일 include -->
  <springProfile name="local">
    <include resource="logback-local.xml"/>
  </springProfile>

  <springProfile name="dev">
    <include resource="logback-dev.xml"/>
  </springProfile>

  <springProfile name="tst">
    <include resource="logback-tst.xml"/>
  </springProfile>

  <springProfile name="prd">
    <include resource="logback-prd.xml"/>
  </springProfile>

</configuration>
```

[logback-{profile}.xml]

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>

  <!-- 콘솔 출력 설정 -->
  <appender name="CONSOLE" class="ch.qos.logback.core.ConsoleAppender">
    <encoder>
      <pattern>${LOG_PATTERN}</pattern>
      <charset>UTF-8</charset>
    </encoder>
  </appender>


  <!-- 파일 출력 설정 -->
  <appender name="FILE-SIFT" class="ch.qos.logback.classic.sift.SiftingAppender">
    <discriminator>
      <key>domain</key>
      <defaultValue>system</defaultValue>
    </discriminator>
    <sift>
      <appender name="API-${domain}" class="ch.qos.logback.core.rolling.RollingFileAppender">
        <file>logs/${domain}/api-current.log</file>
        <rollingPolicy class="ch.qos.logback.core.rolling.TimeBasedRollingPolicy">
          <fileNamePattern>logs/${domain}/api-%d{yyyy-MM-dd}.log</fileNamePattern>
          <maxHistory>{보관 기간}</maxHistory>
          <maxFileSize>{보관 용량}</maxFileSize>
        </rollingPolicy>
        <encoder>
          <pattern>${FILE_LOG_PATTERN}</pattern>
          <charset>UTF-8</charset>
        </encoder>
      </appender>
    </sift>
  </appender>


  <!-- Spring 관련 로그 레벨 설정 -->
  <logger name="org.springframework" level="INFO"/>
  <logger name="org.springframework.web" level="INFO"/>
  <logger name="org.springframework.data" level="INFO"/>
  <logger name="org.springframework.security" level="INFO"/>

  <!-- Hibernate 관련 로그 레벨 설정 -->
  <logger name="org.hibernate" level="INFO"/>

  <!-- 애플리케이션 로그 설정 -->
  <logger name="com.okestro" level="DEBUG"/>

  <!-- 루트 로그 레벨 설정 -->
  <root level="INFO">
    <appender-ref ref="CONSOLE"/>
    <appender-ref ref="FILE-SIFT"/>
  </root>


</configuration>
```

| **XML 파일** | **Description** |
| --- | --- |
| **logback-spring.xml** | LogPattern 정의, 각 환경에 맞는 xml 정의 |
| **logback-local.xml** | local 환경 로깅 정보 정의 |
| **logback-dev.xml** | dev 환경 로깅 정보 정의 |
| **logback-tst.xml** | tst 환경 로깅 정보 정의 |
| **logback-prd.xml** | prd 환경 로깅 정보 정의 |

### **[MDC Http Filter]**

1. **요청 헤더에서 trace 정보(parent-id, trace-id) 추출**
2. **URL에서 API 카테고리 추출(/v1/api/{category}/…)**
3. **API Gateway에서 전달해준 사용자 정보 추출**
4. **MDC에 Trace 정보, Category 정보,**
5. **요청 처리 완료 후 MDC 정리**

```java
package  com.okestro.common.logging;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import lombok.NonNull;
import org.slf4j.MDC;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.UUID;

/**
 * Logback MDC(Mapped Diagnostic Context) Filter
 * 해당 Filter는 MDC(Mapped Diagnostic Context)를 이용하여 Logback의 속성 요소를 적용하는 Filter 입니다
 * 애플리케이션에서 들어오는 요청의 Request, Header 등의 데이터를 이용하여 속성 정보를 적용합니다.
 */
@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class LoggingHttpMdcFilter extends OncePerRequestFilter {
  private static final String HEADER_TRACE_ID = "x-trace-id";
  private static final String HEADER_PARENT_ID = "x-parent-id";
  private static final String HEADER_ACTOR = "user-id";

  private static final String MDC_TRACE_ID = "traceId";
  private static final String MDC_PARENT_ID = "parentId";
  private static final String MDC_ACTOR = "actor";
  private static final String MDC_API_DOMAIN = "domain";

  private static final String UNKNOWN_API_DOMAIN = "unknown";

  /**
   * Logback MDC(Mapped Diagnostic Context) Filter
   * @param request 애플리케이션 요청 Request
   * @param response 애플리케이션 요청 Response
   * @param filterChain CurrentFilter Chain
   * @throws ServletException filterChain 시 서블릿 초기화 실패, 잘못된 서블릿 매핑 등 문제 발생
   * @throws IOException filterChain 진행 시  입출력 스트림 처리, 파일 시스템 등 문제 발생
   */
  @Override
  protected void doFilterInternal(@NonNull HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)
      throws ServletException, IOException {
    try {
      String traceId = mdcSetTraceId(request);
      mdcSetParentId(request);
      mdcSetUserId(request);
      mdcApiCategory(request);

      response.setHeader(HEADER_TRACE_ID, traceId);

      filterChain.doFilter(request, response);
    } finally {
      MDC.clear();
    }
  }
  /**
   * MDC(Mapped Diagnostic Context)에 User Id를 적용
   * @param request 애플리케이션 요청 Request
   */
  private void mdcSetUserId(HttpServletRequest request) {
    String userId = request.getHeader(HEADER_ACTOR);
    mdcSetValue(MDC_ACTOR, userId);
  }

  /**
   * MDC(Mapped Diagnostic Context)에 Parent Id를 적용
   * @param request 애플리케이션 요청 Request
   */
  private void mdcSetParentId(HttpServletRequest request) {
    String parentId = request.getHeader(HEADER_PARENT_ID);
    mdcSetValue(MDC_PARENT_ID, parentId);
  }

  /**
   * MDC(Mapped Diagnostic Context)에 API Category를 적용
   * @param request - 애플리케이션 요청 Request
   */
  private void mdcApiCategory(HttpServletRequest request) {
    String requestURI = request.getRequestURI();
    String apiCategory = getApiCategory(requestURI);
    mdcSetValue(MDC_API_DOMAIN, apiCategory);
  }

  /**
   * MDC(Mapped Diagnostic Context)에 Trace Id를 적용
   * @param request  애플리케이션 요청 Request
   */
  private String mdcSetTraceId(HttpServletRequest request) {
    String traceId = request.getHeader(HEADER_TRACE_ID);
    if (traceId == null) {
      traceId = UUID.randomUUID().toString().replace("-", "");
    }
    mdcSetValue(MDC_TRACE_ID, traceId);
    return traceId;
  }

  /**
   * MDC(Mapped Diagnostic Context)에  [Key, Value] 형식으로  저장
   * @param key MDC 저장할 값의 Key
   * @param value  MDC 저장할 값
   */
  private void mdcSetValue(String key, String value) {
    if (value != null) {
      MDC.put(key, value);
    }
  }

  /**
   * Request URI과 정규식을 이용하여 API Category를 추출
   * requestURL이 유효하지 않을 때에는 "unknown"을 반환
   * @param requestURI  Request URI
   * @return API Category
   */
  private String getApiCategory(String requestURI) {
    if (requestURI == null) {
      return UNKNOWN_API_DOMAIN;
    }

    Pattern pattern = Pattern.compile("/v1/api/([^/]+).*");
    Matcher matcher = pattern.matcher(requestURI);
    if (matcher.matches()) {
      return matcher.group(1);
    } else {
      return UNKNOWN_API_DOMAIN;
    }
  }

}
```
### 실제 Logging

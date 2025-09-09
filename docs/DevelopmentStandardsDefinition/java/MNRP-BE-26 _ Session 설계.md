# MNRP-BE-26 : Session 설계

**페이지 ID**: 2107245596  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245596/MNRP-BE-26+Session  
**최종 수정**: 2025-08-13T10:03:48.918Z  
**작성자**: 최두영  
**경로**: MNRP-BE-26 : Session 설계

---

---

| **작성일** | **작성자** | **비고** |
| --- | --- | --- |
|  |  | Redis Session 방식으로 구체화 |
|  |  | 초안 작성 |

16truenonelisttrue

---

# 개요

- 본 문서는 안정적이고, 확장성 있는 세션 관리를 위해 표준 세션 관리 정책을 수립하고 그 기술적 배경과 구현 방안을 서술합니다.

# 목적

- 세션 관리 정책 표준화
- 분산 환경에서의 확장성 및 안정성 확보
- 코드 품질 및 유지보수성 향상
- 중앙 집중식 세션 데이터 관리

# Session 방식 비교

## 로컬 메모리 세션 (기본 HttpSession)

- 가장 전통적이고 간단한 방식으로, 별도 설정 없이 내장 웹 서버의 메모리에 세션을 저장합니다.

Local Session 자세히 보기

**작동 방식**

- 사용자가 로그인하면 `Server`는 `Session ID`를 생성하여 쿠키로 클라이언트에게 보냅니다.
- 이후 요청마다 클라이언트는 해당 `Session ID`를 보내고, 서버는 메모리에서 해당 세션 정보를 찾아 사용합니다.

**장단점**

- 장점

  - 단순함 : 추가적인 설정이나 외부 의존성이 필요 없음.
  - 빠른 속도 : 외부 네트워크 통신 없이 서버 메모리에서 직접 읽으므로 매우 빠름.
- 단점

  - 확장성 한계 : 서버를 Scale-out할 경우 세션이 공유되지 않습니다.
  - 재시작 시 세션 유실 : Application을 재시작하면 메모리에 저장된 모든 세션 정보가 사라짐.
  - 메모리 사용량 증가 : 사용자가 많을수록 서버의 메모리 사용량이 증가함.

**코드 예시**

- 특별한 설정 없이 일반적인 Controller에서 `HttpSession`을 주입받아 사용

```java
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseBody;
import jakarta.servlet.http.HttpSession;
import java.util.UUID;

@Controller
@RequestMapping("/session-test")
public class SessionTestController {

    @GetMapping("/local")
    @ResponseBody
    public String testLocalSession(HttpSession session) {
        String sessionId = (String) session.getAttribute("sessionId");
        if (sessionId == null) {
            sessionId = UUID.randomUUID().toString();
            session.setAttribute("sessionId", sessionId);
        }
        return "Current Local Session ID: " + sessionId;
    }
}
```

## 중앙 세션 저장소 (Redis 활용)

- 세션을 Redis와 같은 외부 저장소에 중앙 집중식으로 관리하는 방식으로, `Spring Session`을 통해 쉽게 구현 가능합니다.

Redis Session 자세히 보기

**작동방식**

- `Spring Session`이 `HttpSession` 구현체를 Redis에 데이터를 저장하는 구현체로 교체
- 개발자는 기존처럼 `HttpSession` 인터페이스를 그대로 사용하지만, 실제 데이터는 Redis에 저장되고 조회

**장단점**

- 장점

  - 뛰어난 확장성 : 여러 대의 서버가 Redis를 통해 세션을 공유하므로 손쉽게 수평 확장이 가능
  - 세션 영속성 : Application 서버가 재시작되어도 세션 정보가 Redis에 그대로 남아있음
  - 서버 메모리 절약 : 세션 데이터를 외부 저장소에 위임하여 서버 부담을 줄임
- 단점

  - 외부 시스템(Redis) 의존성 : Redis라는 별도의 시스템을 구축하고 관리해야 하는 부담이 생김
  - 약간의 네트워크 지연 : 세션 조회 시 약간의 네트워크 오버헤드가 발생하지만, 일반적으로 매우 빠르며 Virtual Threads가 I/O 대기 시간을 효율적으로 처리

**코드 예시**

1. 의존성 추가

```java
dependencies {
    // 1. Spring Data Redis: Redis와 쉽게 연동하는 기능을 제공합니다.
    implementation("org.springframework.boot:spring-boot-starter-data-redis")
    // 2. Spring Session Data Redis: HttpSession을 Redis 기반으로 동작하도록 자동 설정합니다.
    implementation("org.springframework.session:spring-session-data-redis")
}
```

2. `application.properties` 설정 추가

```yml
# Redis 설정
spring.data.redis.host=localhost
spring.data.redis.port=6379

# Spring Session 저장소 타입을 redis로 지정
spring.session.store-type=redis
# 세션 타임아웃 설정 (예: 30분)
spring.session.timeout=30m
```

3. Controller 코드는 로컬 세션 방식과 동일 (Spring Session이 처리)

```java
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseBody;
import jakarta.servlet.http.HttpSession;
import java.util.UUID;

@Controller
@RequestMapping("/session-test")
public class SessionTestController {

    @GetMapping("/redis")
    @ResponseBody
    public String testRedisSession(HttpSession session) {
        String sessionId = (String) session.getAttribute("sessionId");
        if (sessionId == null) {
            sessionId = UUID.randomUUID().toString();
            session.setAttribute("sessionId", sessionId);
        }
        return "Current Local Session ID: " + sessionId;
    }
}
```

## 토큰 기반 무상태(Stateless) 세션 (JWT 활용)

- 서버에 세션 상태를 저장하지 않고, 로그인 시 암호화된 토큰(JWT)을 발급하여 클라이언트가 매 요청마다 제출하는 방식입니다.

Token Session 자세히 보기

**작동방식**

- 서버는 클라이언트가 보낸 JWT의 서명을 검증하여 유효성을 확인하고, 토큰에 담긴 사용자 정보를 사용

**장단점**

- 장점

  - 완전한 무상태(Stateless) : 서버에 상태를 저장하지 않으므로 확장성이 매우 뛰어남
  - 높은 유연성(MSA, SPA 적합) : 쿠키나 특정 도메인에 종속되지 않아 App, Web 등 다양한 클라이언트 환경을 지원하기 좋음
  - 서버 자원 절약 : 서버에 세션 저장소가 필요 없음
- 단점

  - 토큰 탈취 위험 : 토큰이 탈취되면 만료될 때까지 악의적 사용이 가능
  - 강제 로그아웃의 어려움 : 한 번 발급된 토큰은 만료 전까지 유효하므로, 특정 사용자를 강제로 로그아웃시키려면 별도의 토큰 블랙리스트가 필요함
  - 토큰 크기 : 토큰에 담는 정보가 많아지면 요청 헤더의 크기가 커질 수 있음

**코드 예시**

1. 의존성 추가

```java
dependencies {
    implementation("io.jsonwebtoken:jjwt-api:0.12.5")
    runtimeOnly("io.jsonwebtoken:jjwt-impl:0.12.5")
    runtimeOnly("io.jsonwebtoken:jjwt-jackson:0.12.5")
}
```

1. JWT 유틸리티 및 필터, SecurityConfig 설정

```java
// JwtUtil.java - JWT 생성 및 검증 유틸리티
@Component
public class JwtUtil {
    private final SecretKey key = Jwts.SIG.HS256.key().build(); // 실제로는 application.properties 등에서 관리

    public String generateToken(String username) {
        return Jwts.builder()
                .subject(username)
                .issuedAt(new Date())
                .expiration(new Date(System.currentTimeMillis() + 1000 * 60 * 60)) // 1시간
                .signWith(key)
                .compact();
    }

    public String getUsernameFromToken(String token) {
        return Jwts.parser().verifyWith(key).build().parseSignedClaims(token).getPayload().getSubject();
    }
}

// JwtAuthenticationFilter.java - 요청 헤더에서 토큰을 검증하는 필터
@Component
@RequiredArgsConstructor
public class JwtAuthenticationFilter extends OncePerRequestFilter {
    private final JwtUtil jwtUtil;
    // ... doFilterInternal 구현 ...
    // 토큰 파싱 -> 유효성 검증 -> SecurityContext에 인증 정보 저장
}

// SecurityConfig.java - Spring Security 설정
@Configuration
@EnableWebSecurity
@RequiredArgsConstructor
public class SecurityConfig {
    private final JwtAuthenticationFilter jwtAuthenticationFilter;

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
            .csrf(AbstractHttpConfigurer::disable)
            .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS)) // 세션을 사용하지 않음
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/auth/login").permitAll()
                .anyRequest().authenticated()
            )
            .addFilterBefore(jwtAuthenticationFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }
}
```

## 비교 및 추천

| 구분 | 로컬 세션 | 중앙 세션 (Redis) | 토큰 기반 (JWT) |
| --- | --- | --- | --- |
| 확장성 | ❌ 낮음 | ✅ 높음 | ✅ 매우 높음 |
| 구현 난이도 | ✅ 매우 쉬움 | ✅ 쉬움 | △ 보통 |
| 서버 상태 | Stateful | Stateful (외부 위임) | Stateless |
| 세션 영속성 | ❌ 없음 | ✅ 높음 | (해당 없음) |
| 추천 상황 | 개발/테스트용, 소규모 단일 서버 | 일반적인 웹 애플리케이션, 향후 확장 고려 | MSA, SPA, 모바일 API |

기존 Repo에서 사용하는 방식인 Redis 활용 방식 추천 (Keycloak에서 Redis에 저장하는 방식 사용중)

# Redis Session Storage (중앙 세션 저장소)

인가/인증 설계에 따라 수정될 예정 (현재는 IAM이 별도로 분리된 상황 가정)

## 보안 정책

### 유휴 만료

- 사용자 활동이 없을 경우 30분 후 세션을 만료

### 절대 만료

- 보안 강화를 위해 사용자가 지속적으로 활동하더라도 인증 토큰 만료 시간에 따라 처리.
- Session에서는 Access Token 정보를 갖고 있음. (Sesssion에서는 추가적으로 민감하지 않은 정보를 갖고 있음)

  - Iam 서버에서 인증정보를 별도로 저장함.

### 쿠키 보안 속성

- XSS 및 CSRF 공격을 방지하고, 안전하지 않은 연결을 통한 쿠키 전송을 막기 위해 `application.yml`에 명시적으로 설정

  - 참조 사이트 : <https://develop-706.tistory.com/31>

```yml
server:
  servlet:
    session:
      cookie:
        http-only: true   # Javascript에서 쿠키 접근 방지
        secure: true      # HTTPS 환경에서만 쿠키 전송
        same-site: Strict # CSRF 공격 방지
```

## 구현

### 프로젝트 세팅

- 의존성 설정

```java
dependencies {
    implementation("org.springframework.boot:spring-boot-starter-data-redis")
    implementation("org.springframework.session:spring-session-data-redis")
}
```

- 설정 파일 추가

```yml
spring:
  session:
    store-type: redis
    timeout: 30m # 유휴 만료 시간
  redis:
    host: localhost
    port: 6379

server:
  servlet:
    session:
      cookie:
        http-only: true   # Javascript에서 쿠키 접근 방지
        secure: true      # HTTPS 환경에서만 쿠키 전송
        same-site: Strict # CSRF 공격 방지
```

### SessionKeyTypeCd

```java
public enum SessionKeyTypeCd {

    // --- Common Domain (공통) ---
    /** 현재 로그인한 사용자 정보 객체 (가장 대표적인 세션 데이터) */
	COMMON_USER_INFO("common:userInfo", "사용자 정보", UserDto.class), 
    /** 2단계 인증(MFA)을 통과했는지 여부를 담는 임시 상태 */
    COMMON_MFA_AUTHENTICATED("common:mfaAuthenticated", "MFA 인증 여부", Boolean.class),
    /** 사용자가 마지막으로 동의한 약관 버전 정보 */
    COMMON_LAST_AGREED_TERMS_VERSION("common:lastAgreedTermsVersion", "사용자 약관 정보", String.class),

   // finops
   // aws
   // vmware

    private final String key;
    private final String description;
    private final Class<?> valueType;
    
    SessionKeyTypeCd(String key, String description, Class<?> valueType) {
        this.key = key;
        this.description = description;
        this.valueType = valueType;
    }
    
    public Class<?> getValueType() { return valueType; }
}
```

### SessionUtil

```java
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpSession;

@Component
@Slf4j
public class SessionUtil {
    public void setAttribute(SessionKeyTypeCd sessionKeyTypeCd, Object value) {
        HttpSession session = getSession(true);
        
        // 1. Null 체크
        if (value == null) {
            session.removeAttribute(key.getKey());
            return;
        }
        
        // 2. 타입 검증
        if (!key.getValueType().isAssignableFrom(value.getClass())) {
            throw new IllegalArgumentException(
                String.format("Expected type %s for key %s, but got %s", 
                    key.getValueType().getSimpleName(), 
                    key.name(), 
                    value.getClass().getSimpleName())
            );
        }
        
        // 3. Serializable 체크
        if (!(value instanceof Serializable)) {
            throw new IllegalArgumentException("Session value must be Serializable");
        }
        
        session.setAttribute(key.getKey(), value);
        log.debug("Session attribute set: {} = {} ({})", 
            key, value, value.getClass().getSimpleName());

    }

    @SuppressWarnings("unchecked")
    public <T> T getAttribute(SessionKeyTypeCd sessionKeyTypeCd) {
        HttpSession session = getSession(false);
        if (session != null) {
            Object value = session.getAttribute(sessionKeyTypeCd.getKey());
            if (value != null) {
                // 타입 검증 후 안전한 캐스팅
                if (sessionKeyTypeCd.getValueType().isAssignableFrom(value.getClass())) {
                    return (T) value;
                } else {
                    log.warn("Type mismatch for key {}: expected {}, got {}", 
                        sessionKeyTypeCd, sessionKeyTypeCd.getValueType(), value.getClass());
                }
            }
        }
        return null;

    }

    public void invalidate() {
        try {
            HttpSession session = getSession(false);
            
            if (session != null) {
                String jwt = getAttribute(SessionKeyTypeCd.COMMON_JWT_ACCESS_TOKEN);
                // 인증 서버에 토큰 무효화 요청 (예: RestTemplate 호출 등)
                authServerClient.invalidateToken(jwt);
                session.invalidate();
                log.info("Session invalidated and JWT token invalidated");
            }
            
        } catch (Exception e) {
            log.error("Failed to invalidate session", e);
        }

    }

    // 추가 유틸리티 메서드들도 공통 getSession() 활용
    public boolean hasSession() {
        try {
            return getSession(false) != null;
        } catch (Exception e) {
            return false;
        }

    }

    public String getSessionId() {
        try {
            HttpSession session = getSession(false);
            return session != null ? session.getId() : null;
        } catch (Exception e) {
            return null;
        }

    }

    /**
     * 현재 요청의 HttpSession을 안전하게 획득
     */
    private HttpSession getSession(boolean isCreate) {
        try {
            ServletRequestAttributes servletRequestAttributes = 
                (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
            
            // 만약 요청 속성이 없다면(예: HTTP 요청이 아닌 경우), null을 반환합니다.
            if (servletRequestAttributes == null) {
                throw new IllegalStateException("No request context available");
            }
            
            // request.getSession(true)는 세션이 없으면 새로 생성하고, 있으면 기존 세션을 반환합니다.
            // request.getSession(false)는 세션이 없으면 null을 반환합니다.
            return servletRequestAttributes.getRequest().getSession(isCreate);
            
        } catch (Exception e) {
            log.error("Failed to get session (isCreate={})", isCreate, e);
            throw new RuntimeException("Session access failed", e);
        }
    }
    
}
```

### 사용 예시

```java
@RestController
public class UserController {

    @PostMapping("/login")
    public void login(@RequestBody UserDto userDto) {
        // ✅ 올바른 타입 - 성공
        sessionUtil.setAttribute(SessionKeyTypeCd.COMMON_USER_INFO, userDto);

        // 로그인 성공 시
        sessionUtil.setAttribute(SessionKeyTypeCd.COMMON_JWT_ACCESS_TOKEN, jwtAccessToken);
        
        // ❌ 잘못된 타입 - 컴파일 타임에 안전, 런타임에서 명확한 에러
        // sessionUtil.setAttribute(SessionKeyTypeCd.USER_INFO, "잘못된 문자열"); 
        // → IllegalArgumentException: Expected type UserDto for key USER_INFO, but got String
    }

    @GetMapping("/my-info")
    public UserDto getMyInfo() {
        // 세션에서 사용자 정보를 조회
        return sessionUtil.getAttribute(SessionKeyTypeCd.COMMON_USER_INFO);
    }
    
    @GetMapping("/login-time")
    public Boolean getLoginTime() {
        // ✅ 각 키마다 정확한 타입 반환
        return sessionUtil.getAttribute(SessionKeyTypeCd.COMMON_MFA_AUTHENTICATED);
    }

    @PostMapping("/logout")
    public void logout() {
        // 세션 무효화
        sessionUtil.invalidate();
    }
}
```

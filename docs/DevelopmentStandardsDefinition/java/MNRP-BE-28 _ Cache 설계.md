# MNRP-BE-28 : Cache 설계

**페이지 ID**: 2107245684  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245684/MNRP-BE-28+Cache  
**최종 수정**: 2025-08-13T10:04:17.815Z  
**작성자**: 최두영  
**경로**: MNRP-BE-28 : Cache 설계

---

| **작성일** | **작성자** | **비고** |
| --- | --- | --- |
|  |  | 초안 작성 |
|  |  | CaffeineCache 초안 추가 |
|  |  | CacheKey 공통화 (CaffeineCache) |

16truenonelisttrue

---

# 개요

- 본 문서는 Spring 어플리케이션 캐시 기능 표준을 제시합니다.
- 제공되는 캐싱 정책은 크게 2가지로 분산 캐시(Redis Cache)와 로컬 캐시(Caffeine Cache)을 사용합니다.
- Spring Boot에서 Redis를 사용하는 방법은 크게 두 가지로 나뉩니다. Redis의 기능을 직접 제어하는 '직접 제어 방식'과, 어노테이션을 통해 간단하게 캐싱을 적용하는 '추상화 방식'입니다. 각 방식의 특징과 사용 사례를 이해하면 상황에 맞는 최적의 방법을 선택할 수 있습니다.

# Redis Cache 구성

## 직접 제어 방식

- 개발자가 코드 내에서 명시적으로 Redis 명령을 실행하고 싶을 때 사용합니다. Redis의 다양한 자료구조를 직접 다루거나 캐싱 외의 목적으로 활용할 때 유용합니다.

### RedisTemplate<K, V>

- 가장 범용적인 템플릿으로, Key와 Value에 모든 종류의 Java 객체를 사용할 수 있습니다.
- 객체를 저장하기 위해서는 직렬화(Serialization) 방식 설정이 필요합니다.
- 사용 사례: 랭킹 보드(Sorted Set), 세션 관리(Hash), 분산 락(Set) 등 Redis의 특정 자료구조를 활용해야 하는 경우

### StringRedisTemplate

- Key와 Value를 모두 문자열(String)로 다루는 데 특화된 템플릿입니다.
- 별도의 직렬화 설정 없이 바로 사용할 수 있어 편리합니다.
- 사용 사례: 간단한 문자열 데이터 캐싱, 카운터, 기능 플래그 등

Java 객체를 다뤄야 하는 경우가 많을 것이라 생각되어 RedisTemplate으로 사용

## 추상화 방식: 선언적 캐싱 (@Cacheable 등)

- 반복적인 메서드 호출 결과를 캐싱하여 성능을 향상시키는 것이 주 목적일 때 사용합니다. 비즈니스 로직과 캐싱 코드를 분리하여 코드를 깔끔하게 유지할 수 있습니다.
- `@Cacheable, @CachePut, @CacheEvict` 등의 어노테이션을 메서드에 추가하여 사용합니다.
- Spring이 내부적으로 `RedisCacheManager`와 `RedisTemplate`을 사용하여 캐시 로직을 자동으로 처리해 줍니다.
- 사용 사례: DB 조회 결과, 외부 API 호출 결과 등 자주 호출되지만 결과가 자주 변하지 않는 데이터 캐싱

## 언제 무엇을 써야 할까?

- 간단한 캐싱이 목적이라면? → `@Cacheable` 사용을 권장합니다. 코드가 깔끔해지고 생산성이 높아집니다.
- Redis의 특정 자료구조를 사용하거나, 캐싱 외의 기능이 필요하다면? → 직접 제어 방식
- 상황에 맞게 적재적소로 사용해야 합니다.

| 방식 | 사용 목적 | 예시 |
| --- | --- | --- |
| 추상화 방식 | 성능 향상을 위한 캐싱 (반복 조회 줄이기) | DB 조회 결과, 외부 API 호출 결과 캐싱 |
| 직접 제어 방식 | Redis 자료구조를 활용한 기능 구현 | 실시간 랭킹, 채팅/알림, 분산 락, 세션 관리 |

## 구현

### Spring 설정

- dependency

```java
dependencies {
    implementation("org.springframework.boot:spring-boot-starter-data-redis")
}
```

- 접속 정보 설정

```yml
spring:
  redis:
    host: localhost
    port: 6379
    # password: your-redis-password # 비밀번호가 설정된 경우
```

### CacheKey 관리

```java
package kr.co.example.config;

public class CacheKey {
    public static final int DEFAULT_EXPIRE_SEC = 60;

    // Cache 종류
    public static final String REDIS = "redis";
    public static final String CAFFEINE = "caffeine";
  
    // 도메인 정의
    public static final String FINOPS = "finops";
    public static final String AWS = "aws";
    public static final String VMWARE = "vmware";
    public static final String GOVERANCE = "goverance";

    // 서브도메인 조합 예시
    public static final String FINOPS_USERS = REDIS + FINOPS + ":users";
    public static final String AWS_INSTANCES = REDIS + AWS + ":instances";
    public static final String VMWARE_VMS = REDIS + VMWARE + ":vms";

    public static final String REDIS_GOVERANCE_USER_PROFILE_IMAGE = REDIS + GOVERANCE + ":userProfileImage";
    public static final int REDIS_GOVERANCE_USER_PROFILE_IMAGE_EXPIRE_SEC = 300;
}
```

### RedisTemplate

#### 설정

```java
package com.example.demo.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.data.redis.serializer.StringRedisSerializer;
import org.springframework.data.redis.serializer.Jackson2JsonRedisSerializer;

@Configuration
public class RedisTemplateConfig {

    @Bean
    public RedisTemplate<String, Object> redisTemplate(RedisConnectionFactory connectionFactory) {
      RedisTemplate<String, Object> template = new RedisTemplate<>();
      template.setConnectionFactory(connectionFactory);
      template.setKeySerializer(new StringRedisSerializer());
      
      // ObjectMapper 설정
      ObjectMapper objectMapper = new ObjectMapper();
      objectMapper.setVisibility(PropertyAccessor.ALL, JsonAutoDetect.Visibility.ANY);
      // Spring Boot 3.0 이후 방식
      objectMapper.activateDefaultTyping(
          LaissezFaireSubTypeValidator.instance,
          ObjectMapper.DefaultTyping.NON_FINAL,
          JsonTypeInfo.As.PROPERTY
      );
      
      // 생성자를 통한 ObjectMapper 설정 (최신 방식)
      Jackson2JsonRedisSerializer<Object> serializer = 
          new Jackson2JsonRedisSerializer<>(objectMapper, Object.class);
      
      template.setValueSerializer(serializer);
      template.setHashKeySerializer(new StringRedisSerializer());
      template.setHashValueSerializer(serializer);
      template.afterPropertiesSet();
      return template;
  }
}
```

#### 서비스

```java
package com.okestro.maestro.admin.common.api.service;

import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class RedisTemplateService {

    private final RedisTemplate<String, Object> redisTemplate;

    // =================== String (문자열) ===================

    /**
     * [String] 값을 저장합니다.
     * @param key Redis 키
     * @param value 저장할 값 (모든 타입 가능)
     * @param <T> 값의 타입
     */
    public <T> void setValues(String key, T value) {
        redisTemplate.opsForValue().set(key, value);
    }

    /**
     * [String] 값을 저장하고 만료 시간을 설정합니다.
     * @param key Redis 키
     * @param value 저장할 값 (모든 타입 가능)
     * @param duration 만료 시간
     * @param <T> 값의 타입
     */
    public <T> void setValues(String key, T value, Duration duration) {
        redisTemplate.opsForValue().set(key, value, duration);
    }

    /**
     * [String] 값을 조회합니다.
     * @param key Redis 키
     * @param <T> 반환받을 값의 타입
     * @return 조회된 값을 담은 Optional 객체. 키가 없으면 Optional.empty() 반환.
     * @throws ClassCastException 저장된 값과 요청한 타입이 일치하지 않을 경우 발생할 수 있습니다.
     */
    @SuppressWarnings("unchecked")
    public <T> Optional<T> getValues(String key) {
        Object value = redisTemplate.opsForValue().get(key);
        return Optional.ofNullable((T) value);
    }

    // =================== Hash (해시) ===================

    /**
     * [Hash] 필드에 값을 저장합니다.
     * @param key Redis 키
     * @param hashKey Hash의 필드 키
     * @param value 저장할 값
     * @param <T> 값의 타입
     */
    public <T> void setHash(String key, String hashKey, T value) {
        redisTemplate.opsForHash().put(key, hashKey, value);
    }

    /**
     * [Hash] 특정 필드의 값을 조회합니다.
     * @param key Redis 키
     * @param hashKey Hash의 필드 키
     * @param <T> 반환받을 값의 타입
     * @return 조회된 값을 담은 Optional 객체
     * @throws ClassCastException 저장된 값과 요청한 타입이 일치하지 않을 경우 발생할 수 있습니다.
     */
    @SuppressWarnings("unchecked")
    public <T> Optional<T> getHash(String key, String hashKey) {
        Object value = redisTemplate.opsForHash().get(key, hashKey);
        return Optional.ofNullable((T) value);
    }

    /**
     * [Hash] 전체 필드와 값들을 조회합니다.
     * @param key Redis 키
     * @return 조회된 Hash 전체를 담은 Map 객체
     */
    public Map<String, Object> getAllHash(String key) {
        Map<Object, Object> rawMap = redisTemplate.opsForHash().entries(key);
        return rawMap.entrySet().stream()
                .collect(Collectors.toMap(entry -> (String) entry.getKey(), Map.Entry::getValue));
    }

    // =================== List (리스트) ===================

    /**
     * [List] 값을 리스트의 오른쪽에 추가합니다. (RPUSH)
     * @param key Redis 키
     * @param value 저장할 값
     * @param <T> 값의 타입
     */
    public <T> void setList(String key, T value) {
        redisTemplate.opsForList().rightPush(key, value);
    }

    /**
     * [List] 특정 범위의 값들을 조회합니다. (LRANGE)
     * @param key Redis 키
     * @param start 시작 인덱스 (0부터)
     * @param end 종료 인덱스 (-1은 마지막 요소까지)
     * @param <T> 리스트 요소의 타입
     * @return 조회된 리스트를 담은 Optional 객체
     */
    @SuppressWarnings("unchecked")
    public <T> Optional<List<T>> getList(String key, long start, long end) {
        List<Object> rawList = redisTemplate.opsForList().range(key, start, end);
        if (rawList == null) {
            return Optional.empty();
        }
        List<T> castedList = (List<T>) (List<?>) rawList;
        return Optional.of(castedList);
    }

    // =================== Set (집합) ===================

    /**
     * [Set] 데이터들을 추가합니다. 중복된 값은 추가되지 않습니다.
     * @param key Redis 키
     * @param values 추가할 값들
     * @param <T> 값의 타입
     */
    @SuppressWarnings("unchecked")
    public <T> void addToSet(String key, T... values) {
        redisTemplate.opsForSet().add(key, values);
    }

    /**
     * [Set] 모든 멤버를 조회합니다.
     * @param key Redis 키
     * @param <T> Set 요소의 타입
     * @return 조회된 Set을 담은 Optional 객체
     */
    @SuppressWarnings("unchecked")
    public <T> Optional<Set<T>> getSetMembers(String key) {
        Set<Object> rawSet = redisTemplate.opsForSet().members(key);
        if (rawSet == null) {
            return Optional.empty();
        }
        Set<T> castedSet = (Set<T>) (Set<?>) rawSet;
        return Optional.of(castedSet);
    }

    // =================== Common (공통) ===================

    /**
     * 지정된 키를 삭제합니다.
     * @param key 삭제할 Redis 키
     */
    public void deleteValues(String key) {
        redisTemplate.delete(key);
    }

    /**
     * 지정된 키에 만료 시간을 설정합니다.
     * @param key Redis 키
     * @param timeout 만료 시간
     * @param timeUnit 시간 단위
     */
    public void expire(String key, long timeout, TimeUnit timeUnit) {
        redisTemplate.expire(key, timeout, timeUnit);
    }
}
```

#### 예시

```java
@Service
@RequiredArgsConstructor
public class SomeApplicationService {

    private final RedisTemplateService redisTempService;

    public void updateUserProfile(String userId, UserProfileDto userProfile) {
        String key = CacheKey.REDIS_GOVERANCE_USER_PROFILE_IMAGE + userId;

        redisTempService.setValues(key, userProfile, Duration.ofSeconds(CacheKey.REDIS_GOVERANCE_USER_PROFILE_IMAGE_EXPIRE_SEC));
    }

    public Optional<UserProfileDto> getUserProfile(String userId) {
        String key = CacheKey.REDIS_GOVERANCE_USER_PROFILE_IMAGE + userId;
        
        return redisTempService.<UserProfileDto>getValues(key)
                .map(profile -> {
                    // 값이 있을 때만 실행되는 로직
                    log.info("Cache hit for user: " + userId);
                    return profile;
                });
    }

    public void useUserProfile(String userId) {
        getUserProfile(userId).ifPresentOrElse(
            profile -> log.info("사용자 이름: " + profile.getName()),
            () -> log.error("캐시에서 사용자 정보를 찾을 수 없습니다.")
        );
    }
    
}
```

### 추상화 방식

#### 설정

```java
package kr.co.example.config;

import org.springframework.cache.annotation.EnableCaching;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.cache.CacheKeyPrefix;
import org.springframework.data.redis.cache.RedisCacheConfiguration;
import org.springframework.data.redis.cache.RedisCacheManager;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.serializer.GenericJackson2JsonRedisSerializer;
import org.springframework.data.redis.serializer.RedisSerializationContext;
import org.springframework.data.redis.serializer.StringRedisSerializer;

import java.time.Duration;
import java.util.HashMap;
import java.util.Map;

@EnableCaching
@Configuration
public class RedisCacheConfig {

    @Bean
    public RedisCacheManager cacheManager(RedisConnectionFactory connectionFactory) {

        // 1. 전역 캐시 설정: 값 직렬화 방식 추가
        RedisCacheConfiguration configuration = RedisCacheConfiguration.defaultCacheConfig()
                .disableCachingNullValues()
                .entryTtl(Duration.ofSeconds(CacheKey.DEFAULT_EXPIRE_SEC))
                .computePrefixWith(CacheKeyPrefix.simple())
                .serializeKeysWith(RedisSerializationContext.SerializationPair.fromSerializer(new StringRedisSerializer()))
                .serializeValuesWith(RedisSerializationContext.SerializationPair.fromSerializer(new GenericJackson2JsonRedisSerializer()));

        Map<String, RedisCacheConfiguration> cacheConfigurations = new HashMap<>();
        
        // 2. 특정 캐시 설정: 전역 설정을 상속받아 TTL만 변경
        cacheConfigurations.put(CacheKey.REDIS_GOVERANCE_USER_PROFILE_IMAGE, configuration // 기존 configuration 객체 재사용
                .entryTtl(Duration.ofSeconds(CacheKey.REDIS_GOVERANCE_USER_PROFILE_IMAGE_EXPIRE_SEC)));

        return RedisCacheManager.RedisCacheManagerBuilder
                .fromConnectionFactory(connectionFactory)
                .cacheDefaults(configuration)
                .withInitialCacheConfigurations(cacheConfigurations)
                .build();
    }
}
```

#### 서비스

```java
@Cacheable - Read
@CachePut - Create, Update
@CacheEvict - Delete
```

#### 예시

```java
// UserProfileService.java
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.CachePut;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;

@Service
public class UserProfileService {

    /**
     * READ 작업: @Cacheable
     * - 캐시에 "userProfile::{id}" 키가 있으면, 메서드를 실행하지 않고 캐시된 값을 즉시 반환합니다.
     * - 캐시에 값이 없으면, 메서드를 실행하고 그 결과를 캐시에 저장한 후 반환합니다.
     * - unless = "#result == null" : 메서드 결과가 null이면 캐싱하지 않습니다.
     */
    @Cacheable(value = CacheKey.USER_PROFILE, key = "#id", unless = "#result == null")
    public UserProfile findById(String id) {
        // DB 조회 시뮬레이션 (2초 소요)
        try {
            Thread.sleep(2000);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        log.info("Finding user from DB: " + id);
        // 실제로는 DB에서 데이터를 조회하는 로직이 들어갑니다.
        return new UserProfile(id, "User " + id, id + "@example.com");
    }

    /**
     * CREATE / UPDATE 작업: @CachePut
     * - @Cacheable과 달리, 메서드를 항상 실행합니다.
     * - 메서드의 실행 결과를 캐시에 저장(업데이트)합니다.
     * - 주로 데이터 생성 또는 수정 시 캐시를 최신 상태로 유지하기 위해 사용됩니다.
     */
    @CachePut(value = CacheKey.USER_PROFILE, key = "#userProfile.id")
    public UserProfile update(UserProfile userProfile) {
        log.info("Updating user profile in DB: " + userProfile.getId());
        // 실제로는 DB에 데이터를 저장/수정하는 로직이 들어갑니다.
        return userProfile;
    }

    /**
     * DELETE 작업: @CacheEvict
     * - "userProfile::{id}" 키에 해당하는 캐시 데이터를 삭제합니다.
     * - 메서드가 성공적으로 실행 완료되면 캐시가 제거됩니다.
     */
    @CacheEvict(value = CacheKey.USER_PROFILE, key = "#id")
    public void deleteById(String id) {
        log.info("Deleting user from DB: " + id);
        // 실제로는 DB에서 데이터를 삭제하는 로직이 들어갑니다.
    }
}
```

# 로컬 캐시 구성(Caffeine Cache)

메모리 기반 저장 방식으로 데이터를 JVM 힙 메모리에 저장하는 방식입니다.

- JVM 내부에서 처리하기 때문에 네트워크 I/O 가 따로 존재하지 않아서 매우 빠른 접근 속도를 갖습니다.
- 프로세스가 종료되었을 때 메모리에 저장되어 있는 데이터도 같이 소실되게 됩니다.(휘발성)
- 메모리에 데이터가 저장됨으로써 하나의 애플리케이션 인스턴스 내에서만 유효합니다.

| **장점** | **단점** |
| --- | --- |
| - 빠른 성능 - 단순한 구현 - 비용 효율성 - 높은 안정성 | - 메모리 제약 - 데이터 일관성 문제 - 확장성 제한 - 데이터 휘발성 |

## 언제 써야 할까?

아래와 같은 제약사항으로 인하여 로컬 캐시는 **변경 빈도가 낮고, 일관성 요구사항이 상대적으로 낮으며, 메모리 사용량을 적절히 제어할 수 있는 데이터**에 한정하여 사용해야 한다.

### 제약사항

메모리 제약 : 힙 메모리 사용으로 애플리케이션의 메모리 사용량이 증가, 메모리 부족 시 GC으로 인한 성능 저하가 발생합니다.

분산 환경 : 캐시 동기화 메커니즘이 없어 데이터 불일치가 발생, 독립적인 캐시를 가지므로 데이터 일관성 문제가 발생가 발생합니다.

## 구현

### Gradle

```java
implementation 'com.github.ben-manes.caffeine:caffeine:3.1.8'
```

### Spring 설정 클래스


```java
import org.springframework.cache.CacheManager;
import org.springframework.cache.annotation.EnableCaching;
import org.springframework.cache.caffeine.CaffeineCacheManager;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import com.github.benmanes.caffeine.cache.Caffeine;

@Configuration
@EnableCaching
public class CacheConfig {
    
    @Bean
    public CacheManager cacheManager() {
        CaffeineCacheManager cacheManager = new CaffeineCacheManager();
        cacheManager.setCaffeine(caffeineCacheBuilder());
        return cacheManager;
    }
    
    private Caffeine<Object, Object> caffeineCacheBuilder() {
        return Caffeine.newBuilder()
            .initialCapacity(100)
            .maximumSize(1000)
            .expireAfterAccess(Duration.ofMinutes(30))
            .recordStats();
    }
    
    @Bean
    public CacheManager customCacheManager() {
        CaffeineCacheManager cacheManager = new CaffeineCacheManager();
        
        // 다양한 캐시별 설정
        cacheManager.registerCustomCache("users", 
            Caffeine.newBuilder()
                .maximumSize(500)
                .expireAfterWrite(Duration.ofMinutes(10))
                .build());
                
        cacheManager.registerCustomCache("products", 
            Caffeine.newBuilder()
                .maximumSize(1000)
                .expireAfterAccess(Duration.ofHours(1))
                .build());
                
        return cacheManager;
    }
}

```

### 서비스에서 캐시 사용

```java
import org.springframework.cache.annotation.Cacheable;
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.CachePut;
import org.springframework.stereotype.Service;

@Service
public class UserService {
    
    @Cacheable(value = CacheKey.CAFFEINE_USERS, key = "#userId")
    public User findById(String userId) {
        // 데이터베이스에서 사용자 조회
        return userRepository.findById(userId);
    }
    
    @Cacheable(value = CacheKey.CAFFEINE_USERS, key = "#email", condition = "#email.length() > 5")
    public User findByEmail(String email) {
        return userRepository.findByEmail(email);
    }
    
    @CachePut(value = CacheKey.CAFFEINE_USERS, key = "#user.id")
    public User updateUser(User user) {
        return userRepository.save(user);
    }
    
    @CacheEvict(value = CacheKey.CAFFEINE_USERS, key = "#userId")
    public void deleteUser(String userId) {
        userRepository.deleteById(userId);
    }
    
    @CacheEvict(value = CacheKey.CAFFEINE_USERS, allEntries = true)
    public void clearUserCache() {
        // 모든 사용자 캐시 제거
    }
}
```

### application.yml 설정

```yml
spring:
  cache:
    type: caffeine
    caffeine:
      spec: maximumSize=1000,expireAfterAccess=30m
    cache-names:
      - users
      - products
      - orders
```

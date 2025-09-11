# MNRP-GO-18: Cache 설계

**페이지 ID**: 2107310636  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310636/MNRP-GO-18+Cache  
**최종 수정**: 2025-08-13T10:27:05.741Z  
**작성자**: 최두영  
**경로**: MNRP-GO-18: Cache 설계

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.08.01 | 초안 작성 |

none

## 1. 개요

본 문서는 Go 언어 기반 애플리케이션에서 Redis를 활용한 캐시 전략을 정의합니다.
Go 생태계에서는 Redis를 단순 키-값 저장소 외에도 작업 큐(Asynq), 세션 저장소, 캐시 DB 등 다양한 방식으로 활용할 수 있습니다.

본 문서는 다음 두 가지 Redis 사용 방식을 기준으로 작성되었습니다:

- **직접 제어 방식 (Low-Level 접근)**: `go-redis`, `redis/v9` 클라이언트를 이용해 Redis의 자료구조를 직접 조작
- **추상화 방식 (High-Level 캐시 추상화)**: 레이어 기반의 캐시 인터페이스 정의 및 Wrapper 활용

---

## 2. Redis 캐시 구성도

20.800206726764520592396241REDIS303https://okestro.atlassian.net/wikiREDIS01141.63861072018271140

---

## 3. 직접 제어 방식

### 3.1 목적

- Redis를 단순 캐시 외에도 작업 큐, 세션, 실시간 데이터 저장소 등으로 활용할 때 사용
- `go-redis/v9` 또는 `asynq.RedisClientOpt` 등을 사용

### 3.2 예시 사용처

- 실시간 랭킹(Sorted Set)
- 분산 락(Set)
- 세션 저장(Hash)
- 큐 작업 관리(List)

### 3.3 샘플 코드 (go-redis)

```go
rdb := redis.NewClient(&redis.Options{
    Addr:     "localhost:6379",
    Password: "", // 비밀번호 필요 시 입력
    DB:       0,
})

// 문자열 저장
err := rdb.Set(ctx, "key", "value", 10*time.Second).Err()

// 리스트 저장
rdb.RPush(ctx, "queue", "task-1", "task-2")

// 해시 조회
rdb.HSet(ctx, "session:123", "token", "abc123")
```

---

## 4. 추상화 방식: 캐시 인터페이스 정의

### 4.1 목적

- 비즈니스 로직과 캐시 로직 분리
- 중복 조회 방지, 성능 향상
- 도메인 중심의 Key 관리

### 4.2 캐시 인터페이스 예시

```go
type UserProfileCache interface {
    Get(ctx context.Context, userID string) (*UserProfile, error)
    Set(ctx context.Context, userID string, profile *UserProfile, ttl time.Duration) error
    Delete(ctx context.Context, userID string) error
}
```

### 4.3 Redis 구현체 예시

```go
type RedisUserProfileCache struct {
    client redis.UniversalClient
    prefix string
}

func (c *RedisUserProfileCache) key(userID string) string {
    return fmt.Sprintf("%s:%s", c.prefix, userID)
}

func (c *RedisUserProfileCache) Get(ctx context.Context, userID string) (*UserProfile, error) {
    val, err := c.client.Get(ctx, c.key(userID)).Result()
    if err == redis.Nil {
        return nil, nil
    } else if err != nil {
        return nil, err
    }
    var profile UserProfile
    if err := json.Unmarshal([]byte(val), &profile); err != nil {
        return nil, err
    }
    return &profile, nil
}

func (c *RedisUserProfileCache) Set(ctx context.Context, userID string, profile *UserProfile, ttl time.Duration) error {
    data, err := json.Marshal(profile)
    if err != nil {
        return err
    }
    return c.client.Set(ctx, c.key(userID), data, ttl).Err()
}

func (c *RedisUserProfileCache) Delete(ctx context.Context, userID string) error {
    return c.client.Del(ctx, c.key(userID)).Err()
}
```

---

## 5. 캐시 키 관리

```go
const (
    DefaultTTL                      = 60 * time.Second
    GOVERANCE_USER_PROFILE_IMAGE    = "goverance:userProfileImage"
    GOVERANCE_USER_PROFILE_IMAGE_TTL = 300 * time.Second
)
```

---

## 6. 실사용 예시 (서비스 레이어)

```go
type UserService struct {
    dbRepo UserRepository
    cache  UserProfileCache
}

func (s *UserService) GetUserProfile(ctx context.Context, id string) (*UserProfile, error) {
    if profile, _ := s.cache.Get(ctx, id); profile != nil {
        log.Println("Cache hit for user:", id)
        return profile, nil
    }

    profile, err := s.dbRepo.FindByID(ctx, id)
    if err != nil {
        return nil, err
    }
    _ = s.cache.Set(ctx, id, profile, GOVERANCE_USER_PROFILE_IMAGE_TTL)
    return profile, nil
}

func (s *UserService) UpdateUserProfile(ctx context.Context, profile *UserProfile) error {
    err := s.dbRepo.Update(ctx, profile)
    if err != nil {
        return err
    }
    return s.cache.Set(ctx, profile.ID, profile, GOVERANCE_USER_PROFILE_IMAGE_TTL)
}

func (s *UserService) DeleteUserProfile(ctx context.Context, id string) error {
    err := s.dbRepo.DeleteByID(ctx, id)
    if err != nil {
        return err
    }
    return s.cache.Delete(ctx, id)
}
```

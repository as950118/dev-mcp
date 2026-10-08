# 기능 명: 로그인 이력 조회

---

## 1. 개요
사용자의 로그인 활동을 추적 및 감사하기 위해 로그인 이력을 저장한 테이블에서 조건에 따라 로그인 기록을 조회하는 기능을 제공합니다.  
이 기능은 관리자 또는 사용자가 자신의 로그인 기록을 확인하는 데 사용됩니다.

---

## 2. 목적
- 보안 감사 및 이상 로그인 탐지를 위한 근거 자료 확보  
- 사용자 활동 이력 제공  
- 관리자에 의한 시스템 사용 추적  

---

## 3. 대상 사용자
- 시스템 관리자  
- 일반 사용자 (본인 이력만 조회)  

---

## 4. 로그인 이력 테이블 (Entity)

해당 테이블은 `package example.persistence.entities` 에 정의된 `LoginTraceEntity.java` 파일 기준입니다.

| 필드명           | 타입        | 설명                             |
|----------------|------------|----------------------------------|
| `id`           | Long (PK)  | 로그인 이력 고유 ID                    |
| `email`        | String     | 로그인 시도 대상 이메일 주소             |
| `host`         | String     | 로그인 요청을 보낸 호스트 또는 IP 정보      |
| `loginTriedAt` | Timestamp  | 로그인 시도 시각                        |
| `isSucceeded`  | Boolean    | 로그인 성공 여부                        |
| `isDeleted`    | Boolean    | 삭제 여부 (조회 시 제외 필터로 사용 가능)     |
| `bannedUntil`  | Timestamp  | 계정이 차단된 경우, 차단 해제 시각           |

---

## 5. 기능 상세 요구사항

### 5.1 조회 조건

| 조건명           | 타입      | 필수 여부 | 설명                                     |
|----------------|----------|---------|----------------------------------------|
| `email`        | String   | 필수      | 조회할 사용자 이메일                            |
| `startDate`    | Date     | 선택      | 조회 기간 시작일 (`loginTriedAt >=`)             |
| `endDate`      | Date     | 선택      | 조회 기간 종료일 (`loginTriedAt <=`)             |
| `isSucceeded`  | Boolean  | 선택      | 로그인 성공/실패 여부 필터링                      |
| `isDeleted`    | Boolean  | 자동 처리 | 기본적으로 `false`인 경우만 조회                  |

---

### 5.2 정렬 및 페이징

- 기본 정렬: `loginTriedAt DESC`  
- 페이징 지원: `pageNumber`, `pageSize`

---

### 5.3 출력 항목

- 로그인 시각 (`loginTriedAt`)  
- 이메일 (`email`)  
- 호스트 정보 (`host`)  
- 성공 여부 (`isSucceeded`)  
- 차단 해제 시각 (`bannedUntil`) – 필요 시 표시  

---

## 6. API 설계 예시

### ✅ 요청

```
GET /u/user/login-traces
```

#### 요청 예시

```
GET /api/login-traces?email=test@example.com&isSucceeded=false&startDate=2025-07-01&endDate=2025-07-22&pageNumber=0&pageSize=10
```

---

### ✅ 응답 예시

```json
{
  "responseTime": "2025-07-22T05:40:55.398689304",
  "errorMessage": null,
  "data": {
    "content": [
      {
        "loginTriedAt": "2025-07-22T10:42:01",
        "email": "test@example.com",
        "host": "192.168.0.10",
        "isSucceeded": false,
        "bannedUntil": "2025-07-22T10:47:00"
      }
    ],
    "pageNumber": 0,
    "pageSize": 5,
    "totalElements": 0,
    "totalPages": 0,
    "last": true,
    "first": true,
    "empty": true
  },
  "status": 200
}
```

---

> 📌 참고:  
> - 일반 사용자는 자신의 이메일 기준만 조회할 수 있으며  
> - 관리자는 별도의 권한 검증을 통해 전체 사용자의 이력을 조회할 수 있습니다.
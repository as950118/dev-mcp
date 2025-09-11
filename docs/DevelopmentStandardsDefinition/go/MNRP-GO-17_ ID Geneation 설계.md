# MNRP-GO-17: ID Generation 설계

**페이지 ID**: 2107310592  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310592/MNRP-GO-17+ID+Geneation  
**최종 수정**: 2025-08-13T10:27:00.294Z  
**작성자**: 최두영  
**경로**: MNRP-GO-17: ID Generation 설계

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.08.01 |  |
|  | 2025.08.07 |  |

none

## 1. 개요

- 비즈니스 요구사항에 따라 추적 가능한 비즈니스 ID(RID)를 발급하고,
  **단건/대량 요청 모두에서 원자성·동시성·성능**을 보장하기 위한 설계 문서입니다.
- 본 설계는 `rid_sequence_pool` 테이블을 기반으로 **프리픽스별 날짜 단위 시퀀스 관리**를 수행합니다.
- Go(GORM) 기반으로 트랜잭션을 활용해 **시퀀스 예약 및 RID 생성**을 처리하며, 추후 **메타데이터/태그 로그 테이블**과 연동 가능합니다.

---

## 2. 아키텍처

### 2.1 아키텍처 다이어그램

2100206022250920593707601다이어그램44https://okestro.atlassian.net/wiki다이어그램0707.5258.5

---

## 3. 테이블 설계

### 3.1 `tb_go_id_generation`정의

```sql
CREATE TABLE IF NOT EXISTS mstr_go_id_generation (
  id            VARCHAR(48) NOT NULL COMMENT '통합 ID',
  language      ENUM('JV', 'GO') NOT NULL COMMENT '언어구분',
  service_user  VARCHAR(3) NOT NULL COMMENT 'SYS,PTR',
  service_name  VARCHAR(10) NOT NULL COMMENT '서비스 이름',
  resource_id   VARCHAR(32) NOT NULL COMMENT '예: vm-123',
  resource_type VARCHAR(10) NOT NULL COMMENT '리소스 타입',
  ulid          VARCHAR(26) NOT NULL COMMENT 'ULID',
  provider_id   VARCHAR(32) NULL COMMENT '공급자 ID',
  is_delete     TINYINT(1) NOT NULL DEFAULT 0 COMMENT '삭제 여부(0=미삭제,1=삭제)',
  created_at    TIMESTAMP NULL DEFAULT current_timestamp(),
  updated_at    TIMESTAMP NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (id),
  UNIQUE KEY uk_ulid (ulid)
) ENGINE=InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_general_ci;


CREATE TABLE mstr_go_id_generation_history (
  id            VARCHAR(26) NOT NULL COMMENT '히스토리 PK',
  generation_id VARCHAR(48) NOT NULL COMMENT 'tb_go_id_generation.id 참조',
  target_type   VARCHAR(10) NOT NULL COMMENT '예: vm',
  target_id     VARCHAR(32) NOT NULL COMMENT '예: vm-123',
  action        ENUM('create', 'update', 'delete') NOT NULL COMMENT '액션',
  description   VARCHAR(255) NOT NULL COMMENT '설명',
  api_version   VARCHAR(10) NOT NULL COMMENT '예: v1',
  request_info  VARCHAR(255) NOT NULL COMMENT '요청 정보',
  created_at    TIMESTAMP NULL DEFAULT current_timestamp(),
  PRIMARY KEY (id),
  KEY fk_tb_go_id_generation_id_idx (generation_id),
  CONSTRAINT fk_tb_go_id_generation_id
    FOREIGN KEY (generation_id)
    REFERENCES mstr_go_id_generation (id)
    ON DELETE CASCADE
) ENGINE=InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_general_ci;
```

- **Primary Key:** 프리픽스(`SU+SC+RT+DATE`) 단위로 고유 행 관리
- **last\_val:** 발급된 마지막 시퀀스 값
- **행 단위 잠금(Row-level Lock)** 으로 동시성 보장
- **Reserve-by-N 방식**으로 다건 발급 최적화

---

## 4. ID 순서

- 예시: GO(언어구분)-SYS(서비스유저)-USR(서비스명)-MEMBER(리소스타입)-ULID

## 5. 발급 로직

### 4.1 단건 발급

```sql
INSERT INTO rid_sequence_pool(service_user, service_code, resource_type, yyyymmdd, last_val)
VALUES (?, ?, ?, ?, 0)
ON DUPLICATE KEY UPDATE last_val = LAST_INSERT_ID(last_val + 1);

SELECT LAST_INSERT_ID();  -- seq
```

### 4.2 대량 발급 (Reserve-by-N)

```sql
INSERT INTO rid_sequence_pool(service_user, service_code, resource_type, yyyymmdd, last_val)
VALUES (?, ?, ?, ?, 0)
ON DUPLICATE KEY UPDATE last_val = LAST_INSERT_ID(last_val + ?);

SELECT LAST_INSERT_ID(); -- new_last
-- 범위: start = new_last - N + 1, end = new_last
```

---

## 5. Go(GORM) 구현 예시

### 5.1 단건 RID 생성

```go
func (s *RIDService) GenerateRID(ctx context.Context, su, sc, rt string, when time.Time) (string, error) {
	su, sc, rt, err := normalizeAndValidateSU_SC_RT(su, sc, rt)
	if err != nil {
		s.Logger.Warn("invalid prefix input", "err", err)
		return "", err
	}
	kst, _ := time.LoadLocation("Asia/Seoul")
	date := when.In(kst).Format("20060102")

	const upsert = `
INSERT INTO rid_sequence_pool(service_user, service_code, resource_type, yyyymmdd, last_val)
VALUES (?, ?, ?, ?, 0)
ON DUPLICATE KEY UPDATE last_val = LAST_INSERT_ID(last_val + 1);`

	var rid string
	err = s.DB.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		if err := tx.Exec(upsert, su, sc, rt, date).Error; err != nil {
			return fmt.Errorf("sequence upsert: %w", err)
		}
		var seq int64
		if err := tx.Raw(`SELECT LAST_INSERT_ID()`).Scan(&seq).Error; err != nil {
			return fmt.Errorf("fetch last_insert_id: %w", err)
		}
		rid = fmt.Sprintf("%s-%s-%s-%s-%06d", su, sc, rt, date, seq)
		return nil
	})
	if err != nil {
		return "", err
	}
	s.Logger.Info("rid generated", "rid", rid)
	return rid, nil
}
```

### 5.2 다건 RID 생성

```go
func (s *RIDService) BatchGenerateRID(ctx context.Context, inputs []RIDInput) ([]string, error) {
	if len(inputs) == 0 {
		return nil, nil
	}
	kst, _ := time.LoadLocation("Asia/Seoul")
	group := make(map[prefixKey][]int)
	rids := make([]string, len(inputs))

	for i := range inputs {
		su, sc, rt, _ := normalizeAndValidateSU_SC_RT(inputs[i].ServiceUser, inputs[i].ServiceCode, inputs[i].ResourceTypeKey)
		date := inputs[i].When.In(kst).Format("20060102")
		group[prefixKey{su, sc, rt, date}] = append(group[prefixKey{su, sc, rt, date}], i)
	}

	err := s.DB.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		for key, idxs := range group {
			n := len(idxs)
			start, _, err := reserveByN(tx, key.SU, key.SC, key.RT, key.Date, n)
			if err != nil {
				return err
			}
			seq := start
			for _, i := range idxs {
				rids[i] = fmt.Sprintf("%s-%s-%s-%s-%06d", key.SU, key.SC, key.RT, key.Date, seq)
				seq++
			}
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	s.Logger.Info("rid batch generated", "count", len(inputs))
	return rids, nil
}

func reserveByN(tx *gorm.DB, su, sc, rt, yyyymmdd string, n int) (int64, int64, error) {
	const upsert = `
INSERT INTO rid_sequence_pool(service_user, service_code, resource_type, yyyymmdd, last_val)
VALUES (?, ?, ?, ?, 0)
ON DUPLICATE KEY UPDATE last_val = LAST_INSERT_ID(last_val + ?);`
	if err := tx.Exec(upsert, su, sc, rt, yyyymmdd, n).Error; err != nil {
		return 0, 0, err
	}
	var newLast int64
	if err := tx.Raw(`SELECT LAST_INSERT_ID()`).Scan(&newLast).Error; err != nil {
		return 0, 0, err
	}
	return newLast - int64(n) + 1, newLast, nil
}
```

---

## 6. 시퀀스 다이어그램

### 6.1 단건 생성

### 6.2 다건 생성

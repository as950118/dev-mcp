# MNRP-FE-5. 다국어 처리 정책

**페이지 ID**: 2107342953  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107342953/MNRP-FE-5.  
**최종 수정**: 2025-08-13T09:47:18.619Z  
**작성자**: 최두영  
**경로**: MNRP-FE-5. 다국어 처리 정책

---

---

none

---

## 1. 개요

OKESTRO CMP 모노레포 다국어 처리를 위한 공통 정책입니다. 모노레포 구조에서 일관성 있고 유지보수가 용이한 다국어 시스템을 구축하기 위한 가이드라인을 제공합니다.

### 1. 목표

- 일관된 다국어 처리 방식 확립
- 중복 키 최소화 및 재사용성 향상
- 개발자 간 협업 효율성 증대
- 유지보수성 향상

### 2. 현재 지원 언어 및 약어 표현

| **언어** | **약어** | **파일** | **비고** |
| --- | --- | --- | --- |
| 한국어 | `ko` | `ko/common.json` |  |
| 영어 | `en` | `en/common.json` | 디폴트 언어 |

### 3. 적용 우선순위

1. 사용자 설정 (`localStorage`)
2. 브라우저 언어 감지 (`navigator.language`)
3. 기본 언어 (`fallbackLocale: ‘ko’`)

---

## 2. 프로젝트 구조

### 1. 디렉토리 구조

```
libs/shared/common/src/shared/locales/
├── ko/
│   └── common.json          # 한국어
├── en/
│   └── common.json          # 영어
├── i18n.ts                  # i18n 설정
└── index.ts                
```

---

## 3. 핵심 원칙

### 1. **동기화 원칙**

> **모든 언어 파일은 동일한 키를 가져야 합니다**

- 새로운 키 추가 시 → 모든 언어 파일(`ko/common.json`, `en/common.json`)에 동시 추가
- 키 삭제 시 → 모든 언어 파일에서 동시 삭제

### 2. **중복 방지 원칙**

> **한국어 텍스트로 검색하여 중복 확인 후 공통 키 활용**

- 동일한 텍스트라도 상황별로 의미가 다르면 키 분리
- 다르게 보이지만 같은 의미라면 하나의 키 재사용

### 3. **번역키 그룹핑**

> **제품별로 키를 그룹화하여 관리**

```json
{
  "common.create": "생성", 
  "common.delete": "삭제",
  
  "cmp.template": "템플릿",    
  
  "monitroing.dashboard": "대시보드",
  "monitoring.incident": "인시던트",
  "monitoring.report": "리포트",
  
  "vsphere.vm": "가상머신",          
  "vsphere.snapshot": "스냅샷",
  "vsphere.datacenter": "데이터센터",

  "nsx.segment": "세그먼트",
  "nsx.load-balancer": "로드밸런서",
  "nsx.gateway-firewall": "게이트웨이 방화벽"
}
```

---

## 4. 키 추가 가이드라인

### 1. 단계별 프로세스

#### 1단계: 중복 검색

#### 2단계: 키 네이밍 결정

- **공통 키**: `common.*` (여러 곳에서 사용)
- **제품별 키**: `{product}.*` (특정 제품에서만 사용)

#### 3단계: 모든 언어 파일에 추가

```json
// ko/common.json
{
  "common.cancel": "취소"
}

// en/common.json
{
  "common.cancel": "Cancel"
}
```

---

## 5. 코드 컨벤션

### 1. 케밥 케이스 (Kebab Case) 사용

#### ✅ 올바른 예시

```
"common.confirm-delete": "정말 삭제하시겠습니까?"
```

#### ❌ 잘못된 예시

```
"common.confirmDelete": "정말 삭제하시겠습니까?"
```

### ⚠️ 예외 사항

> **기존 코드 마이그레이션 시에만 kebab-case 예외 허용 (점진적 수정)**

> 새로운 키 추가 시에는 **반드시** `kebab-case` 준수

---

## 6. 체크리스트

### ✅ 새로운 키 추가 시

- [ ] 한국어 텍스트로 중복 검색
- [ ] kebab-case 로 키 작성
- [ ] 모든 언어 파일에 동시 추가
- [ ] 파일 크기 일치 확인

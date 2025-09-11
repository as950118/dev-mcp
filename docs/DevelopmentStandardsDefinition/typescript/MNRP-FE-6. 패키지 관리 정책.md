# MNRP-FE-6. 패키지 관리 정책

**페이지 ID**: 2107342966  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107342966/MNRP-FE-6.  
**최종 수정**: 2025-08-13T09:47:18.721Z  
**작성자**: 최두영  
**경로**: MNRP-FE-6. 패키지 관리 정책

---

---

none

---

## 1. 개요

OKESTRO CMP 모노레포의 패키지 관리 정책과 가이드라인을 정의합니다.

---

## 2. 프로젝트 구조

### 디렉토리 구조

```
okestro-cmp-app/          
├── packages/             
│   ├── cmp/                    
│   │   └── package.json        # CMP
│   ├── inventory/               
│   │   ├── aws/                
│   │   │   └── package.json    # AWS
│   │   ├── ncp/               
│   │   │   └── package.json    # NCP
│   │   ├── vsphere/           
│   │   │   └── package.json    # vSphere 
│   │   ├── nsx/             
│   │   │   └── package.json    # NSX
│   │   └── finops/         
│   │       └── package.json    # FinOps
│   └── monitoring/         
│       ├── monitoring/        
│       │   └── package.json    # Monitoring
│       └── infra/             
│           └── package.json    # Infra
└──── package.json              # 루트 패키지 
```


---

## 3. 패키지 관리 방식

### 1. 루트 package.json (공통 의존성)

**설치 기준**:

- ✅ 여러 패키지에서 공통으로 사용하는 라이브러리
- ✅ 두 개 이상의 제품에서 사용하는 패키지
- ❌ 단일 제품에서만 사용하는 라이브러리는 개별 패키지에 설치
- ❌ 제품별 설정이나 환경 변수는 개별 패키지에 유지

```json
{
  "dependencies": {
    "vue": "3.4.27",
    "vue-router": "4.3.3",
    "pinia": "2.1.7",
    "axios": "1.8.2",
    "ant-design-vue": "4.2.6",
    "dayjs": "^1.11.13",
    "lodash": "4.17.21"
  }
}
```

**예시**: Vue, Router, 상태관리, HTTP 클라이언트, UI 라이브러리, 유틸리티 등

**설치 방법**:

```sh
pnpm add axios
```

### 2. 개별 패키지 (제품별 의존성)

**설치 기준**: 특정 제품에서만 사용하는 라이브러리

```json
{
  "dependencies": {
    "@shared-api": "workspace:*",
    "@shared-common": "workspace:*",
    "@shared-ui": "workspace:*"
  }
}
```

**설치 방법**:

```sh
pnpm add echarts --filter packages-monitoring
```

---

## 4. 의존성 종류별 설치 방법

### dependencies (프로덕션 의존성)

- **용도**: 실제 런타임에서 필요한 라이브러리
- **설치**: `pnpm add [패키지명]`
- **삭제**: `pnpm remove [패키지명]`
- **예시**: vue, axios, echarts, html-to-image

pnpm add echarts --filter packages-monitoring

### devDependencies (개발 의존성)

- **용도**: 개발/테스트/빌드 시에만 필요한 라이브러리
- **설치**: `pnpm add -D [패키지명]` 또는 `pnpm add --save-dev [패키지명]`
- **삭제**: `pnpm remove [패키지명]`
- **예시**: vitest, eslint, typescript, @vitejs/plugin-vue

```sh
pnpm add -D vitest --filter packages-monitoring
pnpm add -D @testing-library/vue --filter packages-monitoring
```

---

## 5. 내부 패키지 의존성

모노레포 내부 패키지 간 의존성은 `workspace:*` 사용

```json
{
  "dependencies": {
    "@shared-api": "workspace:*",
    "@shared-common": "workspace:*",
    "packages-cmp": "workspace:*"
  }
}
```

---

## 6. 강제 규칙

- 단일 제품 라이브러리는 반드시 `--filter` 사용❗️
- 공통 라이브러리는 반드시 루트에 설치❗️
- `--filter` 없이 개별 패키지 설치 금지❗️

---

## 7. 체크리스트

### ✅ 패키지 추가 시

- [ ] 공통 라이브러리인가? → 루트에 설치
- [ ] 제품별 라이브러리인가? → 개별 패키지에 설치 (`--filter`)
- [ ] 중복 설치를 피했는가? → 루트에 있으면 개별 패키지에 설치 금지
- [ ] 내부 의존성인가? → workspace:\* 사용

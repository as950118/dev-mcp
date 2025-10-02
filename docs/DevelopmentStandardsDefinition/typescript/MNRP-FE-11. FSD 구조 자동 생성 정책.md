# MNRP-FE-10. FSD 구조 자동 생성 정책

**페이지 ID:** MNRP-FE-10  
**스페이스:** Okestro CMP Development Standards  
**작성자:** MCP 서버  
**최종 수정:** 2025-01-23  
**경로:** MNRP-FE-10. FSD 구조 자동 생성 정책

## 개요

본 문서는 Okestro CMP 애플리케이션에서 Feature-Sliced Design(FSD) 구조의 자동 생성에 대한 표준 정책을 정의합니다. OpenAPI/Swagger 명세를 기반으로 일관된 FSD 구조와 코드를 자동 생성하여 개발 효율성을 높이고 표준화된 코드베이스를 유지하는 것이 목적입니다.

## FSD 구조 생성 원칙

### 1. 기본 생성 범위

FSD 자동 생성은 목록 조회와 상세 조회 기능만을 구현합니다.

- ✅ **List View**: 데이터 목록 표시 및 필터링
- ✅ **Detail View**: 선택된 항목의 상세 정보 표시 (사이드 패널)
- ❌ **Create/Update/Delete**: 생성, 수정, 삭제 기능은 제외

### 2. 생성 대상 구조

```
packages/{package-name}/src/
├── entities/{entity-name}/
│   ├── api/
│   │   ├── index.ts
│   │   ├── queryKeys.ts
│   │   └── useGet{Entity}Query.ts
│   ├── model/
│   │   └── use{Entity}Store.ts
│   ├── types.ts
│   └── index.ts
├── features/{entity-name}/
│   ├── ui/
│   │   ├── {Entity}List.vue
│   │   ├── {Entity}ListSidePanel.vue
│   │   └── {Entity}Detail.vue
│   └── index.ts
└── pages/{entity-name}/
    ├── ui/
    │   └── {Entity}ListPage.vue
    └── index.ts
```

## 명명 규칙

### 1. 파일 및 폴더 명명

| 항목 | 규칙 | 예시 | 설명 |
|------|------|------|------|
| 패키지 경로 | kebab-case | packages/inventory/aws | 소문자 + 하이픈 |
| 엔티티 폴더 | kebab-case | entities/route-table | 소문자 + 하이픈 |
| Vue 컴포넌트 | PascalCase.vue | RouteTableList.vue | 대문자 시작 |
| TypeScript 파일 | camelCase.ts | useRouteTableStore.ts | 소문자 시작 |
| 타입 정의 | types.ts | types.ts | 고정 이름 |

### 2. 코드 내 명명 규칙

| 요소 | 규칙 | 예시 | 설명 |
|------|------|------|------|
| 타입 이름 | PascalCase + Type | RouteTableType | 엔티티 타입 |
| API 응답 타입 | PascalCase + ApiResponse | RouteTableApiResponse | API 래퍼 타입 |
| 요청 파라미터 | Get + Entity + ReqType | GetRouteTableListReqType | 요청 타입 |
| 쿼리 훅 | useGet + Entity + Query | useGetRouteTableListQuery | React Query 훅 |
| 스토어 훅 | use + Entity + Store | useRouteTableStore | Pinia 스토어 |
| 변수명 | camelCase | selectedRouteTableId | 일반 변수 |
| 상수 | UPPER_SNAKE_CASE | ROUTE_TABLE_QUERY_KEYS | 상수 정의 |

## 코드 생성 표준

### 1. 타입 정의 (types.ts)

```typescript
// 엔티티 기본 타입
export interface RouteTableType {
  id: string;
  name: string;
  description: string;
  status: string;
  createTime: string;
  updateTime: string;
  // ... 동적 필드들
}

// API 응답 래퍼 타입
export interface RouteTableApiResponse {
  returnCode: string;
  returnMessage: string;
  timestamp: string;
  data: RouteTableType[];
  totalPage?: number;
  totalCount?: number;
  pageSize?: number;
  currentPage?: number;
}

// 요청 파라미터 타입
export interface GetRouteTableListReqType {
  page?: number;
  size?: number;
  search?: string;
  status?: string;
}
```

### 2. API 계층 (api/)

#### queryKeys.ts
```typescript
export const ROUTE_TABLE_QUERY_KEYS = {
  list: (params?: RouteTableRequest) => ['routeTable', 'list', params] as const,
  detail: (id: string) => ['routeTable', 'detail', id] as const,
} as const;
```

#### API 클라이언트 (index.ts)
```typescript
import { awsApiInstance } from '@shared-api';
import type { AxiosResponse } from 'axios';

// API 엔드포인트 상수
export const ROUTE_TABLE_API_ENDPOINTS = {
  list: '/api/inventory/aws/route-tables',
  detail: (id: string) => `/api/inventory/aws/route-tables/${id}`,
} as const;

// 목록 조회
export async function getRouteTableSelectAll(
  params: GetRouteTableListReqType
): Promise<AxiosResponse<RouteTableApiResponse>> {
  return await awsApiInstance.get('/api/inventory/aws/route-tables', {
    params,
  });
}
```

### 3. 상태 관리 (model/useEntityStore.ts)

```typescript
import { defineStore } from 'pinia';
import { ref } from 'vue';
import type { RouteTableType } from '../types';

export const useRouteTableStore = defineStore('routeTable', () => {
  const selectedRouteTableId = ref<string>('');
  const selectedRouteTable = ref<RouteTableType | null>(null);
  const isSidePanelOpen = ref(false);
  
  const openSidePanel = (id: string, routeTable?: RouteTableType) => {
    selectedRouteTableId.value = id;
    if (routeTable) {
      selectedRouteTable.value = routeTable;
    }
    isSidePanelOpen.value = true;
  };
  
  const closeSidePanel = () => {
    isSidePanelOpen.value = false;
    selectedRouteTableId.value = '';
    selectedRouteTable.value = null;
  };
  
  return {
    selectedRouteTableId,
    selectedRouteTable,
    isSidePanelOpen,
    openSidePanel,
    closeSidePanel,
  };
});
```

### 4. UI 컴포넌트 구조

#### List 컴포넌트 ({Entity}List.vue)
```vue
<template>
  <CmpListLayout>
    <template #leftPanel>
      <CmpTableFilter
        v-model="filteredRouteTableList"
        :columns="routeTableListColumns"
        :data="safeData"
      />
    </template>
    <CmpTable
      table-name="ROUTE_TABLE_LIST"
      :columns="routeTableListColumns"
      :data="safeFilteredData"
      :loading="isLoading || isFetching"
      :filter-buttons="filterButtons"
      :is-left-panel="true"
    >
      <template #bodyCell="{ column, record }">
        <!-- 목록/상세만 구현하므로 액션 버튼 제거 -->
      </template>
    </CmpTable>
  </CmpListLayout>
</template>

<script setup lang="ts">
import { useI18n } from '@shared-common';
import { computed, ref, watchEffect } from 'vue';
import { CmpListLayout, CmpTable, CmpTableFilter } from '@shared-ui';
// ... 안전한 데이터 처리 로직
</script>
```

## 안전한 코드 생성 패턴

### 1. 데이터 안전성 확보

```typescript
// 안전한 데이터 computed
const safeData = computed(() => {
  try {
    if (!rawData.value) {
      return [];
    }
    const responseData = rawData.value;
    if (Array.isArray(responseData)) {
      return responseData.filter(item => item != null);
    }
    // 추가 안전 검사들...
    return [];
  } catch (error) {
    console.error('Error processing data:', error);
    return [];
  }
});
```

### 2. 배열 메소드 안전성

```vue
<!-- 배열 작업 전 타입 검사 -->
:active-key="panels && Array.isArray(panels) ? panels.map((panel) => panel.key) : []"
```

### 3. 컴포넌트 props 검증

```typescript
// 안전한 onClick 핸들러
onClick: (record: RouteTableType) => {
  if (record && typeof record === 'object') {
    emit('selectItem', record);
  }
}
```

## API 인스턴스 매핑

### API 인스턴스 타입별 매핑

| 인스턴스 타입 | API 인스턴스명 | 용도 |
|---------------|----------------|------|
| admin | adminApiInstance | 관리자 API |
| aws | awsApiInstance | AWS 인벤토리 API |
| ncp | ncpApiInstance | NCP 인벤토리 API |
| monitoring | monitoringApiInstance | 모니터링 API |
| vmware | vmwareApiInstance | VMware API |
| notification | notificationApiInstance | 알림 API |
| cmp | cmpApiInstance | CMP 공통 API |

## 생성 과정 및 검증

### 1. 생성 과정

1. **Swagger 분석**: OpenAPI 명세에서 목록/상세 API 감지
2. **엔티티 추출**: API 경로에서 엔티티 이름 추출
3. **필드 분석**: 응답 스키마에서 실제 필드 추출
4. **코드 생성**: 표준 템플릿 기반 코드 생성
5. **파일 검증**: 생성된 파일의 유효성 검사

### 2. 품질 보증

- **타입 안전성**: TypeScript 타입 정의 완전성
- **런타임 안전성**: null/undefined 체크 및 예외 처리
- **일관성**: 모든 생성 코드의 패턴 통일
- **확장성**: 추후 기능 추가 용이성

## 사용 가이드라인

### 1. 생성 후 커스터마이징

- **필드 추가**: types.ts에서 인터페이스 확장
- **컬럼 수정**: List 컴포넌트의 columns 배열 수정
- **필터 추가**: filterButtons 배열에 필터 버튼 추가
- **스타일 변경**: 컴포넌트별 scoped 스타일 추가

### 2. 주의사항

- 생성된 코드는 기본 CRUD 중 Read만 구현
- 비즈니스 로직은 수동으로 추가 필요
- API 응답 구조 변경 시 타입 정의 업데이트 필요
- 라우트 설정은 수동으로 등록 필요

## 문서화 정책

### 1. 자동 생성되는 문서

FSD 구조 생성 시 다음 문서들이 자동으로 생성됩니다:

#### JSDoc 주석
- **파일 레벨**: 모든 파일 상단에 목적과 참조 문서 명시
- **함수 레벨**: API 함수와 복잡한 로직에 대한 설명
- **타입 레벨**: 인터페이스와 타입 정의에 대한 설명

#### README.md (패키지별)
```markdown
# {PackageName} 패키지

## 개요
이 패키지는 {Entity} 관련 기능을 제공합니다.

## 구조
- entities/: 엔티티 정의 및 상태 관리
- features/: UI 컴포넌트 및 비즈니스 로직
- pages/: 라우트 및 페이지 컴포넌트

## 사용법
[자동 생성된 사용 예시]

## API
[자동 생성된 API 문서]
```

### 2. 주석 표준

#### 파일 헤더 주석
```typescript
/**
 * {EntityName} {파일목적}
 * 
 * @description {상세 설명}
 * @reference MNRP-FE-10: FSD 구조 자동 생성 정책
 */
```

#### Vue 컴포넌트 주석
```vue
<!--
  {EntityName} {컴포넌트목적}
  
  @description {상세 설명}
  @reference MNRP-FE-10: FSD 구조 자동 생성 정책
-->
```

## 확장 및 개선 방향

### 1. 향후 개선 계획

- Create/Update/Delete 기능 템플릿 추가
- 폼 컴포넌트 자동 생성
- 유효성 검증 스키마 생성
- 테스트 코드 자동 생성
- Storybook 스토리 자동 생성
- API 문서 자동 생성

### 2. 표준 준수

이 문서의 모든 규칙은 다음 문서들과 일관성을 유지합니다:

- MNRP-FE-1: 모노레포 설계 및 가이드 문서
- MNRP-FE-2: 코드 컨벤션 관리
- MNRP-FE-4: 스타일 공통 정책
- MNRP-FE-9: 테이블 컴포넌트 사용가이드

## 결론

FSD 구조 자동 생성 정책은 개발 효율성을 높이고 일관된 코드 품질을 보장하기 위한 핵심 가이드라인입니다. 이 정책을 통해 개발자는 반복적인 보일러플레이트 코드 작성에서 벗어나 비즈니스 로직 구현에 집중할 수 있으며, 표준화된 구조로 인해 팀 간 협업과 코드 유지보수가 용이해집니다.

모든 자동 생성 코드는 이 문서의 표준을 따르며, 추후 요구사항 변화에 따라 이 문서도 함께 업데이트되어야 합니다.

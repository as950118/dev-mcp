# MNRP-FE-9. 테이블 컴포넌트 사용가이드

**페이지 ID**: 2107343037  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107343037/MNRP-FE-9.  
**최종 수정**: 2025-08-13T09:47:19.360Z  
**작성자**: 최두영  
**경로**: MNRP-FE-9. 테이블 컴포넌트 사용가이드

---

16falsenonelisttrue

# 개요

`CmpTable`은 Okestro CMP 플랫폼에서 사용하는 커스터마이징 가능한 테이블 컴포넌트입니다. [Ant Design Vue의 Table 컴포넌트](https://next.antdv.com/components/table)를 기반으로 하여 다양한 데이터 타입 표시, 필터링, 정렬, 페이지네이션 등의 기능을 제공합니다.

# CmpTable Usage

## Basic Usage

`CmpTable`은 `data`와 `columns` prop을 **필수**로 넘겨주어야 합니다.

```javascript
<template>
  <CmpTable
    :data="tableData"
    :columns="tableColumns"
  />
</template>

<script setup>
import { CmpTable } from '@shared-ui';
import type { CmpTableColumnType } from '@shared-ui';

const tableData = ref([
  { id: 1, name: '홍길동', status: 'active', createdAt: '2024-01-01' },
  { id: 2, name: '김철수', status: 'inactive', createdAt: '2024-01-02' }
]);

const tableColumns = ref<CmpTableColumnType[]>([
  { title: 'ID', dataIndex: 'id', type: 'number' },
  { title: '이름', dataIndex: 'name' },
  { title: '상태', dataIndex: 'status', type: 'status' },
  { title: '생성일', dataIndex: 'createdAt', type: 'date' }
]);
</script>
```

## Row Selection

`rowSelection`과 `selectButtons`를 사용하여 행을 선택하고, 선택한 행에 대한 작업이 가능합니다.

```javascript
<template>
  <CmpTable
    :data="productData"
    :columns="productColumns"
    :row-selection="{
        selectedRowKeys: selectedKeys,
        onChange: handleSelectionChange
      }"
    :select-buttons="[
      {
        key: 'delete'
        label: '선택 삭제',
        onClick: handleSelectDelete
      },
      {
        key: 'edit'
        label: '선택 수정',
        onClick: handleSelectEdit
      },
    ]"
  />
</template>

<script setup>
const selectedKeys = ref([]);
const handleSelectionChange = (keys) => {
  selectedKeys.value = keys;
};

const handleSelectDelete = () => {
  console.log('삭제할 항목들:', selectedKeys.value);
};

const handleSelectEdit = () => {
  console.log('카테고리 변경할 항목들:', selectedKeys.value);
};
</script>
```

## Pagination

`CmpTable`은 antd Table의 페이지네이션을 사용하지 않고, `CmpPagination`컴포넌트를 사용합니다.
`showPagination` prop으로 페이지네이션을 노출/미노출 할 수 있으며, `CmpPaginationProp`에 해당하는 값을 넘겨줄 수도 있습니다.

```javascript
<template>
  <CmpTable
    :data="productData"
    :columns="productColumns"
    :show-pagination="pagination"
  />
</template>

<script setup>
const pagination = ref(
  productData.length < 10
  ? false
  : { showControl: false }
);
</script>
```

## Filter

가시성이 있는 컬럼을 기준으로 텍스트 검색을 하여 데이터를 필터링 할 수 있습니다.
양방향 바인딩을 지원하며 기선택된 필터값을 설정할 수 있습니다.

```javascript
<template>
  <CmpTable
    :data="userData"
    :columns="userColumns"
    v-model:filters="searchFilters"
  />
</template>

<script setup>
const searchFilters = ref(['홍길동']);

const userData = ref([
  { id: 1, name: '홍길동', email: 'hong@example.com', status: 'active' },
  { id: 2, name: '김철수', email: 'kim@example.com', status: 'inactive' },
  { id: 3, name: '이영희', email: 'lee@example.com', status: 'active' }
]);

const userColumns = ref([
  { title: 'ID', dataIndex: 'id', type: 'number' },
  { title: '이름', dataIndex: 'name' },
  { title: '이메일', dataIndex: 'email' },
  { title: '상태', dataIndex: 'status', type: 'status' }
]);
</script>
```

## Filter with FilterButtons

`filterButtons` prop을 사용하여 우측 상단에 버튼을 노출할 수 있습니다.
`refresh`, `download`, `create` type의 버튼은 영역이 정해져있으며, `custom` type을 추가해 버튼을 추가할 수 있습니다.

```javascript
<template>
  <CmpTable
    :data="productData"
    :columns="productColumns"
    :filter-buttons="filterButtons"
  />
</template>

<script setup>
const filterButtons = ref<TypedFilterButton[]>([
  {
    type: 'refresh',
    key: 'refresh',
    label: '새로고침',
    onClick: () => {
      fetchData();
    },
  },
  {
    type: 'download',
    key: 'download',
    label: '목록 다운로드',
    onClick: () => downloadMsg('csv'),
  },
  {
    type: 'create',
    key: 'create',
    label: '생성',
    onClick: () => {
      alert('생성');
    },
  },
  {
    type: 'custom',
    key: 'custom1',
    label: '커스텀1',
    icon: 'star',
    onClick: () => customAction(),
  },
  {
    type: 'custom',
    key: 'custom2',
    label: '선택 삭제',
    icon: 'star',
    onClick: () => deleteAction(),
  },
]);
</script>
```

## Filter with DateFilter

특정 컬럼의 날짜 데이터를 기준으로 데이터를 필터링할 수 있습니다.

```javascript
<template>
  <CmpTable
    :data="orderData"
    :columns="orderColumns"
    :show-date-filter="dateFilter"
  />
</template>

<script setup>
const orderData = ref([
  { 
    id: 'ORD-001', 
    customer: '홍길동', 
    amount: 150000, 
    orderDate: '2024-01-15',
    status: 'completed'
  },
  { 
    id: 'ORD-002', 
    customer: '김철수', 
    amount: 89000, 
    orderDate: '2024-01-18',
    status: 'pending'
  }
]);

const orderColumns = ref([
  { title: '주문번호', dataIndex: 'id' },
  { title: '고객명', dataIndex: 'customer' },
  { title: '주문금액', dataIndex: 'amount', type: 'currency' },
  { title: '주문일', dataIndex: 'orderDate', type: 'date' },
  { title: '상태', dataIndex: 'status', type: 'status' }
]);

const dateFilter = ref({
  columnKey: 'orderDate',
  format: 'YYYY-MM-DD',
  picker: 'date'
});

</script>
```

## BodyCells

`type`, `typeOption` 속성에 [정의된 type](https://okestro.atlassian.net/wiki/spaces/OC3/pages/2107343037/MNRP-FE-9.#ColumnType-Property)을 추가하여 미리 정의된 `bodyCell`을 사용할 수 있습니다.

```javascript
<template>
  <CmpTable
    :data="mixedData"
    :columns="mixedColumns"
  />
</template>

<script setup>
const mixedData = ref([
  {
    id: 1,
    name: '서버-001',
    createdAt: '2024-01-15T10:30:00Z',
    lastUpdate: '2024-01-15',
    price: 1500000,
    status: 'running',
    tags: ['production', 'web-server', 'critical'],
  }
]);

const mixedColumns = ref([
  { title: 'ID', dataIndex: 'id', type: 'number' },
  { title: '서버명',
    dataIndex: 'name',
    type: 'link',
    typeOption: {
      accent: true,
      onClick: (record) => openLeftPanel(record.id)
    }
  },
  { title: '생성일시', dataIndex: 'createdAt', type: 'datetime' },
  { title: '마지막 업데이트', dataIndex: 'lastUpdate', type: 'date' },
  { title: '비용', dataIndex: 'price', type: 'currency' },
  { title: '상태', dataIndex: 'status', type: 'status' },
  { title: '태그', dataIndex: 'tags', type: 'tag' },
]);
</script>
```

## Validate

`schema` 속성에 `yup.ObjectSchema`를 넘겨주어 데이터 유효성 검사를 지원합니다.
해당 기능은 편집 가능한 `input`, `select` type의 셀에서 데이터 유효성 검사를 진행합니다.

```javascript
<template>
  <CmpTable
    :data="userData"
    :columns="userColumns"
    :schema="userSchema"
    @update:row="handleUserUpdate"
  />
</template>

<script setup>
import * as yup from 'yup';

const userSchema = yup.object({
  email: yup
    .string()
    .email('올바른 이메일 형식이 아닙니다')
    .required('이메일은 필수입니다'),
  age: yup
    .number()
    .min(18, '18세 이상이어야 합니다')
    .max(100, '100세 이하여야 합니다')
    .required('나이는 필수입니다')
});

const handleUserUpdate = (rowData, dataIndex, value) => {
  // 유효성 검사 통과 후 데이터 업데이트
  updateData(row.id, value);
};
</script>
```

## Read/Unread

`readKey` 속성을 사용하여 읽음/읽지 않음 형태의 테이블을 사용할 수 있습니다.

```javascript
<template>
  <CmpTable
    :data="notificationData"
    :columns="notificationColumns"
    read-key="isRead"
  />
</template>

<script setup>
const notificationData = ref([
  {
    id: 1,
    title: '시스템 점검 안내',
    message: '2024년 1월 20일 시스템 점검이 예정되어 있습니다.',
    createdAt: '2024-01-15T09:00:00Z',
    isRead: false  // 읽지 않음
  },
  {
    id: 2,
    title: '새로운 기능 업데이트',
    message: '대시보드에 새로운 차트 기능이 추가되었습니다.',
    createdAt: '2024-01-14T14:30:00Z',
    isRead: true   // 읽음
  }
]);

const notificationColumns = ref([
  { title: 'ID', dataIndex: 'id', type: 'number' },
  { title: '제목', dataIndex: 'title' },
  { title: '내용', dataIndex: 'message' },
  { title: '생성일', dataIndex: 'createdAt', type: 'datetime' }
]);
</script>
```

## TableName

`tableName`속성을 정의하여 열 고정/열 선택/열 너비 조정/열 순서 재배치 기능을 사용할 수 있습니다.
해당 동작으로 변경된 컬럼의 상태는 자동으로 저장되어 상태를 유지합니다.

`tableName`은 고유한 값으로 작성해야하며, 같은 이름의 테이블에서는 상태를 공유합니다. `libs/shared/common/src/entities/table-column/model/types.ts` 파일에 미리 작성하여 사용합니다.

```javascript
<template>
  <CmpTable
    :data="serverData"
    :columns="serverColumns"
    table-name="SERVER_MANAGEMENT_LIST"
  />
</template>
```
```
// table-column/model/types.ts

/**
 * 테이블 이름 네이밍 규칙:
 *
 * 1. 네이밍 규칙:
 *    - 대문자 + 언더스코어(_) 사용
 *    - 형식: {대분류}_{화면/기능명}_{테이블타입}
 *    - 예: CMP_SERVICE_TEMPLATE_LIST, NCP_INSTANCE_LIST
 *
 * 2. 대분류 (Domain Categories):
 *    - CMP, AWS, NCP, NSX 등
 *
 * 3. 화면/기능명:
 *    - VPC, COST_ANALYSIS, BILLING_REPORT, SERVICE_PROCESSING_STATUS 등
 *
 * 4. 테이블타입:
 *    - LIST, DETAIL, REPORT 등
 */
export const TABLE_NAMES = [
  // CMP

  // AWS

  // FINOPS

  // NCP

  // NSX

  // VSPHERE

  // MONITORING

  // SAMPLE
  'SAMPLE_LIST',
  'SAMPLE_ROW_SELECT_TABLE_LIST',
  'FILTER_BUTTON_LIST',
] as const;

```

### 컬럼 속성 자동 저장 흐름

`tableName`에서 컬럼 속성이 저장 및 초기화 동작 흐름은 아래 내용대로 진행됩니다.

- **저장**

  - 컬럼 속성은 `localStorage`에 저장되며 브라우저/탭을 닫아도 유지됩니다.
  - `tableName`속성이 있는 경우에만 열 고정/선택/너비 조정/순서 재배치 기능 사용이 가능하며, 해당 속성이 변경될 때 저장됩니다.
- **초기화**

  - cmp-app이 시작되는 시점에 `TABLE_NAMES`를 기준으로 정의가 되지 않은 이름으로 저장된 상태는 삭제 및 초기화됩니다.

    ```javascript
    const TABLE_NAMES = [
    'SAMPLE_FOO',
    'SAMPLE_BAZ'
    ]

    // localstorage에 다음과 같이 저장된경우
    // 'SAMPLE_BAR'는 TABLE_NAMES에 정의되어 있지 않기 때문에 초기화 됩니다.
    {
      "SAMPLE_FOO": [
        ...컬럼 정보
      ],
      "SAMPLE_BAR": [
        ...컬럼 정보
      ],
    }
    ```
  - `tableName`속성이 있는 `CmpTable`에 넘겨진 컬럼의 모든 `dataIndex`가 저장된 컬럼의 모든 `dataIndex`와 불일치하면 초기화됩니다.

    ```javascript
    <CmpTable
      table-name="SAMPLE_FOO"
      :columns="columns"
    />

    const columns = ref([
      {
        title: '제목',
        dataIndex: 'foo'
      },
      {
        title: '내용',
        dataIndex: 'bar'
      }
    ])
        

    // localstorage에 다음과 같이 저장된경우
    // 2번째 컬럼의 dataIndex속성이 달라졌기 때문에 초기화 됩니다.
    {
      "SAMPLE_FOO": [
        {
          title: '제목',
          dataIndex: 'foo',
        },
        {
          title: '내용',
          dataIndex: 'baz'
        }
      ],
    }
    ```
  - 우측 상단 필터 초기화 버튼을 누른 경우 초기화됩니다.

# CmpAddTable Usage

`CmpAddTable`은 생성, 수정페이지에서 사용되는 유효성 검증을 위한 테이블 폼 컴포넌트입니다.

## Basic Usage

`v-model:data`, `columns`, `schema` prop을 **필수**로 넘겨주어야 하고, `schema`로 `data`유효성 검증을 진행합니다.

```javascript
<template>
  <CmpAddTable
    v-model:data="formData"
    v-model:isValid="isFormValid"
    :columns="addTableColumns"
    :schema="validationSchema"
    @update:isValid="handleValidationChange"
  />
  
  <div style="margin-top: 16px;">
    <CmpButton 
      type="primary" 
      :disabled="!isFormValid"
      @click="handleSubmit"
    >
      저장
    </CmpButton>
    <span style="margin-left: 12px;">
      상태: {{ isFormValid ? '유효함' : '유효하지 않음' }}
    </span>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { CmpAddTable, CmpButton } from '@shared-ui';
import * as yup from 'yup';

const formData = ref([
  { name: '홍길동', age: '25', department: 'engineering' },
  { name: '김철수', age: '30', department: 'marketing' }
]);

const isFormValid = ref(false);

const addTableColumns = ref([
  {
    title: '이름',
    dataIndex: 'name',
    type: 'input'
  },
  {
    title: '나이',
    dataIndex: 'age',
    type: 'input'
  },
  {
    title: '부서',
    dataIndex: 'department',
    type: 'select',
    typeOption: {
      selectOptions: [
        { label: '개발팀', value: 'engineering' },
        { label: '마케팅팀', value: 'marketing' },
        { label: '영업팀', value: 'sales' }
      ]
    }
  },
  {
    title: '설정',
    dataIndex: 'setting',
    width: 58,
    align: 'center',
    fixed: 'right'
  }
]);

const validationSchema = yup.object().shape({
  name: yup
    .string()
    .required('이름을 입력해주세요.')
    .min(2, '이름은 최소 2자 이상이어야 합니다.')
    .max(50, '이름은 최대 50자까지 입력할 수 있습니다.'),
  age: yup
    .string()
    .required('나이를 입력해주세요.')
    .matches(/^\d+$/, '나이는 숫자만 입력 가능합니다.'),
  department: yup
    .string()
    .oneOf(['engineering', 'marketing', 'sales'], '올바른 부서를 선택해주세요.')
    .required('부서를 선택해주세요.')
});

const handleValidationChange = (valid) => {
  console.log('폼 유효성 상태 변경:', valid);
  isFormValid.value = value;
};

const handleSubmit = () => {
  if (isFormValid.value) {
    console.log('제출할 데이터:', formData.value);
    // API 호출 등 제출 로직
  }
};
</script>
```

## Manual Validate

```javascript
<template>
  <CmpAddTable
    ref="addTableRef"
    v-model:data="userData"
    v-model:isValid="isValid"
    :columns="userColumns"
    :schema="userSchema"
  />
  
  <CmpButton @click="handleManualValidation">
    수동 검증 실행
  </CmpButton>
</template>

<script setup>
const addTableRef = ref();

// 수동 검증 실행
const handleManualValidation = async () => {
  try {
    const result = await addTableRef.value?.validate();
    console.log('검증 결과:', result);
  } catch (error) {
    console.log('검증 실패:', error);
  }
};
</script>
```

# API

## CmpTable Property

`CmpTableProps`은 antd의 `TableProps`을 확장한 타입으로, 기존의 모든 속성을 그대로 사용할 수 있습니다.

| **Property** | **Type** | **default** | **description** |
| --- | --- | --- | --- |
| columns | `CmpTableColumnType[]` | - | 테이블 컬럼 정의 배열 |
| data | `Record<string, any>[]` | - | 테이블 컬럼에 매핑되어 표시할 데이터 배열 |
| tableName | `TableNames` | - | 테이블 개인화 |
| scroll | `{x: string | number | boolean, y}` | `{x: 'max-content'}` | 테이블 내 스크롤 발생 기준 |
| showFilter | `boolean` | `true` | 필터 기능 표시 여부 |
| filters(v-model) | `string[]` | - | 현재 설정된 필터 |
| selectButtons | `number` | - | 고정할 컬럼 수 |
| filterButtons | `TypedFilterButton[]` | - | 우측 상단 필터 버튼 정의 배열 |
| showDateFilter | `boolean` | `DateFilterProps` | `false` | 날짜 필터 표시 여부 또는 날짜 필터 설정 객체 |
| showPagination | `boolean` | `Omit<PaginationProps, 'total'>` | `true` | 페이지네이션 표시 여부 혹은 CmpPagination Props |
| currentPage(v-model) | `number` | `1` | 페이지네이션 현재 설정된 페이지 |
| pageSize(v-model) | `number` | `20` | 페이지네이션 페이지 사이즈 |
| schema | `yup.ObjectSchema` | - | 값이 수정되는 `Column.type`인 input, select에 유효성 검사를 위한 속성 |
| readKey | `string` | - | 읽음/읽지않음 테이블의 읽음 여부와 매핑되는 데이터의 속성값 |

## CmpTableColumn Property

`CmpTableColumnType`은 antd의 `TableColumnType`을 확장한 타입으로, 기존의 모든 속성을 그대로 사용할 수 있습니다.

| **Property** | **Type** | **default** | **description** |
| --- | --- | --- | --- |
| title | `string` | - | 컬럼 타이틀 |
| dataIndex | `string` | - | 테이블 data의 속성값과 매핑되는 값 |
| type | `ColumnType.type` | - | 미리 정의된 bodyCell의 타입 |
| typeOption | `ColumnType.typeOption` | - | 미리 정의된 bodyCell의 옵션 |
| sorter | `boolean` | `compareFn` | `(a:number, b:number) => (a - b)` | `(a:string, b:string) => a.localeCompare(b)` | 컬럼 정렬 비교 함수 |
| resizable | `boolean` | `false` | 컬럼 너비 조정 여부 |

## ColumnType Property

CmpTableColumn에 `type`, `typeOption` 속성의 값들입니다. 아래 type 추가하여 미리 정의된 `bodyCell`로 표현할 수 있습니다.

| **ColumnType.type** | **ColumnType.typeOption** | **data.value type** | **description** |
| --- | --- | --- | --- |
| date | - | `Date` | `Dayjs` | `string` | `YYYY-MM-DD` 포맷으로 노출 |
| datetime | - | `Date` | `Dayjs` | `string` | `YYYY-MM-DD HH:mm:ss` 포맷으로 노출 |
| number | - | `number` | `123,456,789`3자리마다 , 표시하여 노출 |
| currency | - | `number` | `₩123,456,789`원(₩)단위 표시하여 노출 |
| status | - | `string` | 상태값을 색상에 매핑하여 태그형식으로 노출 statusUtils.ts에서 정의된 값으로 색상 노출 |
| tag | - | `string` | `string[]` | 속성값을 태그형식으로 노출 색상은 `gray`색상으로 고정 |
| progressBar | `ProgressProps` | `string` | `number` | progressBar 형식으로 노출 typeOption은 `CmpProgressBar`의 props |
| link | {  accent: `boolean`  onClick: `(record) => void` } | `string` | `number` | link형식으로 노출 accent값에 따라 색상 변경 |
| routeLink | {  accent: `boolean`  to: (record) => [RouterLinkProps.to](https://router.vuejs.org/api/interfaces/RouterLinkProps.html#to) } | `string` | `number` | router-link형식으로 노출 accent값에 따라 색상 변경 |
| input | - | `string` | text input형식으로 노출 (값 수정) |
| select | {  selectOptions:  `{label: string; value: any}[]` | `string[]` } | `string` | dropdown형식으로 노출 (값 수정) |
| switch | - | `boolean` | switch형식으로 노출 (값 수정) |
| custom | - | `any` | CmpTable의 v-slot:bodyCell 슬롯을 사용하여 노출 |

## TypedFilterButton Property

`filterButtonsProps` 속성 입니다. 필터 우측의 버튼에 대한 정의를 할 수 있습니다.

| **Property** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| key | `string` | - | 버튼을 구분하는 고유한 키값 |
| type | `refresh` | `download` | `create` | `custom` | - | 버튼의 타입으로 refresh, download, create 버튼은 미리 영역이 잡혀 있음 |
| label | `string` | - | 버튼 표시 텍스트 |
| icon | `string` | - | 버튼 prefix 아이콘 |
| onClick | `() => void` | - | 클릭 핸들러 |
| visible | `boolean` | - | 렌더링 여부 |
| disabled | `boolean` | - | 비활성화 여부 |

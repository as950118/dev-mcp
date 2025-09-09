# MNRP-FE-2. 코드 컨벤션 관리

**페이지 ID**: 2107342882  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107342882/MNRP-FE-2.  
**최종 수정**: 2025-08-13T09:47:17.873Z  
**작성자**: 최두영  
**경로**: MNRP-FE-2. 코드 컨벤션 관리

---

none

# 폴더 구조 및 명명 규칙

프로젝트의 폴더 구조와 명명 규칙은 일관된 패턴을 따르며, 이를 통해 코드의 가독성과 유지보수성을 높이고 있습니다. 다음은 프로젝트의 주요 폴더 구조와 그에 적용된 명명 규칙입니다:

### 1. 루트 폴더 구조

```
okestro-cmp-app/
├── packages/            # 모노레포 패키지 디렉토리 (kebab-case)
│   ├── cmp/            # 주요 프론트엔드 패키지 (kebab-case)
│   ├── inventory/      # 인벤토리 관리 패키지 (kebab-case)
│   ├── monitoring/     # 모니터링 관리 패키지 (kebab-case)
│   └── shared/         # 공통 코드 패키지 (kebab-case)
├── node_modules/      # 의존성 폴더
├── .husky/            # Git 훅 설정 폴더
├── dist/              # 빌드 결과물 저장 디렉토리
├── .github/           # GitHub 워크플로우 관련 파일
├── .nx/               # Nx 관련 파일
├── package.json       # 프로젝트 의존성 정의
├── pnpm-lock.yaml    # pnpm 잠금 파일
├── .nvmrc            # Node.js 버전 지정
├── .eslintrc.json    # ESLint 구성
├── .prettierrc       # Prettier 구성
├── tsconfig.json     # TypeScript 설정
├── nx.json           # Nx 구성
└── Dockerfile        # Docker 빌드 설정
```

### 2. cmp 패키지 내부 구조

```
packages/cmp/
├── src/                    # 소스 코드 디렉토리
│   ├── app/                # 앱 규정 파일 (kebab-case)
│   ├── assets/             # 정적 자산 파일 (kebab-case)
│   ├── components/         # 공통 컴포넌트 (kebab-case 디렉토리, PascalCase 파일명)
│   │   ├── ui/              # UI 컴포넌트
│   │   │   ├── button/       # 버튼 관련 컴포넌트 (kebab-case)
│   │   │   │   └── Button.vue   # 컴포넌트 파일 (PascalCase)
│   │   │   ├── card/         # 카드 관련 컴포넌트 (kebab-case)
│   │   │   └── form/         # 폼 관련 컴포넌트 (kebab-case)
│   │   └── layout/         # 레이아웃 컴포넌트 (kebab-case)
```
```
│   ├── pages/              # 페이지 컴포넌트 (kebab-case 디렉토리, PascalCase 파일명)
│   │   ├── service-template/ # 특정 페이지 도메인 (kebab-case)
│   │   │   ├── api/          # API 통신 관련 코드 (kebab-case)
│   │   │   ├── model/        # 데이터 모델 정의 (kebab-case)
│   │   │   ├── store/        # 상태 관리 코드 (kebab-case)
│   │   │   ├── ui/           # 페이지별 UI 컴포넌트 (kebab-case 디렉토리)
│   │   │   │   └── ServiceTemplateListPage.vue  # 페이지 컴포넌트 (PascalCase)
│   │   │   └── lib/          # 해당 페이지 관련 유틸리티 함수 (kebab-case)
│   │   ├── dashboard/       # 다른 페이지 도메인 예시 (kebab-case)
│   │   └── settings/        # 다른 페이지 도메인 예시 (kebab-case)
```
```
│   ├── shared/             # 공유 코드 (kebab-case)
│   │   ├── api/             # API 클라이언트 코드 (kebab-case)
│   │   ├── config/          # 구성 파일 (kebab-case)
│   │   ├── constants/       # 상수 정의 (kebab-case)
│   │   ├── hooks/           # Vue 컴포지션 훅 (kebab-case, camelCase 파일명)
│   │   ├── i18n/            # 다국어 문자열 (kebab-case)
│   │   ├── lib/             # 유틸리티 함수 (kebab-case)
│   │   ├── router/          # Vue 라우터 설정 (kebab-case)
│   │   └── types/           # TypeScript 타입 정의 (kebab-case)
```
```
│   ├── App.vue             # 루트 Vue 컴포넌트 (PascalCase)
│   ├── main.ts             # 엔트리 파일 (camelCase)
│   └── vite-env.d.ts       # Vite 타입 정의 (kebab-case)
├── public/                # 정적 파일 (kebab-case)
├── tests/                 # 테스트 코드 (kebab-case)
├── .storybook/            # Storybook 구성 (kebab-case)
├── dist/                  # 빌드 결과물 (kebab-case)
├── package.json           # 패키지 정의
├── tsconfig.json          # TypeScript 설정
├── vite.config.ts         # Vite 설정 (kebab-case)
└── index.html              # 엔트리 HTML 파일
```


### 3. 명명 규칙 요약

프로젝트 전반에 걸쳐 일관된 명명 규칙을 적용하고 있으며, 이를 통해 코드의 가독성과 유지보수성을 높이고 있습니다.

- 디렉토리 이름: `kebab-case` (소문자 + 하이픈) - 예: service-template, ui-components
- 컴포넌트 파일 이름: `PascalCase.vue` (대문자로 시작, 단어 구분은 대문자) - 예: Button.vue, ServiceTemplateListPage.vue
- TypeScript/JavaScript 파일: `camelCase.ts/js` (소문자로 시작, 단어 구분은 대문자) - 예: useAuth.ts, apiClient.js
- 설정 파일: `kebab-case 또는 dot notation` - 예: vite.config.ts, .eslintrc.json
- 변수/함수명: `camelCase` (소문자로 시작, 단어 구분은 대문자) - 예: userData, getServiceList, isPanelOpen
- 클래스/인터페이스/타입: `PascalCase` (대문자로 시작, 단어 구분은 대문자) - 예: ServiceTemplate, UserProfile, IDataProvider
- 상수: `UPPER_SNAKE_CASE` (모두 대문자, 단어 구분은 언더스코어) - 예: MAX\_RETRY\_COUNT, API\_BASE\_URL

#### 상수

| 상황 | 예시 | 스타일 | 설명 |
| --- | --- | --- | --- |
| 단일 고정 상수 | `MAX_RETRY`, `DEFAULT_LANGUAGE` | `SCREAMING_SNAKE_CASE` | 변하지 않는 원시값 |
| 상수 객체 이름 | `userRoles`, `HttpStatusCode` | `camelCase` or `PascalCase` | 그룹 상수 또는 맵 |
| 객체 속성 | `ADMIN`, `GUEST`, `NOT_FOUND` | `SCREAMING_SNAKE_CASE` | enum처럼 쓰이기 위함 |
| Enum 타입 | `UserStatus` → `ACTIVE` | PascalCase + UPPER\_SNAKE | 공식 Enum 객체 형태 |

```javascript
// ✅ 단일 상수
export const DEFAULT_PAGE_SIZE = 20;

// ✅ enum-like 상수 객체
export const userRoles = {
  ADMIN: 'admin',
  USER: 'user',
  GUEST: 'guest',
} as const;

export type UserRole = (typeof userRoles)[keyof typeof userRoles];

// ✅ enum
export enum HttpMethod {
  GET = 'GET',
  POST = 'POST',
}
```

#### 함수/변수 (camelCase)

```javascript
// 모든 함수는 화살표 함수 (호이스팅 되지 않음, 아래 선언하면 위에서 사용 불가)
const openModal = () => {}

function userHook () {}

사실 store나 hook은 보통 최상단에서 선언해서 사용하기 때문에 둘다 화살표 함수로 해도 되긴함.
```

추가로, axios endpoint 및 useQuery, useMutation 관련 함수 명명 규칙

```javascript
axios endpoint
httpMethod + 함수명 + selectOne/selectAll

user

// 유저정보
get + User + SelectOne = getUserSelectOne // axios endpoint
use + get + User + SelctOne + Query = userGetUserSelectOneQuery // tanstack query func name
// 기타 타입들은 Xxxx +Type

// 유저리스트
get + User + SelectAll = getUserSelectAll
// 유저 생성
post + User = postUser
use ****+ post + User + Mutation // tanstack mutation func name
// 유저 수정
put + User = putUser
put ****+ post + User + Mutation // tanstack mutation func name
// 유저 삭제
delete + User = deleteUser
delete + post + User + Mutation // tanstack mutation func name

// 유저 스토어 함수
userStore.ts 파일에
userUserStore라는 함수로 만듦
```

#### 타입/클래스 (PascalCase)

`UserInfoType`, `LoginRequestDto` 구조나 설계를 나타냄

클래스는 최대한 지양함.

파일 명명 규칙

```javascript
유저라는 도메인에 한세트로 만들때
UserList.vue, UserDetail.vue, UserModalContent.vue etc..

**use** + User.ts = userUser.ts // 유저 훅(컴포저블 api)
user + Store.ts = userStore.ts // Pinia 스토어
user + **types**.ts = userTypes.ts // 유저 도메인 타입 (여러개 일 경우)
types.ts // 도메인 내 단독 파일일 경우
```

| 항목 | 규칙 | 예시 | 설명 |
| --- | --- | --- | --- |
| 📁 폴더명 | `kebab-case` (소문자 + 하이픈) | `user-profile`, `todo-list` | URL과 path 구조에 일관성 있음 |
| 📄 파일명 | `PascalCase`, `camelCase` | `UserCard.vue`, `authTypes.ts` | 위 참고 |
| 🧩 타입 정의 파일 | `*Types.ts` | `userTypes.ts`, `gnbTypes.ts`, `types.ts` (단독파일) | 타입만 담긴 파일 |
| 🧠 상태 파일 | `*Store.ts` | `authStore.ts` | Pinia, Zustand, Redux 등 상태 관리용 |
| 🎯 훅 파일 | `use*.ts` | `useUser.ts`, `useGnbModal.ts` | 리액트/뷰 훅 관습 그대로 |
| 🛠️ 유틸 | `*Utils.ts`, `*Helpers.ts` | `dateUtils.ts`, `utils.ts` (단독파일) `urlHelpers.ts` | 기능 단위로 구분된 유틸 |
|  | `*.api.ts` | `userApi.ts`, `projectApi.ts`, `api.ts` (단독파일) | axios 등 api 호출 로직 |

템플릿 영역에서 컴포넌트 가져와서 사용하는걸 제외하고는 모두 케밥케이스(kebab-case)

```javascript
<template>
    <a-input />
    <AuthModal />
</template>
import { AuthModal} from './modal' // modal 안에 {default AuthModal} 로 export 되어있음
import AuthModal from './modal/AuthModal.vue' // 직접 import 할 경우
```

### 4. 폴더 구조 패턴 및 원칙

Okestro CMP 프로젝트의 폴더 구조는 다음과 같은 주요 원칙을 따르고 있습니다:

- **특징 기반 구조(Feature Slice Design):** 프로젝트는 기능/도메인별로 폴더가 구성되어 있으며, 각 폴더에는 해당 기능과 관련된 모든 코드(API, 상태 관리, UI 등)가 포함되어 있습니다.
- **계층화된 구조:** 코드는 영역(pages, components, shared 등)별로 구조화되어 있으며, 각 영역은 구체적인 기능으로 세부화됩니다. 이러한 계층적 구조는 코드의 관리와 확장성을 용이하게 합니다.
- **카테고리별 구분:** 파일들은 역할과 기능에 따라 ui/, api/, model/, store/ 등의 하위 디렉토리로 구분되어 있어 관련 코드를 쪽에서 쪽을 찾기 용이합니다.
- **모듈화된 구조:** 각 컴포넌트와 기능은 모듈화되어 있어, 필요한 곳에서 가져다 사용하기 용이합니다. 특히 공통 컴포넌트는 components/ 디렉토리에 모아둡니다.
- **상대 경로 사용:** 같은 기능 도메인 내에서는 상대 경로('./'로 시작)를 사용하여 파일을 가져오고, 다른 도메인의 기능을 가져올 때는 절대 경로나 얼라이어스(@)를 사용합니다.

### 5. 이러한 폴더 구조와 명명 규칙이 주는 이점

위에서 설명한 폴더 구조와 명명 규칙은 프로젝트 개발에 다음과 같은 이점을 제공합니다:

- **코드 가독성 향상:** 일관된 명명 규칙은 코드를 읽을 때 각 파일의 역할과 업무를 빠르게 파악할 수 있게 해줍니다. 예를 들어, PascalCase.vue 파일은 Vue 컴포넌트임을 즉시 알 수 있습니다.
- **유지보수성 증대:** 일관된 구조는 새로운 개발자가 코드베이스를 빠르게 이해하고 프로젝트에 기여할 수 있도록 합니다. 새 기능을 추가할 때도 기존 패턴을 따르기 쉽습니다.
- **파일 탐색 용이성:** 특징 기반 구조를 통해 필요한 코드를 어디서 찾아야 하는지 즉시 알 수 있습니다. 예를 들어, 서비스 템플릿 API를 수정해야 한다면 'pages/service-template/api/' 디렉토리로 이동하면 됩니다.
- **팀 협업 효율화:** 모든 팀원이 같은 규칙을 따르기 때문에 코드 리뷰와 협업이 원활해집니다. 새 팀원도 이러한 규칙을 빠르게 익혀 적응할 수 있습니다.
- **확장성 및 크기 확장 용이:** 프로젝트 규모가 확장되어도 동일한 구조와 규칙을 적용할 수 있어 일관된 활용이 가능합니다. 새로운 패키지나 기능을 추가할 때도 기존 구조에 따라 쉽게 통합할 수 있습니다.

### 6. 결론 및 바람직한 실천사항

Okestro CMP 프로젝트의 폴더 구조와 명명 규칙은 프로젝트의 확장성, 유지보수성 및 팀 협업을 위해 중요한 역할을 합니다. 이러한 규칙을 지속적으로 유지하기 위해 다음과 같은 실천사항을 권장합니다:

- **코드 리뷰 과정에서 규칙 준수 확인:** 팀 멤버들이 PR(풀 리퀀스트)를 리뷰할 때 폴더 구조와 명명 규칙 준수를 확인하는 과정을 포함하도록 합니다.
- **ESLint 및 Prettier 규칙 구성:** 명명 규칙을 자동으로 검사하고 준수할 수 있도록 ESLint 및 Prettier 규칙을 구성합니다. 이를 통해 명명 규칙이 자동으로 적용되고 일관성이 유지됩니다.
- **문서 유지 관리:** 프로젝트 구조와 명명 규칙이 변경되면 이 문서도 함께 업데이트하여 항상 최신상태를 유지하도록 합니다. 문서의 설명과 실제 코드 구조가 일치하지 않으면 혼란이 발생할 수 있습니다.
- **신규 팀원 교육:** 새로운 팀원이 프로젝트에 합류할 때 이 문서를 첫 번째 강의 자료로 활용하여 프로젝트 구조와 명명 규칙에 대해 이해할 수 있도록 합니다.

이러한 폴더 구조와 명명 규칙은 Okestro CMP 프로젝트의 기반을 형성하며, 프로젝트의 크기와 복잡성이 증가함에 따라 필수적인 가이드라인이 됩니다. 프로젝트 구조와 명명 규칙을 지치는 것은 코드의 품질과 팀 협업에 크게 기여하며, 이러한 표준화를 통해 개발 프로세스를 효율적으로 진행할 수 있습니다.

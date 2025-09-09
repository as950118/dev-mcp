# MNRP-FE-1. 모노레포 설계 및 가이드 문서

**페이지 ID**: 2107342863  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107342863/MNRP-FE-1.  
**최종 수정**: 2025-08-13T09:47:17.742Z  
**작성자**: 최두영  
**경로**: MNRP-FE-1. 모노레포 설계 및 가이드 문서

---

none

## 개요

본 문서는 Okestro CMP 애플리케이션의 모노레포 아키텍처에 대한 설계 문서입니다. 이 문서에서는 모노레포의 구조, 사용된 도구, 관리 전략 및 패키지 간 의존성에 대해 설명합니다.

**참고**: 본 모노레포는 [Nx](https://nx.dev/) 기반으로 구성되었습니다.

## 모노레포 구조

Okestro CMP 애플리케이션은 NX와 pnpm을 활용한 모노레포 구조로 설계되어 있습니다. 이를 통해 코드 재사용성을 높이고, 일관된 개발 환경을 제공하며, 효율적인 빌드 및 테스트 프로세스를 구현합니다.

### 폴더 구조

```
okestro-cmp-app/
├── apps/                    # 최종 애플리케이션
│   └── okestro-cmp/         # CMP 메인 애플리케이션
├── libs/                    # 공유 라이브러리
│   └── shared/              # 공유 코드
│       ├── api/             # API 관련 코드
│       ├── common/          # 공통 유틸리티 및 기능
│       ├── style/           # 전역 스타일 정의
│       └── ui/              # 공유 UI 컴포넌트 및 스토리북
├── packages/                # 기능별 패키지
│   ├── cmp/                 # CMP 관련 기능
│   ├── inventory/           # 인벤토리 관련 기능
│   ├── monitoring/          # 모니터링 관련 기능
│   └── sample/              # 추가 패키지를 위한 샘플 코드
├── tools/                   # 로컬 토큰 세팅 스크립트
└── .husky/                  # Git 훅 설정

```

## 기술 스택

### 모노레포 도구

- **NX**: 모노레포 관리 및 빌드 도구
- **pnpm**: 패키지 관리자
- **Husky**: Git 훅 관리

### 프레임워크 및 라이브러리

- **Vue 3**: 프론트엔드 프레임워크
- **Pinia**: 상태 관리 라이브러리
- **Vue Router**: 라우팅 라이브러리
- **Vue I18n**: 다국어 지원
- **Ant Design Vue**: UI 컴포넌트 라이브러리
- **Storybook**: UI 컴포넌트 문서화 및 테스트

### 빌드 및 개발 도구

- **Vite**: 빌드 및 개발 서버
- **TypeScript**: 정적 타입 지원
- **ESLint**: 코드 품질 관리
- **Stylelint**: CSS 품질 관리
- **Prettier**: 코드 포맷팅

## 아키텍처 설계 원칙

### Feature-Sliced Design (FSD)

애플리케이션 영역에서는 Feature-Sliced Design(FSD) 아키텍처를 채택하고 있습니다. FSD는 다음과 같은 계층으로 코드를 구조화합니다:

1. **app**: 애플리케이션 설정, 프로바이더, 글로벌 스타일
2. **pages**: 라우트와 관련된 페이지 컴포넌트
3. **widgets**: 비즈니스 요구사항을 충족하는 독립적인 블록
4. **features**: 사용자 액션과 관련된 기능 단위
5. **entities**: 비즈니스 엔티티
6. **shared**: 공유 유틸리티, UI, 타입 등

### 패키지 간 의존성 원칙

1. **수직적 의존성**: 상위 레이어는 하위 레이어에 의존할 수 있지만, 하위 레이어는 상위 레이어에 의존할 수 없음
2. **수평적 독립성**: 동일 레이어의 슬라이스는 서로 독립적이어야 함 (Feature 안에 a기능을 b기능에서 사용할 수 없음)
3. **공유 코드 추상화**: 여러 패키지에서 사용되는 코드는 shared 디렉토리로 추출

## 패키지 구성

### apps

메인 애플리케이션을 포함하며, 최종 사용자에게 제공되는 제품입니다.

- **okestro-cmp**: 메인 CMP 애플리케이션

### libs/shared

여러 애플리케이션과 패키지에서 공유하는 코드를 포함합니다.

- **api**: axios 설정, 공통으로 사용할 api 훅
- **common**: 공통 유틸리티, 훅, 헬퍼 함수
- **style**: 글로벌 스타일, 테마
- **ui**: 재사용 가능한 UI 컴포넌트 (디자인 시스템)

### packages

기능별로 분리된 패키지입니다.

- **cmp**: 클라우드 관리 플랫폼 관련 기능
- **inventory**: 리소스 인벤토리 관리 기능
- **monitoring**: 시스템 모니터링 기능
- **sample**: 예시 코드 및 템플릿

## 의존성 관리

### 공유 라이브러리 의존성

```
apps/okestro-cmp
  ├── packages/cmp
  ├── packages/inventory
  ├── packages/monitoring
  └── libs/shared
      ├── api
      ├── common
      ├── style
      └── ui
```

### 버전 관리

- **pnpm**: 워크스페이스 기능을 통해 패키지 간 로컬 의존성 관리
- **package.json**: 루트 및 각 패키지별 의존성 정의
- **pnpm-workspace.yaml**: 워크스페이스 구성 정의

## 빌드 및 개발 프로세스

### 개발 워크플로우

1. `pnpm install -w`: 모든 패키지의 의존성 설치 (packages 개별 app이 없기 때문에 최상단 패키지에서 모두 관리)
2. `pnpm local {#appName}`: 개발 서버 실행 (ex) pnpm local okestro-cmp)
3. `pnpm run lint`: 코드 품질 검사 (IDE에서 자동으로 됨)
4. `pnpm run build`: 프로덕션 빌드
5. `pnpx preview {#appName}`: 프로덕션 으로 개발 서버 실행 (ex) pnpx preview okestro-cmp
6. `pnpm run storybook`: UI 컴포넌트 문서화 도구 실행

### NX 캐시 및 영향 분석

- `nx affected`: 변경된 코드에 영향을 받는 패키지 식별
- 캐싱 메커니즘을 통한 빌드 및 테스트 속도 최적화

### CI/CD 통합

- Bitbucket Pipelines을 통한 CI/CD 파이프라인
- 빌드, 테스트, 린트 자동화
- Docker 이미지 생성 및 배포

## 개발 환경 구성

### 사전 요구사항

프로젝트 개발을 시작하기 위한 필수 도구 및 환경 설정:

- **Node.js**: 버전 20.19.0

  # NVM(Node Version Manager)을 사용한 설치 권장
```sh
# NVM(Node Version Manager)을 사용한 설치 권장
nvm install 20.19.0
nvm use 20.19.0
```

- **pnpm**: 버전 10.4.1 이상

  ```sh
  # 글로벌 설치
  npm install -g pnpm@10.4.1

  # 또는 curl을 이용한 설치
  PNPM_VERSION=10.4.1 curl -fsSL https://get.pnpm.io/install.sh | sh -

  # 최초 설치 시 사용자 쉘 환경에 맞게 설정
  pnpm setup
  source ~/.zshrc  # 또는 해당하는 쉘 설정 파일
  ```

- **Nx CLI**: 버전 21.2.1
  ```sh
  pnpm add --global nx@21.2.1
  ```

### 프로젝트 설치 및 실행

#### 프로젝트 클론 및 의존성 설치

```sh
# 리포지토리 클론
git clone git@bitbucket.org:okestrolab/okestro-cmp-app.git

# 프로젝트 디렉토리로 이동
cd okestro-cmp-app

# 올바른 Node.js 버전 사용 확인
nvm use

# 의존성 설치
pnpm install
```

#### 개발 서버 실행

```sh
# 일반 개발 서버 실행
pnpx nx serve okestro-cmp

# 또는 로그인 토큰 정보를 자동으로 가져와서 서버 실행
pnpm local okestro-cmp
```

#### 스토리북 실행
```
pnpm run storybook
```

### IDE 환경 설정

효율적인 개발을 위한 IDE 플러그인 및 설정:

- **Nx Console IDE 플러그인**: GUI를 통한 모노레포 관리

  - [IntelliJ 플러그인](https://plugins.jetbrains.com/plugin/21060-nx-console)
  - [VSCode 확장](https://marketplace.visualstudio.com/items?itemName=nrwl.angular-console)
- **권장 VSCode 확장 프로그램**:

  - ESLint: 코드 품질 검사
  - Prettier: 코드 포맷팅
  - Volar: Vue 3 지원
  - SCSS IntelliSense: SCSS 자동 완성

## 코드 컨벤션

Okestro CMP 모노레포 프로젝트는 일관된 코드 스타일과 품질을 유지하기 위해 다양한 코드 컨벤션을 적용하고 있습니다.

### JavaScript/TypeScript 코드 컨벤션

#### Prettier 설정

코드 포맷팅을 위한 Prettier 설정:

```json
{
  "singleQuote": true,      // 홑따옴표 사용
  "trailingComma": "es5",   // es5 문법에만 쉼표 붙임
  "tabWidth": 2,            // 들여쓰기 2칸
  "semi": true,             // 코드 마지막에 세미콜론 사용
  "useTabs": false,         // 스페이스를 사용하여 들여쓰기
  "printWidth": 80,         // 한 줄에 80칸까지만 사용
  "htmlWhitespaceSensitivity": "ignore",  // HTML 요소의 공백 무시
  "vueIndentScriptAndStyle": false        // Vue 파일의 script와 style 태그 내용 들여쓰기 안함
}
```

#### ESLint 규칙

주요 ESLint 규칙:

- TypeScript 관련 규칙

  - 사용하지 않는 변수는 경고 처리(`@typescript-eslint/no-unused-vars`: 'warn')
  - 배열 타입은 단축 표현 허용(`@typescript-eslint/array-type`: 'off')
  - `any` 타입 사용 허용(`@typescript-eslint/no-explicit-any`: 'off')
- 명명 규칙

  - camelCase 네이밍 컨벤션 사용(상수는 대문자 허용)
- Vue 컴포넌트 이름은 PascalCase 사용 (예: `GnbNotificationPopover.vue`)
- Vue 템플릿 내 속성은 kebab-case 사용 (예: `<div my-attribute>`)

### CSS/SCSS 컨벤션

#### Stylelint 설정

SCSS 코드 스타일링을 위한 주요 규칙:

- 클래스명 패턴: 명시적 제한 없음(`selector-class-pattern`: null)
- SCSS 변수 패턴: camelCase 또는 kebab-case 허용
- 중첩 규칙 앞에는 빈 줄 추가
- CSS 속성 순서는 Recess Order 방식 준수 (position, display, box-model 순)
- 중첩 구조 사용 시 적절한 들여쓰기 유지

### 파일 및 폴더 명명 규칙

프로젝트의 일관성을 유지하기 위한 파일 및 폴더 명명 규칙:

#### 폴더 명명 규칙

- **폴더명**: kebab-case 사용

  - 예: `cmp-modal`, `service-template`, `shared-ui`
- **FSD 계층 폴더**: 단수형 소문자 사용

  - 예: `features`, `entities`, `shared`

#### 파일 명명 규칙

- **Vue 컴포넌트 파일**: PascalCase 사용 (Vue.js 공식 스타일 가이드 준수)

  - 예: `CmpModal.vue`, `ServiceCard.vue`
- **TypeScript/JavaScript 유틸리티, 훅, 스토어**: camelCase 사용

  - 예: `useUpdateModal.ts`, `userStore.ts`, `formatHelper.ts`
- **타입 정의 파일**: camelCase 사용

  - 예: `types.ts`, `models.ts`
- **스토리북 파일**: 컴포넌트 이름과 동일한 PascalCase에 `.stories.ts` 추가

  - 예: `CmpModal.stories.ts`
- **스타일 파일**: kebab-case 사용

  - 예: `cmp-modal.scss`, `global-styles.css`

#### 인덱스 파일

- 모든 폴더에는 가능한 `index.ts` 파일을 포함하여 외부에서 접근할 수 있는 API를 명확히 정의

### 컴포넌트 구조 컨벤션

#### Vue 컴포넌트 작성 규칙

- 단일 파일 컴포넌트(SFC) 사용
- 스크립트에서 컴파일러 매크로 import 하지 않기 (defineProps, defineEmits 등)
- 컴포넌트 파일명은 PascalCase 사용
- 템플릿, 스크립트, 스타일 순으로 작성
- 스타일은 scoped 속성 사용 권장

```javascript
<template>
  <div class="component-name">
    <!-- 템플릿 내용 -->
  </div>
</template>

<script setup lang="ts">
// 스크립트 내용
</script>

<style lang="scss" scoped>
// 스타일 내용
</style>
```

### Git 커밋 규칙

- 변경사항을 정확히 설명하는 명확한 커밋 메시지 작성
- 기능 단위로 작은 커밋 유지
- 작업 전 최신 코드 pull 필수
- Git 훅을 통해 커밋 전 린트 검사 자동화

## 모범 사례 및 가이드라인

### 코드 구성 가이드라인

- Vue 컴포넌트 이름은 Pascal Case 사용 (예: `GnbNotificationPopover.vue`)
- Feature-Sliced Design 원칙에 따라 코드 구성
- TypeScript 타입 정의 철저히 관리

### 의존성 관리 가이드라인

- 패키지 간 순환 의존성 방지
- 필요한 최소한의 의존성만 포함
- 외부 라이브러리 의존성은 가능한 shared 패키지에서 관리

### 테스트 가이드라인

- 컴포넌트 테스트: Storybook
- 단위 테스트: Vitest (미구성)

## 확장 및 미래 계획

### 마이크로 프론트엔드 통합

- 모듈 페더레이션을 통한 마이크로 프론트엔드 아키텍처 구현
- CMP 개발실 외 사업팀에서는 모듈 페더레이션을 통해 추가 기능 구현

### 성능 최적화

- 트리 셰이킹 및 코드 스플리팅 최적화
- 빌드 및 배포 프로세스 개선

## 결론

Okestro CMP 모노레포 아키텍처는 코드 재사용성, 개발 효율성, 일관된 코드 품질을 위해 설계되었습니다. NX와 pnpm을 활용한 현대적인 모노레포 접근 방식은 복잡한 엔터프라이즈 애플리케이션 개발에 적합하며, Feature-Sliced Design 패턴을 통해 확장 가능하고 유지보수하기 쉬운 코드베이스를 구축할 수 있습니다.

이 설계 문서는 개발팀이 모노레포 구조를 이해하고, 모범 사례를 따르며, 효율적으로 협업할 수 있도록 가이드라인을 제공합니다.

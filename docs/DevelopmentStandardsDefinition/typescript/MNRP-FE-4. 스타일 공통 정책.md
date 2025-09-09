# MNRP-FE-4. 스타일 공통 정책

**페이지 ID**: 2107342940  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107342940/MNRP-FE-4.  
**최종 수정**: 2025-08-13T09:47:18.512Z  
**작성자**: 최두영  
**경로**: MNRP-FE-4. 스타일 공통 정책

---

none

## **모노레포의 ui, style 위치**

```
apps/
└── okestro-cmp-app-admin/   # 앱
libs/
  └── shared/
      ├── style/             # 공통 SCSS
      └── ui/                # 공통 컴포넌트 + Storybook + 컴포넌트 전용 스타일
packages/                    # 서비스별 패키지
  ├── cmp/
  ├── inventory/
  └── monitoring/        
```

- **공통 스타일**은 libs/shared/style에서 관리합니다.
- **컴포넌트별 스타일**은 libs/shared/ui 내에서 관리하며 Storybook 문서와 함께 구성됩니다.
- **서비스별 스타일**은 각 패키지 내에서 작성할 수 있으나, **유지보수 및 일관성 측면에서 권장하지 않습니다.**

## **컴포넌트 구성 (with Storybook)**

```
cmp-button/
  ├── cmp-button.scss
  ├── CmpButon.stories.ts
  └── CmpButton.vue
```
```javascript
<template>
  <button class="cmp-button">Click me</button>
</template>

<style lang="scss">
@use './cmp-button.scss';
</style>
```

- 모든 컴포넌트는 다음 3개 파일로 구성됩니다.

  - .vue: Vue 컴포넌트
  - .stories.ts: Storybook 구성
  - .scss: 컴포넌트 전용 스타일
- **스타일은 @use 방식으로 연결하며, scoped 또는 module은 사용하지 않습니다.**

## **스타일 작성 규칙 (SCSS, CSS)**

1. 컴포넌트는 위치나 구조에 관계없이 **독립적으로 비주얼 구현이 가능**해야 합니다.
2. 가능한 한 **부모 요소의 스타일에 의존하지 않도록** 작성합니다.
3. **태그 선택자 사용은 지양**합니다.
4. SCSS 변수는 \*\*카멜 케이스(camelCase)\*\*로 작성합니다.
5. abstracts의 variables, mixins를 적극 활용합니다.
6. **Nesting 시 부모 요소를 명시**합니다.

   예: > .selector ❌ → & > .selector ✅
7. transition 기본값은 다음을 따릅니다:

   - duration: 0.3s
   - easing: ease-in-out

## 클래스 작성 규칙

#### 클래스 명명

1. 기본적으로 **Ant Design Vue의 클래스명**을 그대로 사용합니다.
2. 커스텀 클래스는 \*\*케밥 케이스(kebab-case)\*\*로 작성합니다.
3. 의미가 불분명한 축약은 지양합니다.
   예: tit ❌ → title ✅ *(헬퍼 클래스 제외)*
4. 레이아웃 관련 컴포넌트는 **컴포넌트명과 클래스명을 동일하게** 합니다.
   예: header, footer, gnb, lnb

#### 클래스 선언 순서

```javascript
<a-alert class="cmp-alert status-success pd-0" />
```

1. 컴포넌트 구분 클래스
2. 상태 클래스
3. 헬퍼 클래스

#### 클래스 계층 정의 (상황에 따라 변동/생략 가능)

```javascript
<div class="container">
  <div class="blah-wrap">
    <div class="blah-list">
      <div class="blah-list-head">
        {{ construct.header }}
      </div>
      <div class="blah-list-body">
        <div class="blah-list-item mb-4">
          {{ item.name }}
        </div>
      </div>
    </div>
  </div>
</div>
```

1. container
2. contents
3. wrap
4. list / group
5. head / body
6. box / item
7. 상태

#### 헬퍼 클래스명

1. 고유 속성 접두어는 한 글자로 작성합니다.
   예: d-none, mt-12, pb-12, g-12, w-per-100, w-min-per-100등
2. 속성명은 축약, 속성값은 풀네임으로 작성합니다. (접두사는 2글자or3글자)
   예: bd-right-0, ta-left, pos-fixed, top-0등

## **libs/shared/style 폴더구조**

```
libs/shared/style/
├── src/
│   ├── scss/
│   │   ├── index.scss
│   │   ├── abstracts/
│   │   ├── base/
│   │   └── common/
│   ├── css/
│   │   ├── cmpbf-dark.css
│   │   └── cmpbf-light.css
│   ├── fonts/
│   ├── images/
│   │   ├── icon/
│   │   │   ├── 아이콘.svg
│   │   └── 이미지.png
│   └── index.ts
├── package.json
├── project.json
└── stylelint.config.js
```

- **SCSS는 세 가지로 구분**됩니다:

  - abstracts: 그자체로는 사용되지 않는 변수, 믹스인등으로 구성
  - base: 스타일링에 베이스가 되는 파일들로 구성
  - common: 모든 화면에 공통으로 적용되는 파일들로 구성
- css폴더에는 다크/라이트모드에 대응되는 css변수가 포함되며, `tokens-studio`와 `style-dictionary`로 자동 생성됩니다.
- stylelint를 적극적으로 사용하여 코드 컨벤션를 강제합니다. (stylelint.config의 rules참고)

# MNRP-FE-8. 디자인 시스템 유지 및 운영 정책

**페이지 ID**: 2107343017  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107343017/MNRP-FE-8.  
**최종 수정**: 2025-08-13T09:47:19.220Z  
**작성자**: 최두영  
**경로**: MNRP-FE-8. 디자인 시스템 유지 및 운영 정책

---

none

본 문서는 사내 UI 컴포넌트 라이브러리의 문서화 도구인 **Storybook**의 운영 기준을 정의합니다.

개발자, 디자이너 등 협업 대상자들이 일관된 기준에 따라 컴포넌트를 관리하고 사용할 수 있도록 하는 것을 목표로 합니다.

## 1. 컴포넌트 분류 기준

Storybook 내 컴포넌트는 아래와 같이 기능 및 사용 목적에 따라 5개의 대분류와 소분류로 구성되어 있습니다:

| 분류 | 설명 |
| --- | --- |
| **Form Elements** | 입력 요소 및 폼 구성 관련 컴포넌트들 |
| **Display** | 정보 표시 목적의 시각화 컴포넌트들 |
| **Navigation** | 페이지 간 이동/탐색 및 메뉴 구성 요소 |
| **Feedback** | 사용자 상호작용 결과에 따른 알림, 진행 상태 표시 |
| **Layout** | 레이아웃, 구조 정의, 유틸리티 요소 |
| **ETC** | 기타, 커스텀 컴포넌트들 |

## 2. Storybook 디렉토리 구조 및 규칙

```
libs
└── shared
    └── ui
        └── src
            └── form-elements
                └── input-components
                    └── cmp-button
                        ├── CmpButton.vue
                        └── CmpButton.stories.ts
                        └── cmp-button.scss
                    └── ...
                └── ...
            └── display ...
            └── navigation ...
            └── feedback ...
            └── layout ...
```

- 각 컴포넌트는 반드시 해당 분류 폴더 하위에 위치합니다.
- Story 파일은 `*.stories.ts` 혹은 `*.stories.mdx` 형태(markdown folder)로 작성합니다.
- 각 컴포넌트 디렉토리에는 `.stories.ts` 외에도 `.scss`가 포함될 수 있습니다.

scss 파일은 디자이너와 협의하여 진행합니다. 스타일 공통 정책 문서 참고 바랍니다.

- 현재 모든 컴포넌트는 다음 3개 파일로 구성됩니다.

  - .vue: Vue 컴포넌트
  - .stories.ts: Storybook 구성
  - .scss: 컴포넌트 전용 스타일
- **스타일은 @use 방식으로 연결하며, scoped 또는 module은 사용하지 않습니다.**

## 3. 스토리북 작성 가이드 ( 예시 코드 포함 )

### 기본 컴포넌트 (.vue)

```javascript
#CmpButton.vue
<template>
  <a-button
    :class="rootClass"
    :disabled="disabled"
    :html-type="htmlType"
    :href="href"
    :target="target"
    :loading="loading"
    @click="onClick"
  >
    <slot />
    <template #icon>
      <slot name="icon" />
    </template>
  </a-button>
</template>

<script lang="ts" setup>
import { computed } from 'vue';

interface ButtonProps {
  type?:
    | 'primary'
    | 'secondary'
    | 'tertiary'
    | 'ghost'
    | 'link'
    | 'auto'
    | 'default';
  size?: 'small' | 'middle';
  danger?: boolean;
  disabled?: boolean;
  htmlType?: 'button' | 'submit' | 'reset';
  href?: string;
  target?: string;
  accent?: boolean;
  loading?: boolean;
}

const props = withDefaults(defineProps<ButtonProps>(), {
  type: 'default',
  size: 'middle',
  htmlType: 'button',
  danger: false,
  disabled: false,
  accent: false,
  loading: false,
});

const emit = defineEmits<{
  click: [event: MouseEvent];
}>();

const onClick = (event: MouseEvent) => {
  if (!props.disabled) {
    emit('click', event);
  }
};

const rootClass = computed(() => {
  const classes = ['cmp-button'];

  // 타입별 클래스 처리
  const buttonType = props.type === 'default' ? 'secondary' : props.type;
  classes.push(buttonType);

  // 크기별 클래스
  if (props.size === 'small') {
    classes.push('small');
  }

  // 위험 버튼 (secondary, ghost만 지원)
  if (props.danger && ['secondary', 'ghost'].includes(props.type)) {
    classes.push('danger');
  }

  // 링크 타입에서 accent 색상
  if (props.accent && props.type === 'link') {
    classes.push('accent');
  }

  if (props.type === 'default') {
    classes.push('secondary');
  }

  if (props.type === 'auto') {
    classes.push('auto');
  }

  return classes;
});
</script>

<style lang="scss">
@use './cmp-button.scss';
</style>
```

### 기본 스토리 구성 (.stories.ts)
```javascript
const meta = {
  title: 'FormElements/InputComponents/CmpButton',
  component: CmpButton,
  tags: ['autodocs'],
  parameters: {
    componentSubtitle: 'CMP 디자인 시스템의 Button 컴포넌트입니다.',
    docs: {
      description: {
        component: ...,
      },
    },
  },
  args: {
    onClick: fn(),
  },
  argTypes: {
    type: {
      control: 'select',
      options: [
        'default',
        'primary',
        ...,
      ],
      ...
    }
  }
} as Meta<typeof CmpButton>;

export default meta;
type Story = StoryObj<typeof meta>;

// 타입별 버튼들
export const Default: Story = {
  render: (args) => ({
    components: { CmpButton },
    setup() {
      return { args };
    },
    template: `<CmpButton v-bind="args">버튼</CmpButton>`,
  }),
};
...
```

### 필수 작성 항목

- `title`: 디렉토리 구조와 정확히 일치해야 함 (`분류/컴포넌트명`)
- `component`: 실제 사용되는 컴포넌트 참조
- `tags`: ['autodocs']
- `parameters`: 파라미터 **discription** 정의
- `argTypes`: 속성 타입 값 및 옵션 등 작성
- `args`: 컴포넌트의 주요 props에 대한 예시 값

### 코드 작성 규칙

- TypeScript 타입 정의 및 주석 정보 제공
- `slot` 사용 시, slot 예시도 함께 제공
- 이벤트(`@emit`) 발생 시 예시 로그 작성
- 가독성을 위해 동일 컴포넌트 내에서 최대 3~5개 Story로 제한

## 4. 리뷰 및 유지보수 정책

| 항목 | 규칙 |
| --- | --- |
| 신규 등록\* | 컴포넌트 정책 문서 기재와 함께 신규 개발 후 등록합니다. |
| 변경 사항\* | 기존 컴포넌트 변경 시 관련 컴포넌트 정책 문서에 댓글 작성한 후, PR을 남겨 개발자 리뷰 후 변경합니다. |
| 주기적 점검 | 개발 중 유지보수 및 Story 검수 (누락, 레거시 확인) |
| 삭제 규칙 | 사용되지 않는 컴포넌트는 전 개발자 승인 하에 제거 가능 |

- 신규 등록은 개발 후, OKESTRO CMP 3.0.5 space 내 제품 기획 → 3.0 UI/UX → 컴포넌트 정책에서 관련 컴포넌트 사항을 기재합니다.
- 변경 사항은 OKESTRO CMP 3.0.5 space 내 제품 기획 → 3.0 UI/UX → 컴포넌트 정책에서 관련 컴포넌트에 변경해야 할 사항을 댓글을 남기고, PR 리뷰를 받아서 업데이트 합니다.
- 예를 들어, Layout 컴포넌트 변경 사항 개발 시Layout 에 댓글과 PR 링크를 기재한 후, 변경합니다.

## 5. 향후 확장 계획

- Storybook Docs 모드 활성화 → 문서 중심 운영 강화
- Storybook 배포를 통해 스토리북 접근 활성화

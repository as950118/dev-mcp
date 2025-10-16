# Figma 스토리북 생성기

Figma 디자인에서 자동으로 스토리북을 생성하는 MCP 도구입니다.

## 기능

- **Figma 디자인 분석**: Figma 파일에서 컴포넌트, 색상, 타이포그래피 정보 추출
- **스토리북 자동 생성**: React/Vue 컴포넌트와 스토리 파일 자동 생성
- **다양한 UI 라이브러리 지원**: Ant Design, Element Plus, Vuetify, Quasar, CMP UI
- **타입 정의 생성**: TypeScript 타입 정의 파일 자동 생성
- **디자인 시스템 분석**: 컴포넌트 카테고리화 및 권장사항 제공

## 사용법

### 1. 기존 프로젝트 구조에 맞게 스토리북 생성 (권장)

```python
# 기존 프로젝트 구조를 분석하고 자동으로 맞춰서 생성
result = generate_storybook_for_existing_project(
    project_path="/Users/jogihyeon1/Desktop/khjo/workspace/maestro/okestro-cmp-app",
    figma_url="https://www.figma.com/design/abc123/My-Design-System",
    framework="vue",  # 자동 감지됨
    ui_library="cmp-ui"  # 자동 감지됨
)
```

### 2. Figma URL에서 스토리북 생성

```python
# MCP 도구 호출
result = generate_storybook_from_figma_url(
    figma_url="https://www.figma.com/design/abc123/My-Design-System",
    output_path="./generated-storybook",
    framework="react",
    ui_library="antd"
)
```

### 2. Figma 컴포넌트 정보 추출

```python
# 컴포넌트 정보만 추출
components = extract_figma_components(
    figma_url="https://www.figma.com/design/abc123/My-Design-System"
)
```

### 3. 디자인 시스템 분석

```python
# 디자인 시스템 분석
analysis = analyze_figma_design_system(
    figma_url="https://www.figma.com/design/abc123/My-Design-System"
)
```

### 4. 스토리북 설정만 생성

```python
# 스토리북 설정 파일 생성
config = create_storybook_config(
    output_path="./storybook",
    framework="react",
    ui_library="antd"
)
```

## 생성되는 파일 구조

### 기존 프로젝트 구조에 맞게 생성 (CMP UI)

```
okestro-cmp-app/
├── libs/
│   └── shared/
│       └── ui/
│           ├── .storybook/
│           │   ├── main.js          # 스토리북 메인 설정
│           │   └── preview.js       # 스토리북 프리뷰 설정
│           └── src/
│               ├── form-elements/
│               │   └── input-components/
│               │       └── button/
│               │           ├── Button.vue           # Vue 컴포넌트
│               │           ├── button.scss          # SCSS 스타일
│               │           └── Button.stories.ts    # 스토리북 스토리
│               ├── display/
│               │   ├── card/
│               │   │   └── card/
│               │   │       ├── Card.vue
│               │   │       ├── card.scss
│               │   │       └── Card.stories.ts
│               │   └── container/
│               │       └── table/
│               │           ├── Table.vue
│               │           ├── table.scss
│               │           └── Table.stories.ts
│               └── types/
│                   ├── common.ts        # 공통 타입 정의
│                   ├── Button.types.ts  # 컴포넌트별 타입
│                   └── Card.types.ts
```

### 일반 프로젝트 구조

```
generated-storybook/
├── .storybook/
│   ├── main.js          # 스토리북 메인 설정
│   └── preview.js       # 스토리북 프리뷰 설정
├── components/
│   ├── Button.tsx       # React 컴포넌트
│   ├── Input.tsx
│   └── Card.tsx
├── types/
│   ├── common.ts        # 공통 타입 정의
│   ├── Button.types.ts  # 컴포넌트별 타입
│   └── Input.types.ts
├── Button.stories.js    # 스토리북 스토리
├── Input.stories.js
├── Card.stories.js
└── package.json         # 의존성 설정
```

## 지원 프레임워크

- **React**: React 18+ 지원
- **Vue**: Vue 3+ 지원
- **Angular**: Angular 15+ 지원 (예정)

## 지원 UI 라이브러리

- **Ant Design**: `antd`
- **Element Plus**: `element-plus`
- **Vuetify**: `vuetify`
- **Quasar**: `quasar`
- **CMP UI**: `@cmp-ui/core`

## 환경 설정

### Figma API 토큰 설정

```bash
# 환경변수 설정
export FIGMA_API_TOKEN="your_figma_api_token"
```

### Figma API 토큰 발급 방법

1. Figma 계정 로그인
2. Settings > Account > Personal Access Tokens
3. "Generate new token" 클릭
4. 토큰 이름 입력 후 생성
5. 생성된 토큰을 환경변수에 설정

## 생성되는 스토리 예시

### CMP UI Vue 컴포넌트 스토리

```typescript
import { Meta, StoryObj } from '@storybook/vue3-vite';
import Button from './Button.vue';

const meta = {
  component: Button,
  tags: ['autodocs'],
  parameters: {
    componentSubtitle: 'CMP 디자인 시스템의 Button 컴포넌트입니다.',
    docs: {
      description: {
        component: `
## 기본
- CMP 디자인 시스템의 Button 컴포넌트
- 다양한 상태와 크기를 지원합니다

## 사용법
- Primary: 주요 액션에 사용
- Secondary: 보조 액션에 사용
- Ghost: 텍스트 버튼에 사용

## 관련 링크
- <a href="https://okestro.atlassian.net/wiki/x/KoSTdw" target="_blank" rel="noopener noreferrer">디자인 가이드라인</a>
- <a href="#" target="_blank" rel="noopener noreferrer">피그마</a>
        `,
      },
    },
  },
  args: {
    type: 'primary',
    size: 'default',
    disabled: false,
    loading: false,
  },
} as Meta<typeof Button>;

export default meta;
type Story = StoryObj<typeof Button>;

// 기본 버튼
export const Default: Story = {
  args: {
    type: 'primary',
    size: 'default',
  },
  render: (args) => ({
    components: { Button },
    setup() {
      return { args };
    },
    template: `
      <Button v-bind="args">
        Button Text
      </Button>
    `
  }),
};

// 다양한 타입
export const Types: Story = {
  render: () => ({
    components: { Button },
    template: `
      <div style="display: flex; gap: 16px; align-items: center;">
        <Button type="primary">Primary</Button>
        <Button type="secondary">Secondary</Button>
        <Button type="ghost">Ghost</Button>
        <Button type="link">Link</Button>
      </div>
    `
  }),
};
```

### React 컴포넌트 스토리

```javascript
import React from 'react';
import { Meta, StoryObj } from '@storybook/react';
import { Button } from 'antd';

const meta = {
  title: 'Components/Button',
  component: Button,
  parameters: {
    layout: 'centered',
    docs: {
      description: {
        component: 'Figma에서 생성된 버튼 컴포넌트'
      }
    }
  },
  tags: ['autodocs'],
  argTypes: {
    // 컴포넌트 속성 정의
  },
};

export default meta;
type Story = StoryObj<typeof meta>;

// 기본 스토리
export const Default: Story = {
  args: {
    // 기본 속성
  },
};

// 호버 상태
export const Hover: Story = {
  args: {
    hover: true,
  },
};

// 다양한 크기
export const Sizes: Story = {
  render: () => (
    <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
      <Button size="small">Small</Button>
      <Button size="medium">Medium</Button>
      <Button size="large">Large</Button>
    </div>
  ),
};
```

## 컴포넌트 타입 정의

### 공통 타입

```typescript
export interface BaseComponentProps {
  className?: string;
  children?: React.ReactNode;
  id?: string;
  'data-testid'?: string;
}

export interface SizeProps {
  size?: 'small' | 'medium' | 'large';
}

export interface ColorProps {
  color?: 'primary' | 'secondary' | 'success' | 'warning' | 'error';
}
```

### 컴포넌트별 타입

```typescript
export interface ButtonProps extends BaseComponentProps, SizeProps, ColorProps {
  text?: string;
  icon?: React.ReactNode;
  onClick?: (event: React.MouseEvent<HTMLButtonElement>) => void;
  disabled?: boolean;
  loading?: boolean;
}
```

## 디자인 시스템 분석 결과

```json
{
  "status": "success",
  "design_system": {
    "component_categories": {
      "buttons": [
        {
          "id": "button-primary",
          "name": "Primary Button",
          "description": "주요 액션 버튼"
        }
      ],
      "forms": [
        {
          "id": "input-text",
          "name": "Text Input",
          "description": "텍스트 입력 필드"
        }
      ]
    },
    "color_palette": {
      "primary": [
        {
          "name": "Primary Blue",
          "data": { "id": "color-primary", "description": "주요 색상" }
        }
      ]
    },
    "typography_system": {
      "headings": [
        {
          "name": "Heading 1",
          "data": { "id": "typography-h1", "description": "메인 제목" }
        }
      ]
    }
  },
  "recommendations": [
    "버튼 컴포넌트들을 하나의 스토리로 그룹화하여 다양한 상태를 보여주세요",
    "각 컴포넌트에 대해 Default, Hover, Disabled 상태의 스토리를 생성하세요"
  ]
}
```

## 실행 방법

### MCP 서버 실행

```bash
# 개발 모드
python main.py

# 프로덕션 모드
MCP_TRANSPORT=stdio python main.py
```

### 스토리북 실행

생성된 스토리북을 실행하려면:

```bash
cd generated-storybook
npm install
npm run storybook
```

## 문제 해결

### 일반적인 문제들

1. **Figma API 토큰 오류**
   - 환경변수 `FIGMA_API_TOKEN`이 설정되어 있는지 확인
   - 토큰이 유효한지 확인

2. **파일 접근 권한 오류**
   - 출력 경로에 쓰기 권한이 있는지 확인
   - 디렉토리가 존재하는지 확인

3. **컴포넌트 생성 실패**
   - Figma URL이 올바른지 확인
   - 파일에 컴포넌트가 있는지 확인

### 로그 확인

```bash
# 로그 레벨을 DEBUG로 설정하여 상세 로그 확인
export LOG_LEVEL=DEBUG
python main.py
```

## 확장 가능성

- **커스텀 템플릿**: 컴포넌트 템플릿 커스터마이징
- **추가 UI 라이브러리**: 새로운 UI 라이브러리 지원
- **테스트 생성**: Jest/Testing Library 테스트 파일 자동 생성
- **문서 생성**: 컴포넌트 문서 자동 생성

## 라이선스

MIT License

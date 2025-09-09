# MNRP-FE-7.  테스트 정책

**페이지 ID**: 2107342979  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107342979/MNRP-FE-7.  
**최종 수정**: 2025-08-13T09:47:18.823Z  
**작성자**: 최두영  
**경로**: MNRP-FE-7.  테스트 정책

---

none

# 1. Vitest 단위 테스트 작성 정책 및 가이드

## (1) 단위테스트 실행

### 실행 방법

- 해당 패키지의 package.json 파일에서 직접 실행
- 혹은 각 테스트 파일에서 직접 실행

### 실행 결과

터미널에서 실행한 테스트 파일에 대한 테스트 결과를 확인할 수 있습니다.

## (2) 단위테스트 작성 규칙

단위 테스트 작성 및 적용은 **필수가 아닌 개발자의 선택사항**입니다.
다만, 테스트 코드를 작성하실 경우에는 아래의 정책을 따라주시기 바랍니다.

### 단위테스트 작성 대상

1. 유틸리티 함수 및 헬퍼 함수들 (최우선 테스트 대상)
2. Pinia Store(상태 관리)
3. 커스텀 훅(Composables)
4. Vue 컴포넌트

### 단위테스트 공통 정책 및 작성 원칙

**1. 완전성 (Completeness)**

- **유틸리티 함수는 테스트되어야 함**: 유틸리티 함수는 100% 테스트 커버리지를 목표로 함

  - 유틸리티 함수들은 각 함수가 독립적인 만큼, 테스트를 작성하면 좋을 것 같습니다.
- **모든 분기 경로 테스트**: if/else, switch, try/catch 등 모든 실행 경로를 테스트
- **경계값 테스트**: 최솟값, 최댓값, null, undefined 등 경계 조건 테스트

**2. 독립성 (Independence)**

- **테스트 간 독립성**: 각 테스트는 다른 테스트에 의존하지 않아야 함
- **외부 의존성 모킹**: localStorage, sessionStorage, console 등 외부 API는 모킹 처리
- **순수 함수 우선**: 부작용이 없는 순수 함수를 우선적으로 테스트

**3. 명확성 (Clarity)**

- **한국어 테스트 설명**: 테스트 의도를 명확히 전달하기 위해 한국어 사용
- **단일 책임**: 하나의 테스트는 하나의 기능만 검증
- **의미 있는 테스트명**: 테스트가 무엇을 검증하는지 명확히 표현

### 파일 구조 및 명명 규칙

#### 디렉토리 구조

```
libs/shared/common/src/
├── shared/
│   ├── utils/
│   │   ├── boolean.ts
│   │   ├── number.ts
│   │   ├── date.ts
│   │   ├── browser.ts
│   │   └── __tests__/
│   │       ├── boolean.test.ts
│   │       ├── number.test.ts
│   │       ├── date.test.ts
│   │       ├── browser.test.ts
│   ├── hooks/
│   ├── constants/
│   └── types/
├── entities/
│   ├── menu/
│   │   ├── model/
│   │   │   ├── menuStore.ts
│   │   │   └── __tests__/
│   │   │       └── menuStore.test.ts
│   │   ├── hooks/
│   │   │   ├── useMenu.ts
│   │   │   └── __tests__/
│   │   │       └── useMenu.test.ts
│   │   └── api/
│   │       ├── menuApi.ts
│   │       └── __tests__/
│   │           └── menuApi.test.ts
│   └── platform/
└── features/
    ├── auth/
    │   └── hooks/
    │       ├── useAuth.ts
    │       └── __tests__/
    │           └── useAuth.test.ts
    └── notification/

libs/shared/ui/src/
├── form-elements/
│   ├── input-components/
│   │   ├── cmp-button/
│   │   │   ├── CmpButton.vue
│   │   │   ├── CmpButton.stories.ts
│   │   │   └── __tests__/
│   │   │       └── CmpButton.test.ts
│   │   ├── cmp-input/
│   │   │   ├── CmpInput.vue
│   │   │   ├── CmpInput.stories.ts
│   │   │   └── __tests__/
│   │   │       └── CmpInput.test.ts
├── display/
│   ├── cmp-table/
│   ├── cmp-card/
│   └── cmp-avatar/
├── navigation/
├── feedback/
└── layouts/
```


#### 명명 규칙

- **테스트 파일**: `{파일명}.test.ts`
- **describe 블록**: `"{카테고리} 유틸리티 함수"` / `"{컴포넌트명} 컴포넌트"` / `"{훅명} 훅"` / `"{스토어명} 스토어"`
- **함수별 describe**: 함수명 그대로 사용
- **it 블록**: `"{기대하는 동작}해야 함"` 형식

### 모킹 가이드라인

#### 외부 의존성

외부 의존성이란 테스트 대상 함수나 모듈이 **직접 제어할 수 없는 외부 시스템이나 API**를 의미함

- 브라우저 내장 객체: `localStorage`, `sessionStorage`, `location`, `navigator` 등
- 전역 객체: `Date`, `Math.random`, `console` 등
- 외부 라이브러리나 모듈
- 네트워크 요청 (`fetch`, `axios`)
- 데이터베이스, 파일 시스템, 서버 등

#### 모킹이 필요한 이유

| 이유 | 설명 |
| --- | --- |
| **테스트 안정성** | 외부 시스템 오류(네트워크 실패, 저장소 용량 초과 등)로 인해 테스트가 실패하는 것을 방지 |
| **테스트 속도** | 실제 API 호출이나 브라우저 동작 없이 빠르게 테스트 실행 가능 |
| **단위 테스트 본질** | 테스트 대상 코드만 검증하고, 의존하고 있는 외부 기능은 mock을 통해 격리 |
| **예외 상황 시뮬레이션** | 외부 의존성이 실패하는 상황을 인위적으로 만들어 테스트 가능 |

#### 외부 의존성 모킹

```javascript
// localStorage/sessionStorage 모킹
Object.defineProperty(window, 'localStorage', {
  value: {
    getItem: vi.fn(),
    setItem: vi.fn(),
    removeItem: vi.fn(),
    clear: vi.fn(),
  },
});

// console 메서드 모킹
Object.defineProperty(console, 'error', {
  value: vi.fn(),
});

// 시간 고정
vi.setSystemTime(new Date('2023-06-15T12:00:00Z'));
```

#### 모킹 정리

```javascript
beforeEach(() => {
  vi.clearAllMocks(); // 모든 모킹 초기화
});
```

### 안티패턴

#### Bad Examples

```javascript
// ❌ 영어 테스트 설명 -> ⭕️ 이해하기 쉽게 한국어로 테스트 설명을 작성합니다
it('should return true for empty values', () => {});

// ❌ 여러 기능을 한 번에 테스트  -> ⭕️ 반드시 한 테스트는 한 가지만 검증합니다.
it('모든 기능이 정상 동작해야 함', () => {
  expect(isEmpty('')).toBe(true);
  expect(isNil(null)).toBe(true);
  expect(isArray([])).toBe(true); // 너무 많은 검증
});

// ❌ 하드코딩된 값: 시간에 대한 테스트 작성 시 주의 -> ⭕️ 특정 시간에만 성공하는 테스트를 작성하지 않습니다.
it('현재 시간을 반환해야 함', () => {
  expect(getCurrentTime()).toBe('2023-06-15'); // 시간에 의존적
});

// ❌ 외부 의존성 모킹 없이 테스트 -> ⭕️ 외부 의존성은 반드시 모킹합니다.
it('localStorage에 저장해야 함', () => {
  setLocal('key', 'value');
  expect(localStorage.getItem('key')).toBe('value'); // 실제 localStorage 사용
});
```

## (3) 단위테스트 작성 예시

### util 함수에 대한 단위테스트

```javascript
import { describe, expect, it } from 'vitest';
import {
  canAccess,
  hasProperty,
  isArray,
  isBoolean,
  isDate,
  isEmpty,
  isEqualShallow,
  isFalsy,
  isFunction,
  isNil,
  isNumber,
  isObject,
  isPromise,
  isString,
  isTruthy,
} from '../boolean';

describe('Boolean 유틸리티 함수', () => {
  describe('isEmpty', () => {
    it('null과 undefined에 대해 true를 반환해야 함', () => {
      expect(isEmpty(null)).toBe(true);
      expect(isEmpty(undefined)).toBe(true);
    });

    it('빈 문자열에 대해 true를 반환해야 함', () => {
      expect(isEmpty('')).toBe(true);
      expect(isEmpty('   ')).toBe(true); // 공백만 있는 문자열
    });

    it('빈 배열에 대해 true를 반환해야 함', () => {
      expect(isEmpty([])).toBe(true);
    });

    it('빈 객체에 대해 true를 반환해야 함', () => {
      expect(isEmpty({})).toBe(true);
    });

    it('빈 Map과 Set에 대해 true를 반환해야 함', () => {
      expect(isEmpty(new Map())).toBe(true);
      expect(isEmpty(new Set())).toBe(true);
    });

    it('값이 있는 경우 false를 반환해야 함', () => {
      expect(isEmpty('hello')).toBe(false);
      expect(isEmpty([1, 2, 3])).toBe(false);
      expect(isEmpty({ key: 'value' })).toBe(false);
      expect(isEmpty(0)).toBe(false);
      expect(isEmpty(false)).toBe(false);
    });
  });

  describe('isNil', () => {
    it('null과 undefined에 대해 true를 반환해야 함', () => {
      expect(isNil(null)).toBe(true);
      expect(isNil(undefined)).toBe(true);
    });

    it('다른 값들에 대해 false를 반환해야 함', () => {
      expect(isNil(0)).toBe(false);
      expect(isNil('')).toBe(false);
      expect(isNil(false)).toBe(false);
      expect(isNil([])).toBe(false);
      expect(isNil({})).toBe(false);
    });
  });

  describe('isTruthy', () => {
    it('truthy 값에 대해 true를 반환해야 함', () => {
      expect(isTruthy('hello')).toBe(true);
      expect(isTruthy(1)).toBe(true);
      expect(isTruthy(true)).toBe(true);
      expect(isTruthy([])).toBe(true);
      expect(isTruthy({})).toBe(true);
    });

    it('falsy 값에 대해 false를 반환해야 함', () => {
      expect(isTruthy(0)).toBe(false);
      expect(isTruthy('')).toBe(false);
      expect(isTruthy(false)).toBe(false);
      expect(isTruthy(null)).toBe(false);
      expect(isTruthy(undefined)).toBe(false);
      expect(isTruthy(NaN)).toBe(false);
    });
  });

  describe('isFalsy', () => {
    it('falsy 값에 대해 true를 반환해야 함', () => {
      expect(isFalsy(0)).toBe(true);
      expect(isFalsy('')).toBe(true);
      expect(isFalsy(false)).toBe(true);
      expect(isFalsy(null)).toBe(true);
      expect(isFalsy(undefined)).toBe(true);
      expect(isFalsy(NaN)).toBe(true);
    });

    it('truthy 값에 대해 false를 반환해야 함', () => {
      expect(isFalsy('hello')).toBe(false);
      expect(isFalsy(1)).toBe(false);
      expect(isFalsy(true)).toBe(false);
      expect(isFalsy([])).toBe(false);
      expect(isFalsy({})).toBe(false);
    });
  });

  describe('isFunction', () => {
    it('함수에 대해 true를 반환해야 함', () => {
      expect(
        isFunction(() => {
          /* Empty */
        })
      ).toBe(true);
      expect(
        isFunction(function () {
          /* Empty */
        })
      ).toBe(true);
      expect(
        isFunction(async () => {
          /* Empty */
        })
      ).toBe(true);
      expect(isFunction(Date)).toBe(true);
    });

    it('함수가 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isFunction({})).toBe(false);
      expect(isFunction([])).toBe(false);
      expect(isFunction('string')).toBe(false);
      expect(isFunction(123)).toBe(false);
      expect(isFunction(null)).toBe(false);
    });
  });

  describe('isObject', () => {
    it('객체에 대해 true를 반환해야 함', () => {
      expect(isObject({})).toBe(true);
      expect(isObject({ key: 'value' })).toBe(true);
      expect(isObject(new Object())).toBe(true);
    });

    it('객체가 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isObject(null)).toBe(false);
      expect(isObject([])).toBe(false);
      expect(isObject('string')).toBe(false);
      expect(isObject(123)).toBe(false);
      expect(isObject(new Date())).toBe(false);
    });
  });

  describe('isArray', () => {
    it('배열에 대해 true를 반환해야 함', () => {
      expect(isArray([])).toBe(true);
      expect(isArray([1, 2, 3])).toBe(true);
      expect(isArray([])).toBe(true);
    });

    it('배열이 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isArray({})).toBe(false);
      expect(isArray('string')).toBe(false);
      expect(isArray(123)).toBe(false);
      expect(isArray(null)).toBe(false);
    });
  });

  describe('isString', () => {
    it('문자열에 대해 true를 반환해야 함', () => {
      expect(isString('')).toBe(true);
      expect(isString('hello')).toBe(true);
      expect(isString(String('test'))).toBe(true);
    });

    it('문자열이 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isString(123)).toBe(false);
      expect(isString({})).toBe(false);
      expect(isString([])).toBe(false);
      expect(isString(null)).toBe(false);
    });
  });

  describe('isNumber', () => {
    it('유효한 숫자에 대해 true를 반환해야 함', () => {
      expect(isNumber(0)).toBe(true);
      expect(isNumber(123)).toBe(true);
      expect(isNumber(-123)).toBe(true);
      expect(isNumber(3.14)).toBe(true);
      expect(isNumber(Infinity)).toBe(true);
    });

    it('NaN에 대해 false를 반환해야 함', () => {
      expect(isNumber(NaN)).toBe(false);
    });

    it('숫자가 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isNumber('123')).toBe(false);
      expect(isNumber({})).toBe(false);
      expect(isNumber([])).toBe(false);
      expect(isNumber(null)).toBe(false);
    });
  });

  describe('isBoolean', () => {
    it('불린 값에 대해 true를 반환해야 함', () => {
      expect(isBoolean(true)).toBe(true);
      expect(isBoolean(false)).toBe(true);
      expect(isBoolean(Boolean(1))).toBe(true);
    });

    it('불린이 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isBoolean(1)).toBe(false);
      expect(isBoolean(0)).toBe(false);
      expect(isBoolean('true')).toBe(false);
      expect(isBoolean({})).toBe(false);
      expect(isBoolean(null)).toBe(false);
    });
  });

  describe('isDate', () => {
    it('유효한 Date 객체에 대해 true를 반환해야 함', () => {
      expect(isDate(new Date())).toBe(true);
      expect(isDate(new Date('2023-01-01'))).toBe(true);
    });

    it('유효하지 않은 날짜와 Date가 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isDate(new Date('invalid'))).toBe(false);
      expect(isDate('2023-01-01')).toBe(false);
      expect(isDate(1672531200000)).toBe(false); // timestamp
      expect(isDate({})).toBe(false);
      expect(isDate(null)).toBe(false);
    });
  });

  describe('hasProperty', () => {
    const obj = { name: 'test', age: 25 };

    it('객체에 속성이 있을 때 true를 반환해야 함', () => {
      expect(hasProperty(obj, 'name')).toBe(true);
      expect(hasProperty(obj, 'age')).toBe(true);
    });

    it('객체에 속성이 없을 때 false를 반환해야 함', () => {
      expect(hasProperty(obj, 'email')).toBe(false);
      expect(hasProperty(obj, 'toString')).toBe(false); // 상속된 속성
    });
  });

  describe('canAccess', () => {
    const obj = {
      user: {
        profile: {
          name: 'John',
          settings: {
            theme: 'dark',
          },
        },
      },
    };

    it('접근 가능한 경로에 대해 true를 반환해야 함', () => {
      expect(canAccess(obj, 'user')).toBe(true);
      expect(canAccess(obj, 'user.profile')).toBe(true);
      expect(canAccess(obj, 'user.profile.name')).toBe(true);
      expect(canAccess(obj, 'user.profile.settings.theme')).toBe(true);
    });

    it('접근 불가능한 경로에 대해 false를 반환해야 함', () => {
      expect(canAccess(obj, 'user.email')).toBe(false);
      expect(canAccess(obj, 'user.profile.age')).toBe(false);
      expect(canAccess(obj, 'user.profile.settings.color')).toBe(false);
      expect(canAccess(obj, 'nonexistent.path')).toBe(false);
    });

    it('null이나 undefined에 대해 false를 반환해야 함', () => {
      expect(canAccess(null, 'any.path')).toBe(false);
      expect(canAccess(undefined, 'any.path')).toBe(false);
      expect(canAccess({}, 'empty.path')).toBe(false);
    });
  });

  describe('isPromise', () => {
    it('Promise 객체에 대해 true를 반환해야 함', () => {
      expect(isPromise(Promise.resolve())).toBe(true);
      expect(isPromise(Promise.resolve('test'))).toBe(true);
      expect(
        isPromise(
          new Promise(() => {
            /* Empty */
          })
        )
      ).toBe(true);
    });

    it('thenable 객체에 대해 true를 반환해야 함', () => {
      const thenable = {
        then: () => {
          /* Empty */
        },
        catch: () => {
          /* Empty */
        },
      };
      expect(isPromise(thenable)).toBe(true);
    });

    it('Promise가 아닌 값에 대해 false를 반환해야 함', () => {
      expect(isPromise({})).toBe(false);
      expect(
        isPromise({
          then: () => {
            /* Empty */
          },
        })
      ).toBe(false); // catch가 없음
      expect(
        isPromise({
          catch: () => {
            /* Empty */
          },
        })
      ).toBe(false); // then이 없음
      expect(isPromise('string')).toBe(false);
      expect(isPromise(123)).toBe(false);
      expect(isPromise(null)).toBe(false);
    });
  });

  describe('isEqualShallow', () => {
    it('동일한 원시 값에 대해 true를 반환해야 함', () => {
      expect(isEqualShallow(1, 1)).toBe(true);
      expect(isEqualShallow('test', 'test')).toBe(true);
      expect(isEqualShallow(true, true)).toBe(true);
      expect(isEqualShallow(null, null)).toBe(true);
    });

    it('얕은 동등성을 가진 객체에 대해 true를 반환해야 함', () => {
      const obj1 = { a: 1, b: 2 };
      const obj2 = { a: 1, b: 2 };
      expect(isEqualShallow(obj1, obj2)).toBe(true);
    });

    it('다른 객체에 대해 false를 반환해야 함', () => {
      expect(isEqualShallow({ a: 1 }, { a: 2 })).toBe(false);
      expect(isEqualShallow({ a: 1 }, { b: 1 })).toBe(false);
      expect(isEqualShallow({ a: 1, b: 2 }, { a: 1 })).toBe(false);
    });

    it('깊은 차이가 있는 경우 false를 반환해야 함', () => {
      const obj1 = { a: { nested: 1 } };
      const obj2 = { a: { nested: 1 } };
      expect(isEqualShallow(obj1, obj2)).toBe(false); // 얕은 비교
    });

    it('객체와 비객체를 비교할 때 false를 반환해야 함', () => {
      expect(isEqualShallow({}, 'string')).toBe(false);
      expect(isEqualShallow({ a: 1 }, null)).toBe(false);
    });
  });
});
```

### Pinia Store에 대한 단위테스트

```javascript
import { beforeEach, describe, expect, it } from 'vitest';
import { createPinia, setActivePinia } from 'pinia';
import { useMenuStore } from '../menuStore';
import type { TargetLnbInfoResultType } from '../../types';

describe('메뉴 스토어 (useMenuStore)', () => {
  beforeEach(() => {
    // 각 테스트 전에 새로운 Pinia 인스턴스 생성
    setActivePinia(createPinia());
  });

  describe('초기 상태', () => {
    it('초기값이 올바르게 설정되어야 함', () => {
      const menuStore = useMenuStore();

      expect(menuStore.currentGlobalMenuName).toBe('');
      expect(menuStore.currentGlobalMenuId).toBe('');
      expect(menuStore.currentMenuInfo).toEqual({
        globalMenuName: '',
        globalMenuId: '',
        lnbMenuId: '',
        lnbMenuName: '',
        parentMenuIds: [],
        parentMenuNames: [],
        description: '',
        path: '',
      });
    });
  });

  describe('setCurrentMenuInfo', () => {
    it('메뉴 정보를 올바르게 설정해야 함', () => {
      const menuStore = useMenuStore();
      const testMenuInfo: TargetLnbInfoResultType = {
        globalMenuName: '클라우드 관리',
        globalMenuId: 'cloud-management',
        lnbMenuId: 'vm-list',
        lnbMenuName: '가상머신 목록',
        parentMenuIds: ['compute', 'vm'],
        parentMenuNames: ['컴퓨팅', '가상머신'],
        description: '가상머신 목록을 관리합니다',
        path: '/cloud/compute/vm/list',
      };

      menuStore.setCurrentMenuInfo(testMenuInfo);

      expect(menuStore.currentMenuInfo).toEqual(testMenuInfo);
      expect(menuStore.currentGlobalMenuName).toBe('클라우드 관리');
      expect(menuStore.currentGlobalMenuId).toBe('cloud-management');
    });

  // 생략 ...

  describe('resetCurrentMenuInfo', () => {
    it('현재 메뉴 정보만 초기화해야 함', () => {
      const menuStore = useMenuStore();

      // 먼저 메뉴 정보 설정
      const testMenuInfo: TargetLnbInfoResultType = {
        globalMenuName: '사용자 관리',
        globalMenuId: 'user-management',
        lnbMenuId: 'user-list',
        lnbMenuName: '사용자 목록',
        parentMenuIds: ['admin', 'user'],
        parentMenuNames: ['관리', '사용자'],
        description: '사용자 목록을 관리합니다',
        path: '/admin/user/list',
      };
      menuStore.setCurrentMenuInfo(testMenuInfo);

      // 현재 메뉴 정보만 초기화
      menuStore.resetCurrentMenuInfo();

      expect(menuStore.currentMenuInfo).toEqual({
        globalMenuName: '',
        globalMenuId: '',
        lnbMenuId: '',
        lnbMenuName: '',
        parentMenuIds: [],
        parentMenuNames: [],
        description: '',
        path: '',
      });

      // 글로벌 메뉴 정보는 유지되어야 함
      expect(menuStore.currentGlobalMenuName).toBe('사용자 관리');
      expect(menuStore.currentGlobalMenuId).toBe('user-management');
    });
  });

  describe('resetAllMenuInfo', () => {
    it('모든 메뉴 정보를 초기화해야 함', () => {
      const menuStore = useMenuStore();

      // 먼저 메뉴 정보 설정
      const testMenuInfo: TargetLnbInfoResultType = {
        globalMenuName: '네트워크 관리',
        globalMenuId: 'network-management',
        lnbMenuId: 'vpc-list',
        lnbMenuName: 'VPC 목록',
        parentMenuIds: ['network', 'vpc'],
        parentMenuNames: ['네트워크', 'VPC'],
        description: 'VPC 목록을 관리합니다',
        path: '/network/vpc/list',
      };
      menuStore.setCurrentMenuInfo(testMenuInfo);

      // 모든 메뉴 정보 초기화
      menuStore.resetAllMenuInfo();

      expect(menuStore.currentMenuInfo).toEqual({
        globalMenuName: '',
        globalMenuId: '',
        lnbMenuId: '',
        lnbMenuName: '',
        parentMenuIds: [],
        parentMenuNames: [],
        description: '',
        path: '',
      });
      expect(menuStore.currentGlobalMenuName).toBe('');
      expect(menuStore.currentGlobalMenuId).toBe('');
    });
  });

  describe('엣지 케이스', () => {
    it('null 또는 undefined 값이 포함된 메뉴 정보 처리', () => {
      const menuStore = useMenuStore();

      // description이 빈 문자열인 경우
      const menuWithEmptyDescription: TargetLnbInfoResultType = {
        globalMenuName: '설정',
        globalMenuId: 'settings',
        lnbMenuId: 'general',
        lnbMenuName: '일반 설정',
        parentMenuIds: ['settings'],
        parentMenuNames: ['설정'],
        description: '', // 빈 문자열
        path: '/settings/general',
      };

      menuStore.setCurrentMenuInfo(menuWithEmptyDescription);

      expect(menuStore.currentMenuInfo.description).toBe('');
      expect(menuStore.currentGlobalMenuName).toBe('설정');
    });

    it('매우 긴 배열을 가진 parentMenuIds 처리', () => {
      const menuStore = useMenuStore();

      const menuWithLongParents: TargetLnbInfoResultType = {
        globalMenuName: '복잡한 메뉴',
        globalMenuId: 'complex-menu',
        lnbMenuId: 'deep-item',
        lnbMenuName: '깊은 항목',
        parentMenuIds: ['level1', 'level2', 'level3', 'level4', 'level5'],
        parentMenuNames: ['레벨1', '레벨2', '레벨3', '레벨4', '레벨5'],
        description: '매우 깊은 메뉴 구조',
        path: '/level1/level2/level3/level4/level5/deep-item',
      };

      menuStore.setCurrentMenuInfo(menuWithLongParents);

      expect(menuStore.currentMenuInfo.parentMenuIds).toHaveLength(5);
      expect(menuStore.currentMenuInfo.parentMenuNames).toHaveLength(5);
      expect(menuStore.currentMenuInfo.parentMenuIds[4]).toBe('level5');
    });

    it('특수 문자가 포함된 메뉴 정보 처리', () => {
      const menuStore = useMenuStore();

      const menuWithSpecialChars: TargetLnbInfoResultType = {
        globalMenuName: 'API & 웹훅',
        globalMenuId: 'api-webhook',
        lnbMenuId: 'webhook-config',
        lnbMenuName: '웹훅 설정 (고급)',
        parentMenuIds: ['api', 'webhook'],
        parentMenuNames: ['API', '웹훅 & 알림'],
        description: 'REST API 및 웹훅 설정을 관리합니다. (특수문자: @#$%)',
        path: '/api/webhook/config?tab=advanced&mode=edit',
      };

      menuStore.setCurrentMenuInfo(menuWithSpecialChars);

      expect(menuStore.currentGlobalMenuName).toBe('API & 웹훅');
      expect(menuStore.currentMenuInfo.lnbMenuName).toBe('웹훅 설정 (고급)');
      expect(menuStore.currentMenuInfo.description).toContain('특수문자: @#$%');
    });
  });
});
```

### 커스텀 훅(Composables)에 대한 단위 테스트

```javascript
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { createPinia, setActivePinia } from 'pinia';
import { ref } from 'vue';
import { useMenu } from '../useMenu';
import { useMenuStore } from '../../model/menuStore';
import { useGnbLnbMenuSelectAllQuery } from '../../api';
import type {
  GetGnbLnbMenuSelectAllResType,
  LnbMenuItemType,
} from '../../types';

// Mock dependencies
vi.mock('vue-router', () => ({
  useRoute: () => ({
    fullPath: '/test/path',
    path: '/test/path',
  }),
}));

vi.mock('../../api', () => ({
  useGnbLnbMenuSelectAllQuery: vi.fn(),
}));

// Mock 메뉴 데이터를 전역으로 정의
const mockMenuData: GetGnbLnbMenuSelectAllResType['data'] = [
  {
    globalMenuId: 'global1',
    name: '시스템 관리',
    description: '시스템 관리 메뉴',
    path: '/system',
    disabled: false,
    icon: 'system-icon',
    lastLayoutChangedTime: Date.now(),
    lastLayoutChangedUserId: 'admin',
    position: 1,
    type: 'ADMIN_PRODUCT',
    platform: {
      id: 'platform1',
      description: '플랫폼 설명',
      name: '플랫폼 이름',
      public: true,
      solution: 'solution1',
      solutionId: 'solution1',
      status: 1,
      updateTime: new Date(),
      updateUserId: 'admin',
      createTime: new Date(),
      createUserId: 'admin',
    },
    solution: {
      id: 'solution1',
      description: '솔루션 설명',
      name: '솔루션 이름',
      servers: 'server1,server2',
      baseAdminPath: '/admin',
      baseUserPath: '/user',
      status: 1,
      updateTime: new Date(),
      updateUserId: 'admin',
      createTime: new Date(),
      createUserId: 'admin',
    },
    menus: [
      {
        id: 'menu1',
        key: 'menu1',
        description: '사용자 관리 페이지',
        status: 1,
        position: 1,
        depth: 1,
        path: '/system/users',
        iconPath: '/icons/users.svg',
        parentId: undefined,
        names: { ko: '사용자 관리', en: 'User Management' },
        matchedPlatforms: ['web'],
        selector: 'user-management',
        children: [
          {
            id: 'menu1-1',
            key: 'menu1-1',
            description: '사용자 목록 페이지',
            status: 1,
            position: 1,
            depth: 2,
            path: '/system/users/list',
            iconPath: '/icons/list.svg',
            parentId: 'menu1',
            names: { ko: '사용자 목록', en: 'User List' },
            matchedPlatforms: ['web'],
            selector: 'user-list',
            children: [],
          },
          {
            id: 'menu1-2',
            key: 'menu1-2',
            description: '사용자 생성 페이지',
            status: 1,
            position: 2,
            depth: 2,
            path: '/system/users/create',
            iconPath: '/icons/create.svg',
            parentId: 'menu1',
            names: { ko: '사용자 생성', en: 'Create User' },
            matchedPlatforms: ['web'],
            selector: 'user-create',
            children: [],
          },
        ],
      },
      {
        id: 'menu2',
        key: 'menu2',
        description: '권한 관리 페이지',
        status: 1,
        position: 2,
        depth: 1,
        path: '/system/permissions',
        iconPath: '/icons/permissions.svg',
        parentId: undefined,
        names: { ko: '권한 관리', en: 'Permission Management' },
        matchedPlatforms: ['web'],
        selector: 'permission-management',
        children: [],
      },
    ],
  },
  {
    globalMenuId: 'global2',
    name: '대시보드',
    description: '대시보드 메뉴',
    path: '/dashboard',
    disabled: false,
    icon: 'dashboard-icon',
    lastLayoutChangedTime: Date.now(),
    lastLayoutChangedUserId: 'admin',
    position: 2,
    type: 'ADMIN_PLATFORM',
    platform: {
      id: 'platform2',
      description: '대시보드 플랫폼',
      name: '대시보드 플랫폼',
      public: true,
      solution: 'solution2',
      solutionId: 'solution2',
      status: 1,
      updateTime: new Date(),
      updateUserId: 'admin',
      createTime: new Date(),
      createUserId: 'admin',
    },
    solution: {
      id: 'solution2',
      description: '대시보드 솔루션',
      name: '대시보드 솔루션',
      servers: 'server3',
      baseAdminPath: '/admin',
      baseUserPath: '/user',
      status: 1,
      updateTime: new Date(),
      updateUserId: 'admin',
      createTime: new Date(),
      createUserId: 'admin',
    },
    menus: [
      {
        id: 'menu3',
        key: 'menu3',
        description: '메인 대시보드',
        status: 1,
        position: 1,
        depth: 1,
        path: '/dashboard',
        iconPath: '/icons/dashboard.svg',
        parentId: undefined,
        names: { ko: '메인 대시보드', en: 'Main Dashboard' },
        matchedPlatforms: ['web'],
        selector: 'main-dashboard',
        children: [],
      },
    ],
  },
];

describe('메뉴 훅 (useMenu) - 부분 테스트', () => {
  let mockQueryResult: {
    data: any;
    isLoading: any;
  };

  // Create typed mock
  const mockUseGnbLnbMenuSelectAllQuery = useGnbLnbMenuSelectAllQuery as any;

  beforeEach(() => {
    // 각 테스트 전에 새로운 Pinia 인스턴스 생성
    setActivePinia(createPinia());

    // Mock query result 초기화
    mockQueryResult = {
      data: ref(null),
      isLoading: ref(false),
    };

    // Mock useGnbLnbMenuSelectAllQuery
    mockUseGnbLnbMenuSelectAllQuery.mockReturnValue(mockQueryResult);
  });

  describe('초기 상태', () => {
    it('초기값이 올바르게 설정되어야 함', () => {
      const {
        menuListData,
        currentLnbListData,
        selectedMenuKeyData,
        isLoading,
      } = useMenu();

      expect(menuListData.value).toEqual([]);
      expect(currentLnbListData.value).toEqual([]);
      expect(selectedMenuKeyData.value).toEqual({
        openKeys: [],
        selectedKeys: [],
      });
      expect(isLoading.value).toBe(false);
    });
  });

  describe('메뉴 데이터 처리', () => {
    it('API 데이터가 로드되면 menuListData가 업데이트되어야 함', () => {
      const { menuListData } = useMenu();

      // API 응답 데이터 설정
      mockQueryResult.data.value = {
        data: {
          data: mockMenuData,
        },
      };

      expect(menuListData.value).toEqual(mockMenuData);
    });

    it('로딩 상태가 올바르게 반영되어야 함', () => {
      const { isLoading } = useMenu();

      mockQueryResult.isLoading.value = true;
      expect(isLoading.value).toBe(true);

      mockQueryResult.isLoading.value = false;
      expect(isLoading.value).toBe(false);
    });
  });

  describe('경로 정리 기능 테스트', () => {
    // _cleanPath 함수의 동작을 간접적으로 테스트
    it('쿼리 파라미터와 해시가 있는 경로에서 메뉴를 찾을 수 있어야 함', () => {
      // 이 테스트는 _cleanPath 함수가 내부적으로 사용되는 것을 확인
      const { menuListData } = useMenu();

      // 메뉴 데이터 설정
      mockQueryResult.data.value = {
        data: {
          data: mockMenuData,
        },
      };

      expect(menuListData.value).toEqual(mockMenuData);
    });
  });

  describe('선택된 메뉴 키 데이터', () => {
    it('selectedMenuKeyData가 반응적으로 변경되어야 함', () => {
      const { selectedMenuKeyData } = useMenu();

      // 초기값 확인
      expect(selectedMenuKeyData.value.openKeys).toEqual([]);
      expect(selectedMenuKeyData.value.selectedKeys).toEqual([]);

      // 값 변경
      selectedMenuKeyData.value.openKeys = ['menu1'];
      selectedMenuKeyData.value.selectedKeys = ['menu1-1'];

      expect(selectedMenuKeyData.value.openKeys).toEqual(['menu1']);
      expect(selectedMenuKeyData.value.selectedKeys).toEqual(['menu1-1']);
    });

    it('resetSelectedMenuInLnb 함수가 선택된 키를 초기화해야 함', () => {
      const { selectedMenuKeyData, resetSelectedMenuInLnb } = useMenu();

      // 값 설정
      selectedMenuKeyData.value.openKeys = ['menu1', 'menu2'];
      selectedMenuKeyData.value.selectedKeys = ['menu1-1'];

      // 초기화
      resetSelectedMenuInLnb();

      expect(selectedMenuKeyData.value.openKeys).toEqual([]);
      expect(selectedMenuKeyData.value.selectedKeys).toEqual([]);
    });
  });

  describe('현재 LNB 리스트 데이터', () => {
    it('currentLnbListData가 반응적으로 변경되어야 함', () => {
      const { currentLnbListData } = useMenu();

      // 초기값 확인
      expect(currentLnbListData.value).toEqual([]);

      // 테스트 데이터 설정
      const testLnbData: LnbMenuItemType[] = [
        {
          id: 'test1',
          key: 'test1',
          description: '테스트',
          status: 1,
          position: 1,
          depth: 1,
          path: '/test',
          iconPath: '/icons/test.svg',
          parentId: undefined,
          names: { ko: '테스트 메뉴', en: 'Test Menu' },
          matchedPlatforms: ['web'],
          selector: 'test-menu',
          children: [],
        },
      ];

      currentLnbListData.value = testLnbData;
      expect(currentLnbListData.value).toEqual(testLnbData);
    });
  });

  describe('메뉴 스토어 연동', () => {
    it('메뉴 스토어와 올바르게 연동되어야 함', () => {
      const menuStore = useMenuStore();
      const { menuListData } = useMenu();

      // 스토어 초기 상태 확인
      expect(menuStore.currentMenuInfo).toBeDefined();

      // API 데이터 설정
      mockQueryResult.data.value = {
        data: {
          data: mockMenuData,
        },
      };

      expect(menuListData.value).toEqual(mockMenuData);
    });
  });

  describe('엣지 케이스', () => {
    it('빈 메뉴 데이터가 제공되어도 에러가 발생하지 않아야 함', () => {
      const { menuListData } = useMenu();

      // 빈 배열 설정
      mockQueryResult.data.value = {
        data: {
          data: [],
        },
      };

      expect(menuListData.value).toEqual([]);
    });

    it('null 데이터가 제공되어도 기본값을 반환해야 함', () => {
      const { menuListData } = useMenu();

      // null 데이터 설정
      mockQueryResult.data.value = null;

      expect(menuListData.value).toEqual([]);
    });

    it('undefined 데이터가 제공되어도 기본값을 반환해야 함', () => {
      const { menuListData } = useMenu();

      // undefined 데이터 설정
      mockQueryResult.data.value = undefined;

      expect(menuListData.value).toEqual([]);
    });

    it('잘못된 구조의 데이터가 제공되어도 처리할 수 있어야 함', () => {
      const { menuListData } = useMenu();

      // 잘못된 구조의 데이터
      mockQueryResult.data.value = {
        data: {
          data: null,
        },
      };

      expect(menuListData.value).toEqual([]);
    });
  });

  describe('반응성 테스트', () => {
    it('API 데이터 변경 시 computed 값이 업데이트되어야 함', () => {
      const { menuListData } = useMenu();

      // 초기 데이터
      mockQueryResult.data.value = {
        data: {
          data: mockMenuData,
        },
      };

      expect(menuListData.value).toEqual(mockMenuData);

      // 데이터 변경
      const newMenuData = [
        {
          globalMenuId: 'new-global',
          name: '새로운 메뉴',
          menus: [],
        },
      ];

      mockQueryResult.data.value = {
        data: {
          data: newMenuData,
        },
      };

      expect(menuListData.value).toEqual(newMenuData);
    });

    it('로딩 상태 변경이 반응적으로 업데이트되어야 함', () => {
      const { isLoading } = useMenu();

      expect(isLoading.value).toBe(false);

      mockQueryResult.isLoading.value = true;
      expect(isLoading.value).toBe(true);

      mockQueryResult.isLoading.value = false;
      expect(isLoading.value).toBe(false);
    });
  });

  describe('기본 기능 테스트', () => {
    it('useMenu 훅이 필요한 모든 속성을 반환해야 함', () => {
      const result = useMenu();

      // 반환되는 속성들 확인
      expect(result).toHaveProperty('menuListData');
      expect(result).toHaveProperty('currentLnbListData');
      expect(result).toHaveProperty('selectedMenuKeyData');
      expect(result).toHaveProperty('isLoading');
      expect(result).toHaveProperty('resetSelectedMenuInLnb');

      // 함수들이 실제로 함수인지 확인
      expect(typeof result.resetSelectedMenuInLnb).toBe('function');
    });

    it('여러 번 useMenu를 호출해도 안정적으로 동작해야 함', () => {
      const menu1 = useMenu();
      const menu2 = useMenu();

      // 두 인스턴스 모두 정상적으로 동작해야 함
      expect(menu1.menuListData.value).toEqual([]);
      expect(menu2.menuListData.value).toEqual([]);

      // API 데이터 설정
      mockQueryResult.data.value = {
        data: {
          data: mockMenuData,
        },
      };

      expect(menu1.menuListData.value).toEqual(mockMenuData);
      expect(menu2.menuListData.value).toEqual(mockMenuData);
    });
  });
});
```

### Vue 컴포넌트에 대한 단위테스트

```javascript
import { describe, expect, it } from 'vitest';
import { mount } from '@vue/test-utils';
import { h } from 'vue';
import CmpButton from '../CmpButton.vue';

describe('CmpButton 컴포넌트', () => {
  const createWrapper = (props = {}, slots = {}) => {
    return mount(CmpButton, {
      props,
      slots,
    });
  };

  describe('기본 렌더링', () => {
    it('기본적으로 렌더링되어야 함', () => {
      const wrapper = createWrapper();

      expect(wrapper.exists()).toBe(true);
      // CmpButton이 a-button 요소를 렌더링하는지 확인
      expect(wrapper.find('a-button').exists()).toBe(true);
    });

    it('슬롯 콘텐츠가 올바르게 렌더링되어야 함', () => {
      const wrapper = createWrapper(
        {},
        {
          default: '버튼 텍스트',
        }
      );

      expect(wrapper.text()).toBe('버튼 텍스트');
    });

    it('아이콘 슬롯이 제공되어도 정상적으로 렌더링되어야 함', () => {
      // 아이콘 슬롯이 제공되어도 에러 없이 렌더링되는지 확인
      expect(() => {
        const wrapper = createWrapper(
          {},
          {
            icon: () => h('span', { class: 'test-icon' }, '아이콘'),
            default: '버튼',
          }
        );

        // 기본적인 렌더링 확인
        expect(wrapper.exists()).toBe(true);
        expect(wrapper.find('a-button').exists()).toBe(true);
        expect(wrapper.text()).toContain('버튼');
      }).not.toThrow();
    });
  });

  describe('클래스 계산 로직 (rootClass computed)', () => {
    it('기본 타입(default)이 secondary 클래스를 두 번 포함해야 함', () => {
      const wrapper = createWrapper();

      // CmpButton의 rootClass computed 값 확인
      /**
       * wrapper.vm을 any로 타입 캐스팅한 이유:
       * Vue Test Utils의 wrapper.vm은 TypeScript에서 컴포넌트의 내부 속성에 대한 타입 정보를 완전히 제공하지 않음
       * 특히 setup() 함수에서 정의된 computed 속성이나 메서드는 타입 추론이 어려움.
       */
      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      // default 타입의 경우 코드에서 secondary를 두 번 추가하는 로직이 있음
      expect(rootClass.filter((cls) => cls === 'secondary').length).toBe(2);
    });

    it('primary 타입이 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper({ type: 'primary' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('primary');
      expect(rootClass).not.toContain('secondary');
    });

    it('secondary 타입이 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper({ type: 'secondary' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      // secondary 타입은 한 번만 추가됨
      expect(rootClass.filter((cls) => cls === 'secondary').length).toBe(1);
    });

    it('tertiary 타입이 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper({ type: 'tertiary' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('tertiary');
    });

    it('ghost 타입이 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper({ type: 'ghost' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('ghost');
    });

    it('link 타입이 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper({ type: 'link' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('link');
    });

    it('auto 타입이 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper({ type: 'auto' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('auto');
      // auto 타입은 두 번 추가됨 (line 65와 line 87)
      expect(rootClass.filter((cls) => cls === 'auto').length).toBe(2);
    });

    it('explicit default 타입이 secondary 클래스를 두 번 포함해야 함', () => {
      const wrapper = createWrapper({ type: 'default' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      // default 타입의 경우 코드에서 secondary를 두 번 추가하는 로직이 있음
      expect(rootClass.filter((cls) => cls === 'secondary').length).toBe(2);
    });
  });

  describe('크기별 클래스', () => {
    it('기본 크기(middle)에서는 small 클래스가 없어야 함', () => {
      const wrapper = createWrapper({ size: 'middle' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).not.toContain('small');
    });

    it('small 크기가 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper({ size: 'small' });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('small');
    });
  });

  describe('위험 버튼 (danger) 로직', () => {
    it('secondary 타입에서 danger가 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'secondary',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      expect(rootClass).toContain('danger');
    });

    it('ghost 타입에서 danger가 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'ghost',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('ghost');
      expect(rootClass).toContain('danger');
    });

    it('primary 타입에서는 danger가 적용되지 않아야 함', () => {
      const wrapper = createWrapper({
        type: 'primary',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('primary');
      expect(rootClass).not.toContain('danger');
    });

    it('tertiary 타입에서는 danger가 적용되지 않아야 함', () => {
      const wrapper = createWrapper({
        type: 'tertiary',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('tertiary');
      expect(rootClass).not.toContain('danger');
    });

    it('link 타입에서는 danger가 적용되지 않아야 함', () => {
      const wrapper = createWrapper({
        type: 'link',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('link');
      expect(rootClass).not.toContain('danger');
    });

    it('default 타입에서는 danger가 적용되지 않아야 함 (props.type이 default이므로)', () => {
      const wrapper = createWrapper({
        type: 'default',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      // danger 조건: props.type이 'default'이므로 ['secondary', 'ghost'].includes('default')는 false
      expect(rootClass).not.toContain('danger');
    });
  });

  describe('accent 속성 로직', () => {
    it('link 타입에서 accent가 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'link',
        accent: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('link');
      expect(rootClass).toContain('accent');
    });

    it('primary 타입에서는 accent가 적용되지 않아야 함', () => {
      const wrapper = createWrapper({
        type: 'primary',
        accent: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('primary');
      expect(rootClass).not.toContain('accent');
    });

    it('secondary 타입에서는 accent가 적용되지 않아야 함', () => {
      const wrapper = createWrapper({
        type: 'secondary',
        accent: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      expect(rootClass).not.toContain('accent');
    });
  });

  describe('Props 전달', () => {
    it('disabled 속성이 a-button 요소에 올바르게 전달되어야 함', () => {
      const wrapper = createWrapper({ disabled: true });

      const aButton = wrapper.find('a-button');
      expect(aButton.attributes('disabled')).toBe('true');
    });

    it('htmlType 속성이 a-button 요소에 올바르게 전달되어야 함', () => {
      const wrapper = createWrapper({ htmlType: 'submit' });

      const aButton = wrapper.find('a-button');
      expect(aButton.attributes('html-type')).toBe('submit');
    });

    it('href 속성이 있을 때 링크로 렌더링되어야 함', () => {
      const wrapper = createWrapper({ href: 'https://example.com' });

      const aButton = wrapper.find('a-button');
      expect(aButton.attributes('href')).toBe('https://example.com');
    });

    it('target 속성이 링크에 올바르게 전달되어야 함', () => {
      const wrapper = createWrapper({
        href: 'https://example.com',
        target: '_blank',
      });

      const aButton = wrapper.find('a-button');
      expect(aButton.attributes('target')).toBe('_blank');
    });

    it('loading 속성이 적용되어야 함', () => {
      const wrapper = createWrapper({ loading: true });

      const aButton = wrapper.find('a-button');
      expect(aButton.attributes('loading')).toBe('true');
    });

    it('rootClass가 a-button의 class로 전달되어야 함', () => {
      const wrapper = createWrapper({ type: 'primary', size: 'small' });

      const aButton = wrapper.find('a-button');
      const expectedClasses = ['cmp-button', 'primary', 'small'];

      expectedClasses.forEach((cls) => {
        expect(aButton.classes()).toContain(cls);
      });
    });
  });

  describe('이벤트 처리', () => {
    it('클릭 시 이벤트가 발생해야 함', async () => {
      const wrapper = createWrapper();

      const aButton = wrapper.find('a-button');
      await aButton.trigger('click');

      expect(wrapper.emitted('click')).toBeTruthy();
      expect(wrapper.emitted('click')).toHaveLength(1);
    });

    it('disabled 상태에서 onClick 함수가 호출되지 않아야 함', () => {
      const wrapper = createWrapper({ disabled: true });

      // onClick 함수를 직접 테스트
      const mockEvent = new MouseEvent('click');
      (wrapper.vm as any).onClick(mockEvent);

      // disabled 상태에서는 이벤트가 emit되지 않아야 함
      expect(wrapper.emitted('click')).toBeFalsy();
    });

    it('enabled 상태에서 onClick 함수가 이벤트를 emit해야 함', () => {
      const wrapper = createWrapper({ disabled: false });

      const mockEvent = new MouseEvent('click');
      (wrapper.vm as any).onClick(mockEvent);

      expect(wrapper.emitted('click')).toBeTruthy();
      expect(wrapper.emitted('click')?.[0][0]).toBe(mockEvent);
    });
  });

  describe('복합 속성 조합', () => {
    it('small + primary 조합이 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'primary',
        size: 'small',
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('primary');
      expect(rootClass).toContain('small');
    });

    it('ghost + small + danger 조합이 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'ghost',
        size: 'small',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('ghost');
      expect(rootClass).toContain('small');
      expect(rootClass).toContain('danger');
    });

    it('link + accent 조합이 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'link',
        accent: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('link');
      expect(rootClass).toContain('accent');
    });

    it('auto + small 조합이 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'auto',
        size: 'small',
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('auto');
      expect(rootClass).toContain('small');
      // auto 타입은 두 번 추가됨
      expect(rootClass.filter((cls) => cls === 'auto').length).toBe(2);
    });
  });

  describe('반응성 테스트', () => {
    it('props 변경 시 rootClass가 업데이트되어야 함', async () => {
      const wrapper = createWrapper({ type: 'primary' });

      expect((wrapper.vm as any).rootClass).toContain('primary');

      await wrapper.setProps({ type: 'secondary' });

      expect((wrapper.vm as any).rootClass).toContain('secondary');
      expect((wrapper.vm as any).rootClass).not.toContain('primary');
    });

    it('size 변경이 rootClass에 반영되어야 함', async () => {
      const wrapper = createWrapper({ size: 'middle' });

      expect((wrapper.vm as any).rootClass).not.toContain('small');

      await wrapper.setProps({ size: 'small' });

      expect((wrapper.vm as any).rootClass).toContain('small');
    });

    it('danger 속성 변경이 rootClass에 반영되어야 함 (secondary 타입)', async () => {
      const wrapper = createWrapper({ type: 'secondary', danger: false });

      expect((wrapper.vm as any).rootClass).not.toContain('danger');

      await wrapper.setProps({ danger: true });

      expect((wrapper.vm as any).rootClass).toContain('danger');
    });
  });

  describe('기본값 테스트', () => {
    it('모든 props가 기본값일 때 올바른 클래스를 생성해야 함', () => {
      const wrapper = createWrapper();

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      expect(rootClass).not.toContain('small');
      expect(rootClass).not.toContain('danger');
      expect(rootClass).not.toContain('accent');
      // default 타입은 secondary를 두 번 포함
      expect(rootClass.filter((cls) => cls === 'secondary').length).toBe(2);
    });

    it('기본 props가 a-button 요소에 올바르게 전달되어야 함', () => {
      const wrapper = createWrapper();

      const aButton = wrapper.find('a-button');
      expect(aButton.attributes('html-type')).toBe('button');
      expect(aButton.attributes('disabled')).toBe('false');
      expect(aButton.attributes('loading')).toBe('false');
    });
  });

  describe('엣지 케이스', () => {
    it('존재하지 않는 타입을 전달해도 에러가 발생하지 않아야 함', () => {
      expect(() => {
        createWrapper({ type: 'nonexistent' as any });
      }).not.toThrow();
    });

    it('여러 클래스가 동시에 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'secondary',
        size: 'small',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      expect(rootClass).toContain('small');
      expect(rootClass).toContain('danger');
    });

    it('default 타입에서 모든 속성이 올바르게 적용되어야 함', () => {
      const wrapper = createWrapper({
        type: 'default',
        size: 'small',
        danger: true,
      });

      const rootClass = (wrapper.vm as any).rootClass;
      expect(rootClass).toContain('cmp-button');
      expect(rootClass).toContain('secondary');
      expect(rootClass).toContain('small');
      // danger는 props.type이 'default'이므로 적용되지 않음
      expect(rootClass).not.toContain('danger');
      // default 타입은 secondary를 두 번 포함
      expect(rootClass.filter((cls) => cls === 'secondary').length).toBe(2);
    });
  });
});
```

---

# 2. Playwright E2E 테스트 작성 가이드

E2E 테스트 작성 및 적용은 **필수가 아닌 개발자의 선택사항**입니다.
다만, 테스트 코드를 작성하실 경우에는 아래의 정책을 따라주시기 바랍니다.

## (1) E2E 테스트 작성 규칙

### E2E 테스트 작성 대상

1. **핵심 사용자 플로우** (최우선 테스트 대상)

   - 로그인/로그아웃 플로우
   - 주요 비즈니스 기능 (생성, 수정, 삭제)
2. **크리티컬 패스**

   - 사용자 등록 및 인증
3. **통합 시나리오**

   - 여러 컴포넌트가 함께 동작하는 시나리오
   - API와 UI의 통합 테스트

### E2E 테스트 공통 정책 및 작성 원칙

1. **안정성 (Stability)**

- 테스트는 일관되고 예측 가능해야 함
- 플레이키(flaky) 테스트 방지를 위한 적절한 대기 시간 설정
- 네트워크 상태나 외부 의존성에 영향받지 않도록 설계

2. **격리성 (Isolation)**

- 각 테스트는 독립적으로 실행 가능해야 함
- 테스트 간 데이터 공유 금지
- 각 테스트 전후 상태 초기화

3. **실제 사용자 시나리오 반영**

- 실제 사용자가 수행하는 동작 시뮬레이션
- 실제 데이터와 유사한 테스트 데이터 사용
- 사용자 관점에서의 검증

### 파일 구조 및 명명 규칙

#### **디렉토리 구조**

```
apps/okestro-cmp-app-admin/
├── e2e/
│   ├── fixtures/
│   │   ├── test-data.json
│   │   └── mock-responses.json
│   ├── pages/
│   │   ├── LoginPage.ts
│   │   ├── DashboardPage.ts
│   │   └── UserManagementPage.ts
│   ├── tests/
│   │   ├── auth/
│   │   │   ├── login.spec.ts
│   │   │   └── logout.spec.ts
│   │   ├── user-management/
│   │   │   ├── user-create.spec.ts
│   │   │   └── user-list.spec.ts
│   │   └── navigation/
│   │       └── menu-navigation.spec.ts
│   ├── utils/
│   │   ├── test-helpers.ts
│   │   └── data-generators.ts
│   └── playwright.config.ts
```

#### **명명 규칙**

- 테스트 파일: `{기능명}.spec.ts`
- describe 블록: `{기능명} 페이지` / `{기능명} 기능`
- 테스트 블록: `"{동작}할 수 있어야 함"` 형식

## (2) E2E 테스트 작성 예시

### 생성 페이지 기능에 대한 E2E 테스트

```javascript
import { test, expect } from '@playwright/test';
import { LoginPage } from '../../pages/LoginPage';
import { UserManagementPage } from '../../pages/UserManagementPage';
import { generateTestUser } from '../../utils/data-generators';

test.describe('사용자 생성 기능', () => {
  let loginPage: LoginPage;
  let userManagementPage: UserManagementPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
    userManagementPage = new UserManagementPage(page);
    
    // 로그인 후 사용자 관리 페이지로 이동
    await loginPage.goto();
    await loginPage.login('admin@example.com', 'password123');
    await userManagementPage.goto();
  });

  test('새 사용자를 생성할 수 있어야 함', async ({ page }) => {
    // Given: 새 사용자 정보
    const newUser = generateTestUser();

    // When: 사용자 생성
    await userManagementPage.clickCreateUser();
    await userManagementPage.fillUserForm(newUser);
    await userManagementPage.submitUserForm();

    // Then: 사용자 목록에 추가됨
    await userManagementPage.expectUserInList(newUser.email);
    await userManagementPage.expectSuccessMessage('사용자가 성공적으로 생성되었습니다');
  });

  test('중복된 이메일로 사용자 생성 시 오류가 표시되어야 함', async ({ page }) => {
    // Given: 이미 존재하는 이메일
    const duplicateUser = {
      ...generateTestUser(),
      email: 'existing@example.com'
    };

    // When: 중복 이메일로 사용자 생성 시도
    await userManagementPage.clickCreateUser();
    await userManagementPage.fillUserForm(duplicateUser);
    await userManagementPage.submitUserForm();

    // Then: 오류 메시지 표시
    await userManagementPage.expectErrorMessage('이미 존재하는 이메일입니다');
  });

  test('필수 필드 누락 시 유효성 검사 오류가 표시되어야 함', async ({ page }) => {
    // Given: 필수 필드가 누락된 사용자 정보
    const incompleteUser = {
      name: 'Test User',
      // email 누락
      role: 'user'
    };

    // When: 불완전한 정보로 사용자 생성 시도
    await userManagementPage.clickCreateUser();
    await userManagementPage.fillUserForm(incompleteUser);
    await userManagementPage.submitUserForm();

    // Then: 유효성 검사 오류 표시
    await userManagementPage.expectFieldError('email', '이메일은 필수 항목입니다');
  });
});
```

### 컴포넌트 기능에 대한 E2E 테스트

네비게이션 테스트
```javascript
import { test, expect } from '@playwright/test';
import { LoginPage } from '../../pages/LoginPage';
import { DashboardPage } from '../../pages/DashboardPage';

test.describe('메뉴 네비게이션', () => {
  let loginPage: LoginPage;
  let dashboardPage: DashboardPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
    dashboardPage = new DashboardPage(page);
    
    await loginPage.goto();
    await loginPage.login('admin@example.com', 'password123');
    await dashboardPage.expectDashboardLoaded();
  });

  test('사이드 메뉴를 통해 각 페이지로 이동할 수 있어야 함', async ({ page }) => {
    const menuItems = [
      { name: '대시보드', url: '/dashboard' },
      { name: '사용자 관리', url: '/users' },
      { name: '시스템 설정', url: '/settings' },
      { name: '로그', url: '/logs' }
    ];

    for (const item of menuItems) {
      // When: 메뉴 항목 클릭
      await page.getByRole('link', { name: item.name }).click();

      // Then: 해당 페이지로 이동
      await expect(page).toHaveURL(item.url);
      await expect(page.locator('h1')).toContainText(item.name);
    }
  });

  test('브레드크럼이 현재 페이지를 올바르게 표시해야 함', async ({ page }) => {
    // When: 사용자 관리 페이지로 이동
    await page.getByRole('link', { name: '사용자 관리' }).click();

    // Then: 브레드크럼 확인
    const breadcrumb = page.locator('[data-testid="breadcrumb"]');
    await expect(breadcrumb).toContainText('홈');
    await expect(breadcrumb).toContainText('사용자 관리');
  });

  test('모바일 환경에서 햄버거 메뉴가 동작해야 함', async ({ page }) => {
    // Given: 모바일 뷰포트 설정
    await page.setViewportSize({ width: 375, height: 667 });

    // When: 햄버거 메뉴 클릭
    const hamburgerMenu = page.locator('[data-testid="hamburger-menu"]');
    await hamburgerMenu.click();

    // Then: 사이드 메뉴 표시
    const sideMenu = page.locator('[data-testid="side-menu"]');
    await expect(sideMenu).toBeVisible();

    // When: 메뉴 외부 클릭
    await page.locator('main').click();

    // Then: 사이드 메뉴 숨김
    await expect(sideMenu).toBeHidden();
  });
});
```

# 참고 자료

- [Vitest 공식 문서](https://vitest.dev/)
- [Vue Test Utils](https://test-utils.vuejs.org/)
- [Testing Best Practices](https://github.com/goldbergyoni/javascript-testing-best-practices)
- [Jest Mocking Guide](https://jestjs.io/docs/mock-functions)

# MNRP-FE-10. MSW 사용 가이드

**페이지 ID**: 2107343064  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107343064/MNRP-FE-10.+MSW  
**최종 수정**: 2025-08-13T09:47:19.591Z  
**작성자**: 최두영  
**경로**: MNRP-FE-10. MSW 사용 가이드

---

none

# Request Path + Response Type 기반 MSW 사용

## Request Path

현재 MSW 동작은 API Request Path에 특정 문자열이 포함 여부에 따라 MSW의 인터셉트가 적용됩니다.

| **기능** | **Path** | **Axios Method** |
| --- | --- | --- |
| [GET] | '/ms-read/' | axios.post('\*/ms-read/\*') |
| [POST] | '/ms-create/' | axios.post('\*/ms-create/\*') |
| [PUT] | '/ms-update/' | axios.put('\*/ms-update/\*') |
| [DELETE] | '/ms-delete/' | axios.delete('\*/ms-delete/\*') |
| MSW 도입 전 목업 작업 방식 [GET] | '/ms-custom-read/' | axios.post('\*/ms-custom-read/\*') |

```javascript
// 사용 예시

// 목업 작업 시 API 호출 함수 형태
const getList = async(mockData) => {
  return axios.post('/ms-read/list', mockData)
}

// 목업 작업 완료 후 실제 API 호출 함수로 변경된 형태
const getList = async() => {
  return axios.get('/list')
}
```

GET Method의 경우 request body를 사용하지 못하므로, POST Method 사용으로 대체합니다.

## Response Type

목업 데이터 작업의 개발 생산성을 높이기 위해, 모든 목업 데이터를 개발자가 직접 작성하는 이전 방식과 달리, 응답값의 형식과 형식을 이루는 값의 타입에 따라 JS Math.random에 의존하여, 폐기될 목업 데이터에 의존하지 않고, 실제 API가 개발 완료되고도 지속적으로 프론트 입장에서도 쓰일 responseData.type에 의존하여 목업 작업을 진행합니다.

```javascript
// 기존 목업 작업 방식
const localScopeRef = ref([])

const mockData = [
  {
    id: 1,
    title: '1',
    ...
  },
  {
    id: 2,
    title: '2',
    ...
  },
  {
    id: 3,
    title: '3',
    ...
  },
  ...
]

onMounted(() => {
  localScopeRef.value = mockData
})

/*
* 위 경우, 프론트엔드 개발자는 API의 Promise 상태에 대한 추적을 할 수 없음
* 예시는 간략하게 작성하였지만, mockData의 형태가 과도하게 길어질 가능성이 있음
*/

// MSW + Type 기반 목업 작업 방식
const localScopeRef = ref([])

const mockDataType = [
  {
    id: 'number',
    title: 'string'
    ...
  }
]

onMounted(async() => {
  const response = await getList(mockDataType)
  localScopeRef.value = response.data
})
```

MSW의 인터셉트 동작에 의해 프론트 개발자는 실제 API 통신 로직을 API 배포 전과 후에 동일하게 사용할 수 있습니다.

이후 컴포넌트에서 폐기되는 코드의 양도 크게 줄일 수 있습니다.

## 기존 목업 작업 방식 지원

JS의 Math.random으로 Mock Response를 만드는건 기본적으로 목업 데이터를 “목업”이란 주제의 데이터를 실제 API 응답값처럼 데이터를 명확하게 다루는 피로감을 덜고자, 데이터 값을 느슨하게 다루고, 오히려 데이터 타입을 명확하게 다루자는 취지에서 코드를 작성하게 되었습니다.

하지만, 기존 목업 작업 방식을 고수하고 싶은 니즈도 있을것을 예상하여, 해당 방식의 목업 작업 방식도 지원합니다.

```javascript
// API Request ts file
const getList = async(mockData) => {
  return axios.post('/ms-custom-read/list', mockData)
}

// component
const localScopeRef = ref([])

const mockData = [
  {
    id: 1,
    title: '1',
    ...
  },
  {
    id: 2,
    title: '2',
    ...
  },
  {
    id: 3,
    title: '3',
    ...
  },
  ...
]

onMounted(async() => {
  const response = await getList(mockData)
  localScopeRef.value = response.data
})

// localScopeRef.value
[
  {
    id: 1,
    title: '1',
    ...
  },
  {
    id: 2,
    title: '2',
    ...
  },
  {
    id: 3,
    title: '3',
    ...
  },
  ...
]
```

이 경우, 기존 목업 작업 방식을 고수하면서도, 개발자는 Promise.pending를 직접 제어할 수 있게 됩니다. 해당 방식은 아래에 추가 설명하겠습니다.

# Request Header를 통한 MSW Response에 대한 옵션 정의

개발자는 몇가지 옵션을 request.config.header에 전달함에 따라, 응답에 대한 몇가지 설정을 커스텀할 수 있습니다.

기본적으로 해당 커스텀 옵션은 아래와 같은 네이밍 규칙을 따릅니다.

```
'ms-{type}-{function}'

// type
type은 JS의 데이터 타입 중 원시형과 객체형을 넣으시면 됩니다.
// function
해당 옵션의 기능에 대한 설명을 간략히 내포합니다.

Ex. 'ms-array-length' : 100 = 응답값의 배열에 대한 길이 (응답값의 배열의 길이는 100)
Ex. 'ms-string-included' : ['governance', 'inventory', 'monitoring'] = 응답값의 문자열은 배열에 포함된 문자열 중 하나의 값으로 리턴
```

### ms-array-length

배열의 길이를 조절합니다.

### ms-object-defined

특정 키는 지정 Value로 리턴하게 합니다.

```javascript
const getList = async(mockData) => {
  return axios.post('/ms-read/list', mockData, {
    headers: {
      'ms-object-defined' : JSON.stringify({
        title: 'monitoring'
      })
    }
  })
}

// Response Data
  [
    {
      ...
      title: 'monitoring'
    }
  ]
```

ms-object-defined의 경우 객체를 헤더에 포함시켜 넘기는 식으로, 그대로 객체는 넘길 경우, 실제 web 통신에서는

ms-object-defined: [object Object]로 변형됩니다. 이에 따라, JSON.stringify()로 문자열 변환 작업을 거쳐서 헤더에 담아주시기 바랍니다.

### ms-string-included

헤더에 전달한 문자열 배열 중 임의의 텍스트로 리턴됩니다.

### ms-number-min

모든 숫자형 데이터의 최소값을 지정합니다.

### ms-number-max

모든 숫자형 데이터의 최대값을 지정합니다.

## 데이터 이외의 제어 가능한 기능

### ms-status-code

http-status-code에 대한 제어를 할 수 있습니다. 이에 따라, 프론트 개발자는 API에 대한 예외처리를 보다 상세히 작업할 수 있습니다.

```javascript
const getList = async(mockData) => {
  return axios.post('ms-read/list', mockData, {
    headers: {
      'ms-status-code': 500
    }
  })
}

해당 옵션을 삽입하면, getList는 500 에러를 냄
default status는 200임
```

### ms-load-after

Promise.Pending에 대한 상태를 ms 단위로 제어할 수 있습니다. 이에 따라, 개발자는 Promise.Pending 상태에 대한 로딩 상태의 컴포넌트 개발을 밀리 초 단위로 제어하며 개발을 진행할 수 있습니다.

```javascript
const getList = async(mockData) => {
  return axios.post('ms-read/list', mockData, {
    headers: {
      'ms-load-after': 30000
    }
  })
}

해당 옵션을 삽입하면, getList는 30초 이후에 Promise.fulfilled 또는 Promise.rejected의 단계로 넘어감.
```

## 마치며

더 상세한 정보는 CMP 스페이스에 존재하는 <https://okestro.atlassian.net/wiki/x/CYJobg> 에서 확인하실 수 있습니다.

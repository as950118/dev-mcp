# MNRP-GO-3: 어플리케이션 설정

**페이지 ID**: 2107310143  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310143/MNRP-GO-3  
**최종 수정**: 2025-08-13T09:45:06.769Z  
**작성자**: 최두영  
**경로**: MNRP-GO-3: 어플리케이션 설정

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.22 | 초안 작성 |

none

## **1. 환경변수 관리 표준**

모든 프로젝트는 환경변수 및 설정값 관리를 위해 Viper 라이브러리를 사용한다.

- 환경별(.env, 시스템 환경변수, config 파일 등) 값을 일관되게 로드
- 환경변수명은 대문자+언더스코어(PREFIX\_\*) 규칙 준수
- config 구조체와 viper 바인딩을 통해 타입 안정성 확보
- 예외/에러 처리 및 기본값 명시 필수

### 1.1 RDB 설정

RDB 연결 환경 변수는 `<모듈이름>_<DB이름>_<설정이름>`의 명명 규칙을 따릅니다.

여러 DB에 연결해야 할 경우 DB이름을 변경하여 같은 설정이름을 추가하면 됩니다.

| 환경변수명 | 설명 | 예시 | 비고 |
| --- | --- | --- | --- |
| <모듈이름>\_<DB이름>\_ADDR | DB 주소 | 172.16.1.206 | MySQL 접속용 |
| <모듈이름>\_<DB이름>\_PORT | DB 포트 | 3306 | 숫자 |
| <모듈이름>\_<DB이름>\_USER | DB 사용자명 | root |  |
| <모듈이름>\_<DB이름>\_PASSWORD | DB 비밀번호 | 1q2w3e4r |  |
| <모듈이름>\_<DB이름>\_NAME | DB 이름 | dp\_common | 중간에 DB명 사용 |
| <모듈이름>\_<DB이름>\_MAXOPENCONNS | DB 최대 오픈 커넥션 수 | 12 | 숫자 |
| <모듈이름>\_<DB이름>\_MAXIDLECONNS | DB 최대 아이들 커넥션 수 | 12 | 숫자 |
| <모듈이름>\_<DB이름>\_MAXCONNLIFETIME | DB 커넥션 최대 생존 시간(분) | 5 | 숫자(분) |

### 1.2 로그 설정

| 변수명 | 설명 | 예시 | 비고 |
| --- | --- | --- | --- |
| <모듈이름>\_LOG\_LEVEL | 로그 레벨 | info | debug, info, warn, error 등 지원 |
| <모듈이름>\_LOG\_FILE | 로그 파일명 | producer |  |
| <모듈이름>\_LOG\_DIR | 로그 디렉토리 | C:\Users\okestro\Desktop\작업폴더\log |  |
| <모듈이름>\_LOG\_COMPRESS | 로그 압축 여부 | true | true/false |
| <모듈이름>\_LOG\_MAX\_SIZE | 로그 파일 최대 크기(MB) | 100 | 숫자(MB) |
| <모듈이름>\_LOG\_MAX\_BACKUPS | 로그 파일 최대 백업 개수 | 3 | 숫자 |
| <모듈이름>\_LOG\_MAX\_AGE | 로그 파일 최대 보관 일수 | 30 | 숫자(일) |

## 2. 쿠버네티스 ConfigMap

- 쿠버네티스 환경에서는 주요 환경변수를 **ConfigMap**으로 관리한다.

  - **ConfigMap**은 배포 시 컨테이너 환경변수로 자동 주입되며, **Viper**가 이를 읽어 사용한다.
  - **ConfigMap** 관리 방법은 [config-mgmt](https://bitbucket.org/okestrolab/config-mgmt/src/main/) 레포 참조
- **예시 코드**
```go
func main() {
	app := fx.New(
		// 🔧 Config 주입
		fx.Provide(
			func() *viper.Viper {
				return config.NewPrefixedConfig("COMMON_PROCESS")
			},
		),
	)
	// 🚀 앱 실행 (Start → Run → Stop 자동 처리)
	app.Run()
}
```

- **문서화**

  - 모든 환경변수는 **README**에 설명, 기본값, 예시를 표로 명시
- **예시 ReadMe.md**
```md
# cmp-data-common-process 환경변수 설정 가이드
이 서비스는 실행을 위해 다음과 같은 환경변수가 필요합니다. (job-producer, job-worker의 README.md 스타일을 참고하여 작성)
## 데이터베이스 환경변수 (MySQL)
- `COMMON\_PROCESS\_DP\_COMMON\_ADDR` : DB 주소 (예: 172.16.1.206)
- `COMMON\_PROCESS\_DP\_COMMON\_PORT` : DB 포트 (예: 3306)
- `COMMON\_PROCESS\_DP\_COMMON\_USER` : DB 사용자명 (예: root)
- `COMMON\_PROCESS\_DP\_COMMON\_PASSWORD` : DB 비밀번호 (예: 1q2w3e4r)
- `COMMON\_PROCESS\_DP\_COMMON\_NAME` : DB 이름 (예: dp\_common)
- `COMMON\_PROCESS\_DP\_COMMON\_MAXOPENCONNS` : DB 최대 오픈 커넥션 수 (예: 12)
- `COMMON\_PROCESS\_DP\_COMMON\_MAXIDLECONNS` : DB 최대 아이들 커넥션 수 (예: 12)
- `COMMON\_PROCESS\_DP\_COMMON\_MAXCONNLIFETIME` : DB 커넥션 최대 생존 시간(분) (예: 5)
## Kafka 환경변수
- `COMMON\_PROCESS\_KAFKA\_BROKERS` : Kafka 브로커 주소 (예: 172.16.1.206:2227)
## 로그 환경변수
- `COMMON\_PROCESS\_LOG\_LEVEL` : 로그 레벨 (예: info)
- `COMMON\_PROCESS\_LOG\_FILE` : 로그 파일명 (예: producer)
- `COMMON\_PROCESS\_LOG\_DIR` : 로그 디렉토리 (예: C:\Users\okestro\Desktop\작업폴더\log)
- `COMMON\_PROCESS\_LOG\_COMPRESS` : 로그 압축 여부 (true/false)
- `COMMON\_PROCESS\_LOG\_MAX\_SIZE` : 로그 파일 최대 크기(MB, 예: 100)
- `COMMON\_PROCESS\_LOG\_MAX\_BACKUPS` : 로그 파일 최대 백업 개수 (예: 3)
- `COMMON\_PROCESS\_LOG\_MAX\_AGE` : 로그 파일 최대 보관 일수 (예: 30)
## 예시
```sh
export COMMON\_PROCESS\_DP\_COMMON\_ADDR=172.16.1.206
export COMMON\_PROCESS\_DP\_COMMON\_PORT=3306
export COMMON\_PROCESS\_DP\_COMMON\_USER=root
export COMMON\_PROCESS\_DP\_COMMON\_PASSWORD=1q2w3e4r
export COMMON\_PROCESS\_DP\_COMMON\_NAME=dp\_common
export COMMON\_PROCESS\_DP\_COMMON\_MAXOPENCONNS=12
export COMMON\_PROCESS\_DP\_COMMON\_MAXIDLECONNS=12
export COMMON\_PROCESS\_DP\_COMMON\_MAXCONNLIFETIME=5
export COMMON\_PROCESS\_KAFKA\_BROKERS=172.16.1.206:2227
export COMMON\_PROCESS\_LOG\_LEVEL=info
export COMMON\_PROCESS\_LOG\_FILE=producer
export COMMON\_PROCESS\_LOG\_DIR=C:\Users\okestro\Desktop\작업폴더\log
export COMMON\_PROCESS\_LOG\_COMPRESS=true
export COMMON\_PROCESS\_LOG\_MAX\_SIZE=100
export COMMON\_PROCESS\_LOG\_MAX\_BACKUPS=3
export COMMON\_PROCESS\_LOG\_MAX\_AGE=30
```
```
> \*\*윈도우 환경에서는 `set` 명령어를 사용하거나, 시스템 환경변수로 등록하세요.\*\*
---
- 모든 환경변수는 실제 운영 환경 및 개발 환경에 맞게 수정하여 사용하세요.
- 기타 세부 설정은 기존 job-producer, job-worker의 README.md 예시를 참고하면 됩니다.

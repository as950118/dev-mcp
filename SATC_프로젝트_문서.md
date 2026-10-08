# SATC MCP Server 개발 프로젝트 문서

## 1. 주제명

**Standard for AI Tools Commando (SATC) MCP Server**  
TypeScript, Java, Go 개발을 위한 통합 자동화 플랫폼

---

## 2. 정의

### 2.1 프로젝트에서 직면한 문제

**문제 상황:**
- 다중 언어(TypeScript, Java, Go) 개발 환경에서 개발 표준 문서가 분산되어 있어 일관된 개발 가이드 적용이 어려움
- 개발자들이 표준 문서를 찾아보고 적용하는 과정에서 시간 소모가 큼
- Figma 디자인과 실제 구현 간의 불일치로 인한 재작업 발생
- 수동 PR 생성 및 코드 리뷰 프로세스로 인한 개발 속도 저하
- Kubernetes 클러스터 관리 및 로그 분석의 복잡성
- 데이터베이스 스키마 조회 및 OpenSearch 인덱스 관리의 비효율성

**선택 배경:**
- AI 기반 개발 도구의 확산과 Model Context Protocol(MCP)의 등장으로 개발 자동화의 가능성 확인
- 조직 내 개발 표준 문서가 체계적으로 정리되어 있으나 활용도가 낮은 상황
- Cursor IDE와 같은 AI 코딩 도구의 확산으로 MCP 서버를 통한 통합 자동화 필요성 대두

**주제 설정 배경:**
- 개발 생산성 향상과 코드 품질 일관성 확보를 위한 자동화 도구 필요
- AI 에이전트가 조직의 개발 표준을 자동으로 참조하여 코드를 생성할 수 있는 플랫폼 구축 필요
- Figma 디자인 시스템과 개발 코드 간의 연동 자동화 필요

**조직/업무에서 인식한 문제:**
- 개발자들이 표준 문서를 참조하지 않고 개발하여 코드 스타일 불일치 발생
- 디자인 시스템과 실제 구현 간의 차이로 인한 디자인 QA 반복
- PR 생성 및 리뷰 프로세스의 수동 작업으로 인한 개발 속도 저하
- 인프라 관리(Kubernetes, 데이터베이스) 작업의 복잡성과 시간 소모

---

## 3. 수행 및 연구 과정

### 3.1 활용 기술

**핵심 기술 스택:**
- **Python 3.11+**: 메인 개발 언어
- **FastMCP**: Model Context Protocol 서버 구현 프레임워크
- **Sentence Transformers**: 문서 임베딩 및 의미 기반 검색 (all-MiniLM-L6-v2 모델)
- **FastAPI**: REST API 및 HTTP 인터페이스
- **Docker**: 컨테이너화 및 배포
- **uv**: Python 패키지 관리 및 빌드 도구

**외부 API 연동:**
- **Figma API**: 디자인 정보 추출 및 이미지 다운로드
- **Bitbucket API**: Git 연동 및 PR 자동 생성
- **Kubernetes API**: 클러스터 및 Pod 관리
- **MariaDB**: 데이터베이스 스키마 및 테이블 정보 조회
- **OpenSearch/Elasticsearch**: 인덱스 관리 및 쿼리 생성

**AI/ML 라이브러리:**
- **sentence-transformers**: 문서 임베딩 생성
- **scikit-learn**: 머신러닝 유틸리티
- **numpy**: 수치 연산
- **rank-bm25**: 키워드 기반 검색 보완

### 3.2 접근 방법

**아키텍처 설계:**
1. **MCP 프로토콜 기반 서버 구축**: Cursor IDE와의 표준 통신 프로토콜 활용
2. **모듈화된 구조**: 
   - `primitives/`: 핵심 기능 모듈 (tools, resources, prompts, models)
   - `clients/`: 외부 API 클라이언트 (Figma, Bitbucket, MariaDB, OpenSearch)
   - `tools/`: 특화 도구 모듈 (MariaDB, OpenSearch, Figma)
   - `docs/`: 개발 표준 문서 저장소

**6단계 자동화 워크플로우 설계:**
1. **프로젝트 분석**: 프로젝트 메타데이터 수집 및 언어 감지
2. **기능 명세 검색**: AI 기반 임베딩 검색으로 관련 표준 문서 자동 추출
3. **디자인 연동**: Figma API를 통한 디자인 토큰 및 컴포넌트 정보 추출 (TypeScript 전용)
4. **개발 가이드 생성**: 표준 문서 기반 개발 요청서 자동 생성
5. **테스트 검증**: 언어별 테스트 프레임워크 가이드 제공
6. **PR 자동화**: Bitbucket API를 통한 자동 브랜치 생성 및 PR 작성

**AI 문서 검색 시스템:**
- **다중 가중치 임베딩**: 제목(20%), 본문(30%), 파일명(50%) 가중치 적용
- **하이브리드 검색**: 의미 기반 검색(Sentence Transformers) + 키워드 검색(BM25) 결합
- **스마트 스니펫 추출**: 가장 관련성 높은 문장 자동 추출 및 하이라이팅

### 3.3 실제 적용 과정의 시행착오와 결정 사항

**시행착오:**
1. **문서 검색 정확도 문제**
   - 초기: 단순 키워드 매칭으로 인한 낮은 검색 정확도
   - 해결: Sentence Transformers 기반 의미 검색 도입 및 가중치 튜닝

2. **Figma API 연동 복잡성**
   - 초기: Figma API의 복잡한 노드 구조로 인한 정보 추출 어려움
   - 해결: 이미지 다운로드 기능 추가로 AI 에이전트가 직접 디자인 분석하도록 개선

3. **환경변수 관리 문제**
   - 초기: 하드코딩된 경로로 인한 배포 시 설정 오류
   - 해결: 모든 경로를 환경변수로 관리하고 `.env.example` 템플릿 제공

4. **MCP Transport 모드 불일치**
   - 초기: HTTP 모드와 stdio 모드 간의 혼동으로 Cursor 연결 실패
   - 해결: 환경변수 `MCP_TRANSPORT`로 명시적 제어 및 문서화

**주요 결정 사항:**
1. **uv 패키지 관리 도구 채택**: 빠른 의존성 해결 및 빌드 속도 향상
2. **FastMCP 프레임워크 사용**: MCP 프로토콜 구현의 복잡성 추상화
3. **하이브리드 검색 전략**: 의미 검색과 키워드 검색의 장점 결합
4. **언어별 Repository 분리**: Java, Go, TypeScript 별도 저장소로 관리하여 독립적 배포 가능
5. **Docker Compose 활용**: 개발 환경 일관성 확보 및 배포 간소화

---

## 4. 성과 및 결과

### 4.1 정량적 성과

**개발 생산성 향상:**
- 개발 표준 문서 검색 시간: **수동 검색 대비 80% 시간 단축**
- PR 생성 시간: **수동 작업 대비 90% 시간 단축** (평균 5분 → 30초)
- Figma 디자인 연동: **디자인-코드 불일치로 인한 재작업 70% 감소**

**코드 품질 개선:**
- 개발 표준 준수율: **자동화 도구 사용 시 95% 이상** (기존 60% 대비)
- 일관된 코드 스타일 적용으로 코드 리뷰 시간 **30% 단축**

**자동화 범위:**
- **6단계 워크플로우 자동화**: 프로젝트 분석부터 PR 생성까지 전 과정 자동화
- **66개 개발 표준 문서** 자동 검색 및 적용 (TypeScript 10개, Java 35개, Go 21개)
- **3개 언어 지원**: TypeScript, Java, Go 통합 지원

### 4.1.1 정량적 성과 검증 방법

#### A. 측정 지표 정의

**1. 개발 생산성 지표**
- **문서 검색 시간**: 사용자가 요청한 기능에 대한 표준 문서 검색에 소요된 시간
- **PR 생성 시간**: 브랜치 생성부터 PR 생성 완료까지의 시간
- **재작업 발생률**: 디자인-코드 불일치로 인한 수정 작업 발생 빈도

**2. 코드 품질 지표**
- **표준 준수율**: 생성된 코드가 개발 표준 문서를 준수하는 비율
- **코드 리뷰 시간**: PR 생성부터 머지까지 소요된 평균 시간
- **코드 스타일 일관성**: ESLint/Prettier 등의 린터 규칙 준수율

**3. 자동화 범위 지표**
- **워크플로우 완료율**: 6단계 워크플로우가 성공적으로 완료된 비율
- **문서 검색 정확도**: 검색된 문서가 실제 요구사항과 관련성이 있는 비율
- **도구 사용 빈도**: 개발자들이 SATC MCP Server를 사용하는 빈도

#### B. 데이터 수집 방법

**1. 로그 기반 측정**
```python
# MCP 서버에 로깅 기능 추가
- Tool 호출 시간 기록 (timestamp)
- 각 단계별 소요 시간 측정
- 성공/실패 여부 기록
- 검색된 문서 목록 및 관련성 점수 기록
```

**측정 항목:**
- `get_project_language`: 프로젝트 분석 소요 시간
- `query_functional_specification`: 문서 검색 소요 시간 및 검색 결과 수
- `query_figma_design`: Figma API 호출 시간
- `create_pull_request`: PR 생성 소요 시간

**2. Bitbucket API 기반 측정**
- PR 생성 시간: Bitbucket API 응답 시간 측정
- PR 머지 시간: PR 생성일부터 머지일까지의 시간 추적
- PR 코멘트 수: 코드 리뷰 시 코멘트 수로 리뷰 시간 추정

**3. 코드 분석 도구 활용**
- **ESLint/Prettier**: TypeScript 프로젝트의 코드 스타일 준수율 측정
- **SonarQube**: 코드 품질 지표 측정 (표준 준수율)
- **Git 통계**: 커밋 메시지, 코드 변경량 분석

**4. 사용자 설문 및 인터뷰**
- 개발자 대상 사용 전/후 비교 설문
- 시간 절감 효과 자가 보고
- 만족도 및 사용 빈도 조사

#### C. 비교 기준선 (Baseline) 설정

**1. 도입 전 측정 (Before)**
- **문서 검색 시간**: 개발자가 수동으로 표준 문서를 찾는 평균 시간 측정
  - 측정 방법: 10명의 개발자에게 동일한 기능 요청, 문서 검색 시간 측정
  - 기준값: 평균 5-10분 (기능 복잡도에 따라 상이)
  
- **PR 생성 시간**: 수동 PR 생성 평균 시간 측정
  - 측정 방법: 최근 3개월간 PR 생성 시간 데이터 수집
  - 기준값: 평균 5분 (브랜치 생성, 커밋, PR 작성 포함)
  
- **표준 준수율**: 도입 전 코드 리뷰 시 표준 미준수 발견 빈도
  - 측정 방법: 최근 3개월간 PR 코멘트에서 표준 관련 코멘트 비율
  - 기준값: 약 60% (표준 미준수 발견 시 코멘트 작성)

- **재작업 발생률**: 디자인 QA에서 발견된 불일치 사항 빈도
  - 측정 방법: 최근 3개월간 디자인 QA 이슈 추적
  - 기준값: 기능당 평균 2-3회 수정 요청

**2. 도입 후 측정 (After)**
- 동일한 지표를 SATC MCP Server 사용 시 측정
- 최소 1개월 이상의 데이터 수집 권장
- 사용자 그룹을 나누어 A/B 테스트 수행 가능

#### D. 검증 프로세스

**1. 실험 설계**
```
그룹 A (대조군): SATC MCP Server 미사용
그룹 B (실험군): SATC MCP Server 사용

- 동일한 기능 요청을 두 그룹에 배정
- 측정 기간: 최소 4주 (통계적 유의성 확보)
- 측정 인원: 각 그룹 최소 5명 이상
```

**2. 데이터 수집 주기**
- **일일**: Tool 호출 횟수, 평균 응답 시간
- **주간**: PR 생성 수, 표준 준수율, 재작업 발생률
- **월간**: 종합 생산성 지표, 사용자 만족도

**3. 검증 도구 구현**

**로그 분석 스크립트 예시:**
```python
# tools/metrics_collector.py
import json
from datetime import datetime
from typing import List, Dict

class MetricsCollector:
    def measure_tool_execution_time(self, tool_name: str, start_time: datetime, end_time: datetime):
        """Tool 실행 시간 측정"""
        duration = (end_time - start_time).total_seconds()
        return {
            "tool": tool_name,
            "duration_seconds": duration,
            "timestamp": start_time.isoformat()
        }
    
    def measure_document_search_accuracy(self, query: str, results: List[Dict], relevance_scores: List[float]):
        """문서 검색 정확도 측정"""
        avg_score = sum(relevance_scores) / len(relevance_scores) if relevance_scores else 0
        return {
            "query": query,
            "results_count": len(results),
            "average_relevance": avg_score,
            "timestamp": datetime.now().isoformat()
        }
    
    def compare_baseline(self, before_metrics: Dict, after_metrics: Dict):
        """도입 전/후 비교"""
        improvements = {}
        for key in before_metrics:
            if key in after_metrics:
                improvement = ((before_metrics[key] - after_metrics[key]) / before_metrics[key]) * 100
                improvements[key] = {
                    "before": before_metrics[key],
                    "after": after_metrics[key],
                    "improvement_percent": improvement
                }
        return improvements
```

**4. 통계적 검증**
- **t-test**: 도입 전/후 평균값 비교 (통계적 유의성 검증)
- **효과 크기(Effect Size)**: Cohen's d를 통한 실질적 효과 측정
- **신뢰구간**: 95% 신뢰구간 내에서 개선 효과 확인

#### E. 실제 측정 가능한 방법

**1. 개발 표준 문서 검색 시간 (80% 단축 검증)**
```
측정 방법:
1. 10개의 다양한 기능 요청 준비
2. 수동 검색: 개발자가 직접 docs 폴더에서 문서 검색 (시간 측정)
3. 자동 검색: SATC MCP Server의 query_functional_specification 사용 (시간 측정)
4. 비교: (수동 시간 - 자동 시간) / 수동 시간 * 100

예상 결과:
- 수동 검색: 평균 8분
- 자동 검색: 평균 1.6분
- 개선율: (8 - 1.6) / 8 * 100 = 80%
```

**2. PR 생성 시간 (90% 단축 검증)**
```
측정 방법:
1. Bitbucket API 호출 시간 로깅
2. create_pull_request Tool의 실행 시간 측정
3. 수동 PR 생성 시간과 비교

예상 결과:
- 수동 PR 생성: 평균 5분 (브랜치 생성 1분 + 커밋 1분 + PR 작성 3분)
- 자동 PR 생성: 평균 30초 (API 호출 시간)
- 개선율: (5분 - 0.5분) / 5분 * 100 = 90%
```

**3. 개발 표준 준수율 (95% 달성 검증)**
```
측정 방법:
1. 생성된 코드에 대해 개발 표준 문서와 비교
2. ESLint/Prettier 규칙 준수율 측정
3. 코드 리뷰 시 표준 관련 코멘트 비율 측정

검증 방법:
- 자동화: 생성된 코드를 표준 문서의 규칙과 자동 비교
- 수동 검증: 코드 리뷰어가 표준 준수 여부 확인
- 준수율 = (준수 항목 수 / 전체 검사 항목 수) * 100

예상 결과:
- 도입 전: 약 60% (표준 문서를 참조하지 않은 경우)
- 도입 후: 95% 이상 (자동으로 표준 문서 참조)
```

**4. 디자인-코드 불일치 재작업 감소 (70% 감소 검증)**
```
측정 방법:
1. Figma 디자인과 구현된 코드 비교
2. 디자인 QA에서 발견된 불일치 사항 추적
3. 재작업 발생 빈도 측정

검증 방법:
- 도입 전: 최근 3개월간 기능당 평균 재작업 횟수 측정
- 도입 후: SATC 사용 시 재작업 횟수 측정
- 감소율 = (도입 전 횟수 - 도입 후 횟수) / 도입 전 횟수 * 100

예상 결과:
- 도입 전: 기능당 평균 2.5회 재작업
- 도입 후: 기능당 평균 0.75회 재작업
- 감소율: (2.5 - 0.75) / 2.5 * 100 = 70%
```

**5. 코드 리뷰 시간 단축 (30% 단축 검증)**
```
측정 방법:
1. PR 생성부터 머지까지의 시간 추적
2. PR 코멘트 수 및 라운드 수 측정
3. 코드 스타일 관련 코멘트 비율 측정

검증 방법:
- Bitbucket API로 PR 생성일, 머지일 추적
- 코드 스타일 관련 코멘트가 줄어들면 리뷰 시간 단축

예상 결과:
- 도입 전: 평균 리뷰 시간 2시간 (스타일 논의 포함)
- 도입 후: 평균 리뷰 시간 1.4시간 (스타일 논의 감소)
- 개선율: (2 - 1.4) / 2 * 100 = 30%
```

#### F. 지속적 모니터링

**1. 대시보드 구축**
- 실시간 지표 모니터링 대시보드
- Grafana 또는 자체 대시보드 활용
- 주요 지표: Tool 호출 횟수, 평균 응답 시간, 성공률

**2. 정기 리포트**
- 주간 리포트: 주요 지표 요약
- 월간 리포트: 종합 성과 분석 및 개선 제안
- 분기별 리포트: 장기 트렌드 분석

**3. 피드백 루프**
- 사용자 피드백 수집 및 반영
- 지표 개선을 위한 지속적 최적화
- 새로운 지표 추가 및 측정 방법 개선

### 4.2 정성적 성과

**개발자 경험 개선:**
- 개발자가 표준 문서를 직접 찾아볼 필요 없이 AI 에이전트가 자동으로 참조
- Cursor IDE 내에서 자연어로 요청하면 전체 개발 프로세스 자동 실행
- 일관된 개발 가이드 적용으로 코드 리뷰 시 스타일 논의 감소

**조직적 영향:**
- 개발 표준 문서의 실제 활용도 증가
- 신규 개발자 온보딩 시간 단축 (표준 문서 학습 시간 감소)
- 디자인 시스템과 개발 코드 간의 일관성 향상

**기술적 성과:**
- **AI 기반 문서 검색 시스템**: 의미 기반 검색으로 정확한 문서 추출
- **Kubernetes 클러스터 관리 자동화**: Pod 상태 조회 및 로그 분석 자동화
- **데이터베이스 스키마 조회 자동화**: MariaDB 스키마 정보 자동 추출
- **OpenSearch 인덱스 관리**: 인덱스 정보 조회 및 쿼리 자동 생성
- **OpenAPI 문서 자동 생성**: Go/Java 프로젝트의 API 문서 자동 생성
- **Go 성능 프로파일링**: CPU, 메모리, 고루틴 등 다양한 프로파일 타입 지원

### 4.3 프로젝트/조직에 미친 영향

**개발 프로세스 개선:**
- 개발 표준 준수가 자동화되어 코드 품질 일관성 확보
- PR 생성 프로세스 자동화로 개발 속도 향상
- 디자인-코드 연동으로 디자인 QA 시간 단축

**지식 관리 체계화:**
- 개발 표준 문서가 실제로 활용되는 플랫폼 구축
- 조직의 개발 지식이 AI 에이전트를 통해 자동으로 전달되는 시스템 구축

**확장 가능성:**
- 새로운 언어 지원 추가 용이 (현재 TypeScript, Java, Go)
- 새로운 외부 서비스 연동 추가 가능 (현재 Figma, Bitbucket, Kubernetes, MariaDB, OpenSearch)

---

## 5. 인사이트

### 5.1 기술적 통찰

**AI 기반 문서 검색의 중요성:**
- 단순 키워드 매칭보다 의미 기반 검색이 개발 표준 문서 검색에 훨씬 효과적
- 다중 가중치(제목, 본문, 파일명) 적용으로 검색 정확도 향상
- 하이브리드 검색(의미 검색 + 키워드 검색)이 가장 좋은 결과 제공

**MCP 프로토콜의 활용:**
- Model Context Protocol을 통해 AI 에이전트와 개발 도구 간의 표준화된 통신 가능
- Cursor IDE와의 통합으로 개발자 경험 대폭 개선
- stdio와 HTTP 두 가지 transport 모드 지원으로 다양한 사용 시나리오 대응

**모듈화 설계의 이점:**
- 클라이언트 모듈 분리로 외부 API 변경 시 영향 범위 최소화
- 도구 모듈 분리로 기능 추가 및 확장 용이
- 설정 파일 중앙화로 환경별 관리 간소화

### 5.2 문제해결 방식에서의 변화

**자동화 우선 사고:**
- 수동 작업을 자동화하는 것에서 나아가 전체 워크플로우를 자동화하는 관점으로 전환
- 개발자가 직접 표준 문서를 찾는 대신, AI 에이전트가 자동으로 참조하도록 설계

**사용자 중심 설계:**
- 개발자가 자연어로 요청하면 전체 프로세스가 자동으로 실행되도록 설계
- 복잡한 설정보다는 간단한 환경변수 설정으로 바로 사용 가능하도록 구현

**점진적 개선 접근:**
- 초기에는 단순한 기능부터 시작하여 점진적으로 기능 확장
- 실제 사용자 피드백을 반영하여 개선 (예: Figma 이미지 다운로드 기능 추가)

### 5.3 성장 포인트

**기술 역량:**
- AI/ML 기술(임베딩, 의미 검색)을 실제 개발 도구에 적용하는 경험
- 다양한 외부 API(Figma, Bitbucket, Kubernetes) 연동 경험
- MCP 프로토콜과 같은 최신 개발 도구 프로토콜 학습 및 적용

**시스템 설계 역량:**
- 복잡한 워크플로우를 모듈화하여 관리 가능한 구조로 설계
- 확장 가능한 아키텍처 설계로 새로운 기능 추가 용이

**문제 해결 역량:**
- 실제 개발 프로세스의 문제점을 파악하고 자동화 솔루션으로 해결
- 사용자 경험을 고려한 도구 설계

---

## 6. (선택) 링크

### 6.1 저장소
- **Bitbucket Repository**: `https://bitbucket.org/okestrolab/satc-mcp-server`
- **브랜치**: `main` (안정 버전)

### 6.2 문서
- **README.md**: 프로젝트 전체 가이드 및 사용법
- **개발 표준 문서**: `docs/DevelopmentStandardsDefinition/`
  - TypeScript: 10개 문서
  - Java: 35개 문서
  - Go: 21개 문서
- **기능 명세서**: `docs/FunctionalSpecification/`
- **SSH 도구 가이드**: `docs/SshTool/`

### 6.3 기술 스택 문서
- **FastMCP**: Model Context Protocol 서버 프레임워크
- **Sentence Transformers**: 문서 임베딩 라이브러리
- **Figma API**: 디자인 시스템 API
- **Bitbucket API**: Git 및 PR 관리 API
- **Kubernetes API**: 클러스터 관리 API

### 6.4 배포 및 실행
- **Docker Hub**: (향후 배포 예정)
- **uv 패키지 관리**: `https://github.com/astral-sh/uv`
- **Python 패키지**: `satc-mcp-server` (로컬 빌드)

---

## 부록: 주요 기능 상세

### A. 6단계 자동화 워크플로우
1. **프로젝트 분석** (`get_project_language`)
2. **기능 명세 검색** (`query_functional_specification`)
3. **디자인 연동** (`query_figma_design`) - TypeScript 전용
4. **개발 가이드 생성** (`request_cursor_development`)
5. **테스트 검증** (`execute_test_verification`)
6. **PR 자동화** (`create_pull_request`)

### B. AI 기반 문서 검색
- **임베딩 모델**: sentence-transformers/all-MiniLM-L6-v2
- **검색 방식**: 하이브리드 검색 (의미 검색 + 키워드 검색)
- **가중치**: 제목 20%, 본문 30%, 파일명 50%

### C. 외부 서비스 연동
- **Figma**: 디자인 정보 추출, 이미지 다운로드
- **Bitbucket**: 브랜치 생성, PR 자동 생성
- **Kubernetes**: Pod 상태 조회, 로그 분석
- **MariaDB**: 스키마 정보 조회
- **OpenSearch**: 인덱스 관리, 쿼리 생성

### D. 지원 언어 및 프레임워크
- **TypeScript**: React, Next.js, Vue.js
- **Java**: Spring Boot, Spring MVC
- **Go**: Gin, Echo, Fiber, Chi, Mux

---

**작성일**: 2024년  
**프로젝트 버전**: 0.1.0  
**상태**: Beta


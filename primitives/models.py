"""
MCP 서버용 데이터 모델 및 클래스들
"""
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, Any, List
from datetime import datetime


class PodStatus(Enum):
    """Pod 상태 열거형"""
    RUNNING = "Running"
    PENDING = "Pending"
    FAILED = "Failed"
    SUCCEEDED = "Succeeded"
    CRASH_LOOP_BACK_OFF = "CrashLoopBackOff"
    ERROR = "Error"
    UNKNOWN = "Unknown"


class AnalysisType(Enum):
    """로그 분석 타입"""
    ERROR = "error"
    PERFORMANCE = "performance"
    SECURITY = "security"
    ALL = "all"


@dataclass
class PodInfo:
    """Pod 정보를 담는 데이터 클래스"""
    name: str
    namespace: str
    ready: str
    status: PodStatus
    restarts: int
    age: str

    @classmethod
    def from_kubectl_line(cls, line: str, namespace: str) -> Optional['PodInfo']:
        """kubectl get pods 출력에서 PodInfo 객체 생성"""
        parts = line.split()
        if len(parts) >= 5:
            try:
                return cls(
                    name=parts[0],
                    namespace=namespace,
                    ready=parts[1],
                    status=PodStatus(parts[2]) if parts[2] in [s.value for s in PodStatus] else PodStatus.UNKNOWN,
                    restarts=int(parts[3]) if parts[3].isdigit() else 0,
                    age=parts[4] if len(parts) > 4 else "unknown"
                )
            except (ValueError, IndexError):
                return None
        return None


@dataclass
class AnalysisResult:
    """Pod 로그 분석 결과를 담는 데이터 클래스"""
    success: bool = True
    cluster_name: str = ""
    namespace: str = ""
    pod_name: str = ""
    analysis_type: str = ""
    total_log_lines: int = 0
    analysis_timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    # 분석 결과 데이터
    error_analysis: Optional[Dict[str, Any]] = None
    performance_analysis: Optional[Dict[str, Any]] = None
    security_analysis: Optional[Dict[str, Any]] = None
    overall_summary: Optional[Dict[str, Any]] = None
    
    # 에러 정보 (실패 시)
    error: Optional[str] = None
    error_type: Optional[str] = None

    def __post_init__(self):
        """초기화 후 처리"""
        if not self.success and not self.error:
            self.error = "Unknown error occurred"

    @classmethod
    def create_success(cls, cluster_name: str, namespace: str, pod_name: str, 
                      analysis_type: str, total_log_lines: int) -> 'AnalysisResult':
        """성공 결과 생성"""
        return cls(
            success=True,
            cluster_name=cluster_name,
            namespace=namespace,
            pod_name=pod_name,
            analysis_type=analysis_type,
            total_log_lines=total_log_lines
        )

    @classmethod
    def create_failure(cls, error: str, error_type: str = None) -> 'AnalysisResult':
        """실패 결과 생성"""
        return cls(
            success=False,
            error=error,
            error_type=error_type
        )

    def add_error_analysis(self, error_analysis: Dict[str, Any]) -> None:
        """에러 분석 결과 추가"""
        self.error_analysis = error_analysis

    def add_performance_analysis(self, performance_analysis: Dict[str, Any]) -> None:
        """성능 분석 결과 추가"""
        self.performance_analysis = performance_analysis

    def add_security_analysis(self, security_analysis: Dict[str, Any]) -> None:
        """보안 분석 결과 추가"""
        self.security_analysis = security_analysis

    def calculate_total_issues(self) -> int:
        """전체 이슈 개수 계산"""
        total = 0
        if self.error_analysis:
            total += self.error_analysis.get("total_errors", 0)
        if self.performance_analysis:
            total += self.performance_analysis.get("total_issues", 0)
        if self.security_analysis:
            total += self.security_analysis.get("total_issues", 0)
        return total

    def generate_overall_summary(self, recommendation_func, priority_func, actions_func) -> None:
        """전체 요약 생성"""
        if not self.success:
            return
            
        total_issues = self.calculate_total_issues()
        
        # Dict로 변환하여 기존 함수들과 호환
        result_dict = self.to_dict()
        
        self.overall_summary = {
            "total_issues_found": total_issues,
            "recommendation": recommendation_func(result_dict),
            "priority": priority_func(total_issues),
            "next_actions": actions_func(result_dict)
        }

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리로 변환 (기존 코드와의 호환성을 위해)"""
        result = {
            "success": self.success,
            "cluster_name": self.cluster_name,
            "namespace": self.namespace,
            "pod_name": self.pod_name,
            "analysis_type": self.analysis_type,
            "total_log_lines": self.total_log_lines,
            "analysis_timestamp": self.analysis_timestamp
        }
        
        if self.error_analysis is not None:
            result["error_analysis"] = self.error_analysis
        if self.performance_analysis is not None:
            result["performance_analysis"] = self.performance_analysis
        if self.security_analysis is not None:
            result["security_analysis"] = self.security_analysis
        if self.overall_summary is not None:
            result["overall_summary"] = self.overall_summary
            
        if not self.success:
            result["error"] = self.error
            if self.error_type:
                result["type"] = self.error_type
                
        return result

    def has_critical_issues(self) -> bool:
        """치명적 이슈 여부 확인"""
        if self.error_analysis:
            return self.error_analysis.get("critical_errors", 0) > 0
        return False

    def has_security_threats(self) -> bool:
        """보안 위협 여부 확인"""
        if self.security_analysis:
            return self.security_analysis.get("security_threats", 0) > 0
        return False

    def get_priority_level(self) -> str:
        """우선순위 레벨 반환"""
        if self.overall_summary:
            return self.overall_summary.get("priority", "NONE")
        return "NONE"

    def get_recommendation(self) -> str:
        """권장사항 반환"""
        if self.overall_summary:
            return self.overall_summary.get("recommendation", "분석 결과가 없습니다.")
        return "분석 결과가 없습니다."


class LogAnalyzer:
    """고급 로그 분석을 위한 클래스"""

    # 향상된 패턴 정의
    ERROR_PATTERNS = {
        'critical_errors': [
            r'FATAL|Fatal|fatal',
            r'CRITICAL|Critical|critical',
            r'SEVERE|Severe|severe',
            r'panic\s*:',
            r'OutOfMemoryError',
            r'StackOverflowError',
            r'NullPointerException',
            r'ClassNotFoundException'
        ],
        'general_errors': [
            r'ERROR|Error|error',
            r'Exception|exception',
            r'Failed|failed|FAILED',
            r'Timeout|timeout|TIMEOUT',
            r'Connection refused|connection refused',
            r'Permission denied|permission denied',
            r'File not found|file not found',
            r'HTTP\s+[4-5]\d{2}',
            r'Database.*error',
            r'Authentication.*failed'
        ]
    }

    PERFORMANCE_PATTERNS = {
        'response_time': [
            r'response\s+time:\s*(\d+(?:\.\d+)?)\s*(ms|s|seconds?)',
            r'took\s+(\d+(?:\.\d+)?)\s*(ms|s|seconds?)',
            r'duration:\s*(\d+(?:\.\d+)?)\s*(ms|s|seconds?)'
        ],
        'memory_issues': [
            r'memory\s+usage:\s*(\d+(?:\.\d+)?)\s*(%|MB|GB)',
            r'heap\s+size:\s*(\d+(?:\.\d+)?)\s*(MB|GB)',
            r'gc\s+time:\s*(\d+(?:\.\d+)?)\s*(ms|s)',
            r'out\s+of\s+memory',
            r'memory\s+leak'
        ],
        'slow_queries': [
            r'slow\s+query',
            r'query\s+time:\s*(\d+(?:\.\d+)?)\s*(ms|s)',
            r'database.*slow',
            r'timeout.*query'
        ]
    }

    SECURITY_PATTERNS = {
        'authentication': [
            r'unauthorized|Unauthorized|UNAUTHORIZED',
            r'authentication.*failed',
            r'invalid.*credentials',
            r'login.*failed',
            r'access.*denied'
        ],
        'authorization': [
            r'forbidden|Forbidden|FORBIDDEN',
            r'authorization.*failed',
            r'permission.*denied',
            r'access.*violation'
        ],
        'security_threats': [
            r'sql\s+injection',
            r'xss|cross.site.scripting',
            r'csrf|cross.site.request.forgery',
            r'brute.force.*attack',
            r'suspicious.*activity',
            r'security.*breach'
        ]
    }

    def analyze_errors(self, log_content: str) -> Dict[str, Any]:
        """에러 분석 (개선된 버전)"""
        critical_errors = []
        general_errors = []

        # Critical 에러 검색
        for pattern in self.ERROR_PATTERNS['critical_errors']:
            matches = re.findall(pattern, log_content, re.IGNORECASE | re.MULTILINE)
            critical_errors.extend(matches)

        # General 에러 검색
        for pattern in self.ERROR_PATTERNS['general_errors']:
            matches = re.findall(pattern, log_content, re.IGNORECASE | re.MULTILINE)
            general_errors.extend(matches)

        # 에러 컨텍스트 추출 (에러 발생 라인과 그 주변)
        error_contexts = []
        lines = log_content.split('\n')
        for i, line in enumerate(lines):
            if any(re.search(pattern, line, re.IGNORECASE) for pattern in self.ERROR_PATTERNS['critical_errors']):
                context_start = max(0, i - 2)
                context_end = min(len(lines), i + 3)
                error_contexts.append({
                    'line_number': i + 1,
                    'error_line': line.strip(),
                    'context': lines[context_start:context_end]
                })

        return {
            'critical_errors': len(critical_errors),
            'general_errors': len(general_errors),
            'total_errors': len(critical_errors) + len(general_errors),
            'critical_error_types': list(set(critical_errors)),
            'general_error_types': list(set(general_errors)),
            'error_contexts': error_contexts[:5],  # 최대 5개만 반환
            'severity': 'HIGH' if critical_errors else ('MEDIUM' if general_errors else 'LOW')
        }

    def analyze_performance(self, log_content: str) -> Dict[str, Any]:
        """성능 분석 (개선된 버전)"""
        response_times = []
        memory_issues = []
        slow_queries = []

        # 응답 시간 추출
        for pattern in self.PERFORMANCE_PATTERNS['response_time']:
            matches = re.findall(pattern, log_content, re.IGNORECASE)
            for match in matches:
                try:
                    time_val = float(match[0])
                    unit = match[1].lower()
                    # 모든 시간을 밀리초로 변환
                    if unit.startswith('s'):
                        time_val *= 1000
                    response_times.append(time_val)
                except (ValueError, IndexError):
                    continue

        # 메모리 이슈 검색
        for pattern in self.PERFORMANCE_PATTERNS['memory_issues']:
            matches = re.findall(pattern, log_content, re.IGNORECASE)
            memory_issues.extend(matches)

        # 느린 쿼리 검색
        for pattern in self.PERFORMANCE_PATTERNS['slow_queries']:
            matches = re.findall(pattern, log_content, re.IGNORECASE)
            slow_queries.extend(matches)

        # 통계 계산
        performance_stats = {}
        if response_times:
            performance_stats = {
                'avg_response_time': sum(response_times) / len(response_times),
                'max_response_time': max(response_times),
                'min_response_time': min(response_times),
                'slow_requests': len([t for t in response_times if t > 1000])  # 1초 이상
            }

        return {
            'memory_issues': len(memory_issues),
            'slow_queries': len(slow_queries),
            'total_issues': len(memory_issues) + len(slow_queries),
            'response_time_stats': performance_stats,
            'memory_issue_types': list(set(memory_issues)),
            'performance_summary': self._generate_performance_summary(performance_stats, memory_issues, slow_queries)
        }

    def analyze_security(self, log_content: str) -> Dict[str, Any]:
        """보안 분석 (개선된 버전)"""
        auth_issues = []
        authz_issues = []
        security_threats = []

        # 각 카테고리별 보안 이슈 검색
        for pattern in self.SECURITY_PATTERNS['authentication']:
            matches = re.findall(pattern, log_content, re.IGNORECASE)
            auth_issues.extend(matches)

        for pattern in self.SECURITY_PATTERNS['authorization']:
            matches = re.findall(pattern, log_content, re.IGNORECASE)
            authz_issues.extend(matches)

        for pattern in self.SECURITY_PATTERNS['security_threats']:
            matches = re.findall(pattern, log_content, re.IGNORECASE)
            security_threats.extend(matches)

        return {
            'authentication_issues': len(auth_issues),
            'authorization_issues': len(authz_issues),
            'security_threats': len(security_threats),
            'total_issues': len(auth_issues) + len(authz_issues) + len(security_threats),
            'auth_issue_types': list(set(auth_issues)),
            'authz_issue_types': list(set(authz_issues)),
            'threat_types': list(set(security_threats)),
            'risk_level': self._calculate_risk_level(auth_issues, authz_issues, security_threats)
        }

    def _generate_performance_summary(self, stats: Dict, memory_issues: List, slow_queries: List) -> str:
        """성능 분석 요약 생성"""
        summary_parts = []

        if stats and stats.get('avg_response_time', 0) > 1000:
            summary_parts.append(f"평균 응답시간이 {stats['avg_response_time']:.1f}ms로 느림")

        if memory_issues:
            summary_parts.append(f"메모리 관련 이슈 {len(memory_issues)}건 발견")

        if slow_queries:
            summary_parts.append(f"느린 쿼리 {len(slow_queries)}건 발견")

        if not summary_parts:
            return "성능상 특별한 문제가 발견되지 않았습니다."

        return "; ".join(summary_parts)

    def _calculate_risk_level(self, auth_issues: List, authz_issues: List, threats: List) -> str:
        """보안 위험 레벨 계산"""
        total_issues = len(auth_issues) + len(authz_issues) + len(threats)

        if threats or total_issues > 10:
            return "HIGH"
        elif total_issues > 5:
            return "MEDIUM"
        elif total_issues > 0:
            return "LOW"
        else:
            return "NONE"


# Document categories mapping
DOCUMENT_CATEGORIES = {
    "backend": {
        "pattern": r"MNRP-BE-.*\.md$",
        "description": "Backend development guides (Java/Spring)",
        "technology": "Java/Spring Boot"
    },
    "frontend": {
        "pattern": r"MNRP-FE-.*\.md$",
        "description": "Frontend development guides (Vue.js)",
        "technology": "Vue.js/TypeScript"
    },
    "golang": {
        "pattern": r"MNRP-GO-.*\.md$",
        "description": "Go development guides",
        "technology": "Go"
    },
    "infrastructure": {
        "pattern": r"^(?!MNRP-).*\.md$",
        "description": "Infrastructure and architecture documentation",
        "technology": "DevOps/Infrastructure"
    }
}

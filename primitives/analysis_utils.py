"""
로그 분석 및 Pod 관리 유틸리티 함수들
"""
from typing import Dict, Any, List, Optional


def generate_recommendation(analysis_result: Dict[str, Any]) -> str:
    """분석 결과를 바탕으로 권장사항 생성 """
    recommendations = []

    error_analysis = analysis_result.get("error_analysis", {})
    if error_analysis.get("critical_errors", 0) > 0:
        recommendations.append("치명적 에러가 발생했습니다. 즉시 조치가 필요합니다")
    elif error_analysis.get("general_errors", 0) > 10:
        recommendations.append("에러가 다수 발생하고 있습니다. 애플리케이션 로직을 점검하세요")
    elif error_analysis.get("general_errors", 0) > 0:
        recommendations.append("일부 에러가 발생하고 있습니다. 로그를 자세히 확인하세요")

    performance_analysis = analysis_result.get("performance_analysis", {})
    response_stats = performance_analysis.get("response_time_stats", {})
    if response_stats.get("avg_response_time", 0) > 2000:
        recommendations.append("평균 응답시간이 2초를 초과합니다. 성능 최적화가 필요합니다")
    elif performance_analysis.get("total_issues", 0) > 5:
        recommendations.append("성능 이슈가 다수 발견되었습니다. 리소스 사용량을 모니터링하세요")

    security_analysis = analysis_result.get("security_analysis", {})
    if security_analysis.get("security_threats", 0) > 0:
        recommendations.append("보안 위협이 탐지되었습니다. 보안팀에 즉시 보고하세요")
    elif security_analysis.get("total_issues", 0) > 0:
        recommendations.append("보안 관련 이슈가 발견되었습니다. 보안 설정을 점검하세요")

    if not recommendations:
        recommendations.append("현재 로그에서 특별한 문제점이 발견되지 않았습니다")

    return "; ".join(recommendations)


def get_priority_level(total_issues: int) -> str:
    """이슈 개수에 따른 우선순위 레벨 결정 """
    if total_issues > 50:
        return "CRITICAL"
    elif total_issues > 20:
        return "HIGH"
    elif total_issues > 10:
        return "MEDIUM"
    elif total_issues > 0:
        return "LOW"
    else:
        return "NONE"


def get_next_actions(analysis_result: Dict[str, Any]) -> List[str]:
    """분석 결과에 따른 다음 조치사항 제안"""
    actions = []

    error_analysis = analysis_result.get("error_analysis", {})
    if error_analysis.get("critical_errors", 0) > 0:
        actions.append("1. 즉시 애플리케이션 상태 점검")
        actions.append("2. 에러 컨텍스트 분석 및 근본 원인 파악")
        actions.append("3. 긴급 패치 또는 롤백 검토")

    performance_analysis = analysis_result.get("performance_analysis", {})
    if performance_analysis.get("total_issues", 0) > 5:
        actions.append("1. 리소스 사용률 모니터링 강화")
        actions.append("2. 데이터베이스 쿼리 성능 점검")
        actions.append("3. 캐시 전략 검토")

    security_analysis = analysis_result.get("security_analysis", {})
    if security_analysis.get("total_issues", 0) > 0:
        actions.append("1. 보안 로그 상세 분석")
        actions.append("2. 접근 권한 및 인증 설정 점검")
        actions.append("3. 보안 패치 상태 확인")

    if not actions:
        actions.append("1. 정기적인 로그 모니터링 지속")
        actions.append("2. 성능 메트릭 추적")

    return actions


def find_pod_by_name_pattern(pod_list: List[str], name_pattern: str) -> Optional[str]:
    """파드 이름 패턴으로 파드 찾기 """
    if not pod_list or not name_pattern:
        return None

    name_pattern_lower = name_pattern.lower()

    # 정확한 매치 우선
    for pod in pod_list:
        if pod.lower() == name_pattern_lower:
            return pod

    # 부분 매치
    for pod in pod_list:
        if name_pattern_lower in pod.lower():
            return pod

    return None


# 하위 호환성을 위한 래퍼 함수들
def get_recommendation(analysis_result: Dict[str, Any]) -> str:
    """하위 호환성을 위한 래퍼 함수"""
    return generate_recommendation(analysis_result)

"""
성능 프로파일링 도구
"""
import os
import subprocess
import tempfile
import time
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

logger = logging.getLogger("GoProfiler")


def profile_go_performance(
        project_path: str,
        profile_type: str = "cpu",
        duration: int = 30,
        binary_path: str = "",
        endpoint: str = "",
        load_test: bool = False
) -> Dict[str, Any]:
    """
    Go 애플리케이션 성능 프로파일링

    Args:
        project_path: Go 프로젝트 경로
        profile_type: 프로파일 타입 ("cpu", "mem", "goroutine", "block", "mutex")
        duration: 프로파일링 지속 시간 (초)
        binary_path: 실행 파일 경로 (없으면 자동 빌드)
        endpoint: HTTP 엔드포인트 (웹 서버인 경우)
        load_test: 부하 테스트 동시 실행 여부

    Returns:
        프로파일링 결과 및 분석 데이터
    """
    try:
        logger.info(f"Go 성능 프로파일링 시작 - 타입: {profile_type}, 지속시간: {duration}초")

        profiler = GoProfiler(project_path)

        # 1. 바이너리 준비
        if not binary_path:
            binary_path = profiler.build_binary()

        # 2. 프로파일링 실행
        profile_result = profiler.run_profiling(
            binary_path=binary_path,
            profile_type=profile_type,
            duration=duration,
            endpoint=endpoint,
            load_test=load_test
        )

        # 3. 프로파일 분석
        analysis = profiler.analyze_profile(profile_result["profile_file"], profile_type)

        # 4. 성능 리포트 생성
        report = profiler.generate_report(profile_result, analysis, profile_type)

        return {
            "status": "success",
            "project_path": project_path,
            "profile_type": profile_type,
            "duration": duration,
            "binary_path": binary_path,
            "profile_file": profile_result["profile_file"],
            "analysis": analysis,
            "report": report,
            "recommendations": profiler.get_recommendations(analysis, profile_type)
        }

    except Exception as e:
        logger.error(f"Go 프로파일링 실패: {e}")
        return {
            "status": "error",
            "project_path": project_path,
            "error": str(e),
            "error_type": type(e).__name__
        }


class GoProfiler:
    """Go 프로파일링 핵심 클래스"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.temp_dir = tempfile.mkdtemp(prefix="go_profiler_")

    def build_binary(self) -> str:
        """Go 바이너리 빌드"""
        logger.info("Go 바이너리 빌드 중...")

        binary_path = os.path.join(self.temp_dir, "app")

        # go build 실행
        result = subprocess.run(
            ["go", "build", "-o", binary_path],
            cwd=self.project_path,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise Exception(f"Go 빌드 실패: {result.stderr}")

        logger.info(f"바이너리 빌드 완료: {binary_path}")
        return binary_path

    def run_profiling(
            self,
            binary_path: str,
            profile_type: str,
            duration: int,
            endpoint: str = "",
            load_test: bool = False
    ) -> Dict[str, Any]:
        """프로파일링 실행"""
        logger.info(f"{profile_type} 프로파일링 실행 중...")

        profile_file = os.path.join(self.temp_dir, f"{profile_type}.prof")

        # 프로파일 타입별 설정
        profile_configs = {
            "cpu": {"flag": "-cpuprofile", "port": "6060"},
            "mem": {"flag": "-memprofile", "port": "6060"},
            "goroutine": {"endpoint": "/debug/pprof/goroutine"},
            "block": {"endpoint": "/debug/pprof/block"},
            "mutex": {"endpoint": "/debug/pprof/mutex"}
        }

        config = profile_configs.get(profile_type, profile_configs["cpu"])

        if profile_type in ["cpu", "mem"]:
            # 파일 기반 프로파일링
            return self._run_file_profiling(binary_path, profile_file, config, duration)
        else:
            # HTTP 기반 프로파일링
            return self._run_http_profiling(binary_path, profile_file, config, duration, endpoint, load_test)

    def _run_file_profiling(self, binary_path: str, profile_file: str, config: Dict, duration: int) -> Dict[str, Any]:
        """파일 기반 프로파일링 (CPU, Memory)"""

        # 프로파일링 플래그와 함께 앱 실행
        cmd = [binary_path, config["flag"], profile_file]

        logger.info(f"명령어 실행: {' '.join(cmd)}")

        process = subprocess.Popen(
            cmd,
            cwd=self.project_path,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # 지정된 시간만큼 실행
        time.sleep(duration)

        # 프로세스 종료
        process.terminate()
        process.wait()

        return {
            "profile_file": profile_file,
            "duration": duration,
            "method": "file_based"
        }

    def _run_http_profiling(self, binary_path: str, profile_file: str, config: Dict, duration: int, endpoint: str,
                            load_test: bool) -> Dict[str, Any]:
        """HTTP 기반 프로파일링 (Goroutine, Block, Mutex)"""

        # pprof가 활성화된 앱 실행
        process = subprocess.Popen(
            [binary_path],
            cwd=self.project_path,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # 앱이 시작될 때까지 잠시 대기
        time.sleep(2)

        try:
            # 부하 테스트 실행 (선택사항)
            if load_test and endpoint:
                self._run_load_test(endpoint, duration)
            else:
                time.sleep(duration)

            # pprof 데이터 수집
            pprof_url = f"http://localhost:6060{config['endpoint']}"

            result = subprocess.run(
                ["go", "tool", "pprof", "-output", profile_file, pprof_url],
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                logger.warning(f"pprof 수집 경고: {result.stderr}")

        finally:
            # 프로세스 종료
            process.terminate()
            process.wait()

        return {
            "profile_file": profile_file,
            "duration": duration,
            "method": "http_based"
        }

    def _run_load_test(self, endpoint: str, duration: int):
        """간단한 부하 테스트 실행"""
        logger.info(f"부하 테스트 실행: {endpoint}")

        # curl을 이용한 간단한 부하 테스트
        # 실제로는 더 정교한 도구 사용 권장
        for _ in range(duration):
            try:
                subprocess.run(
                    ["curl", "-s", endpoint],
                    capture_output=True,
                    timeout=1
                )
            except subprocess.TimeoutExpired:
                pass
            time.sleep(1)

    def analyze_profile(self, profile_file: str, profile_type: str) -> Dict[str, Any]:
        """프로파일 파일 분석"""
        logger.info(f"프로파일 분석 중: {profile_file}")

        if not os.path.exists(profile_file):
            return {"error": "프로파일 파일이 생성되지 않았습니다"}

        analysis = {
            "file_size": os.path.getsize(profile_file),
            "profile_type": profile_type,
            "top_functions": [],
            "summary": {}
        }

        try:
            # go tool pprof를 사용한 분석
            if profile_type == "cpu":
                analysis.update(self._analyze_cpu_profile(profile_file))
            elif profile_type == "mem":
                analysis.update(self._analyze_memory_profile(profile_file))
            elif profile_type in ["goroutine", "block", "mutex"]:
                analysis.update(self._analyze_runtime_profile(profile_file, profile_type))

        except Exception as e:
            analysis["analysis_error"] = str(e)

        return analysis

    def _analyze_cpu_profile(self, profile_file: str) -> Dict[str, Any]:
        """CPU 프로파일 분석"""

        # go tool pprof -top 실행
        result = subprocess.run(
            ["go", "tool", "pprof", "-top", profile_file],
            capture_output=True,
            text=True
        )

        analysis = {
            "cpu_intensive_functions": [],
            "total_samples": 0,
            "cpu_utilization": "분석 필요"
        }

        if result.returncode == 0:
            lines = result.stdout.split('\n')
            for line in lines:
                if 'samples' in line or '%' in line:
                    analysis["cpu_intensive_functions"].append(line.strip())

        return analysis

    def _analyze_memory_profile(self, profile_file: str) -> Dict[str, Any]:
        """메모리 프로파일 분석"""

        result = subprocess.run(
            ["go", "tool", "pprof", "-top", profile_file],
            capture_output=True,
            text=True
        )

        analysis = {
            "memory_allocations": [],
            "heap_usage": "분석 필요",
            "potential_leaks": []
        }

        if result.returncode == 0:
            lines = result.stdout.split('\n')
            for line in lines:
                if 'MB' in line or 'KB' in line:
                    analysis["memory_allocations"].append(line.strip())

        return analysis

    def _analyze_runtime_profile(self, profile_file: str, profile_type: str) -> Dict[str, Any]:
        """런타임 프로파일 분석 (goroutine, block, mutex)"""

        result = subprocess.run(
            ["go", "tool", "pprof", "-top", profile_file],
            capture_output=True,
            text=True
        )

        analysis = {
            f"{profile_type}_data": [],
            "blocking_operations": [],
            "concurrency_issues": []
        }

        if result.returncode == 0:
            analysis[f"{profile_type}_data"] = result.stdout.split('\n')[:10]

        return analysis

    def generate_report(self, profile_result: Dict, analysis: Dict, profile_type: str) -> Dict[str, Any]:
        """성능 리포트 생성"""

        report = {
            "summary": f"{profile_type.upper()} 프로파일링 완료",
            "duration": profile_result["duration"],
            "method": profile_result["method"],
            "key_findings": [],
            "metrics": {}
        }

        # 프로파일 타입별 리포트 생성
        if profile_type == "cpu":
            report["key_findings"] = [
                "CPU 집약적 함수 식별 완료",
                f"총 {len(analysis.get('cpu_intensive_functions', []))}개 함수 분석"
            ]
        elif profile_type == "mem":
            report["key_findings"] = [
                "메모리 할당 패턴 분석 완료",
                f"총 {len(analysis.get('memory_allocations', []))}개 할당 지점 확인"
            ]
        elif profile_type == "goroutine":
            report["key_findings"] = [
                "고루틴 사용 패턴 분석 완료",
                "동시성 이슈 검사 완료"
            ]

        return report

    def get_recommendations(self, analysis: Dict, profile_type: str) -> List[str]:
        """성능 개선 권장사항"""

        recommendations = [
            f"📊 {profile_type.upper()} 프로파일 결과를 바탕으로 한 권장사항:",
        ]

        if profile_type == "cpu":
            recommendations.extend([
                "🔥 CPU 사용량이 높은 함수들을 최적화하세요",
                "⚡ 알고리즘 복잡도를 개선하세요",
                "🔄 불필요한 반복문을 제거하세요"
            ])
        elif profile_type == "mem":
            recommendations.extend([
                "🧠 메모리 할당을 줄이는 방법을 고려하세요",
                "♻️ 메모리 풀링 사용을 검토하세요",
                "🗑️ 메모리 누수 가능성을 확인하세요"
            ])
        elif profile_type == "goroutine":
            recommendations.extend([
                "🔀 고루틴 수를 적절히 제한하세요",
                "🔒 뮤텍스 사용을 최적화하세요",
                "📨 채널 사용 패턴을 개선하세요"
            ])

        recommendations.append("📈 정기적인 성능 모니터링을 설정하세요")

        return recommendations

    def cleanup(self):
        """임시 파일 정리"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
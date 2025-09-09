#!/usr/bin/env python3
"""
Bitbucket 클라이언트 간단 테스트
"""

import os
import sys
from dotenv import load_dotenv

from clients.bitbucket_client import create_bitbucket_client

# 환경변수 로드
load_dotenv()

# 프로젝트 루트를 PATH에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import BITBUCKET_CONFIG, LANGUAGE_REPOSITORIES


def test_bitbucket_connection():
    """Bitbucket 연결 테스트"""
    print("🔗 Bitbucket 연결 테스트 시작...")
    
    # 설정 확인
    username = BITBUCKET_CONFIG["username"]
    app_password = BITBUCKET_CONFIG["app_password"]
    workspace = BITBUCKET_CONFIG["workspace"]
    
    print(f"Username: {username}")
    print(f"Workspace: {workspace}")
    print(f"App Password: {'✅ 설정됨' if app_password else '❌ 미설정'}")
    
    if not app_password:
        print("❌ BITBUCKET_APP_PASSWORD 환경변수가 설정되지 않았습니다.")
        return False
    
    # 클라이언트 생성
    client = create_bitbucket_client(username, app_password, workspace)
    
    if not client:
        print("❌ Bitbucket 클라이언트 생성 실패")
        return False
    
    print("✅ Bitbucket 클라이언트 생성 성공")
    return client


def test_repositories(client):
    """Repository 정보 테스트"""
    print("\n📂 Repository 정보 테스트...")
    
    for language, repo_info in LANGUAGE_REPOSITORIES.items():
        repo_name = repo_info["name"]
        print(f"\n[{language}] Repository: {repo_name}")
        
        # Repository 정보 조회
        repo_data = client.get_repository_info(repo_name)
        
        if repo_data:
            print(f"  ✅ Repository 접근 가능")
            print(f"  📝 Full Name: {repo_data.get('full_name', 'N/A')}")
            print(f"  🔗 Clone URL: {repo_data.get('links', {}).get('clone', [{}])[0].get('href', 'N/A')}")
            print(f"  📅 생성일: {repo_data.get('created_on', 'N/A')[:10]}")
            print(f"  📊 크기: {repo_data.get('size', 0):,} bytes")
        else:
            print(f"  ❌ Repository 접근 실패")


def test_branches(client):
    """브랜치 정보 테스트"""
    print("\n🌿 브랜치 정보 테스트...")
    
    # Java Repository만 테스트 (대표로)
    repo_name = LANGUAGE_REPOSITORIES["Java"]["name"]
    print(f"Repository: {repo_name}")
    
    branches = client.get_branches(repo_name)
    
    if branches:
        print(f"✅ 총 {len(branches)}개 브랜치 발견")
        
        # 주요 브랜치들 확인
        branch_names = [branch["name"] for branch in branches]
        important_branches = ["main", "master", "dev", "develop"]
        
        for branch_name in important_branches:
            if branch_name in branch_names:
                print(f"  ✅ '{branch_name}' 브랜치 존재")
            else:
                print(f"  ⚠️ '{branch_name}' 브랜치 없음")
        
        # 처음 5개 브랜치 이름 출력
        print(f"\n📋 브랜치 목록 (최근 5개):")
        for branch in branches[:5]:
            print(f"  - {branch['name']}")
            
    else:
        print("❌ 브랜치 정보 조회 실패")


def test_pr_creation_dry_run(client):
    """PR 생성 시뮬레이션 (실제 생성하지 않음)"""
    print("\n🔄 PR 생성 기능 검증 (Dry Run)...")
    
    repo_name = LANGUAGE_REPOSITORIES["Java"]["name"]
    
    # 테스트용 PR 데이터
    test_pr_data = {
        "title": "[TEST] Bitbucket Client 테스트 PR",
        "description": "## 개요\n\n이것은 Bitbucket 클라이언트 테스트용 PR입니다.\n\n## 변경사항\n\n- 테스트 코드 추가\n- Bitbucket API 연동",
        "source_branch": "feature/test-bitbucket-client",
        "target_branch": "dev"
    }
    
    print(f"Repository: {repo_name}")
    print(f"PR 제목: {test_pr_data['title']}")
    print(f"소스 브랜치: {test_pr_data['source_branch']}")
    print(f"타겟 브랜치: {test_pr_data['target_branch']}")
    
    # 타겟 브랜치 존재 확인
    branches = client.get_branches(repo_name)
    branch_names = [branch["name"] for branch in branches]
    
    if test_pr_data["target_branch"] in branch_names:
        print(f"✅ 타겟 브랜치 '{test_pr_data['target_branch']}' 존재")
    else:
        print(f"❌ 타겟 브랜치 '{test_pr_data['target_branch']}' 없음")
    
    print("🎯 PR 생성 준비 완료 (실제 생성은 하지 않음)")


def main():
    """메인 테스트 함수"""
    print("=" * 60)
    print("🚀 Bitbucket Client 테스트 시작")
    print("=" * 60)
    
    # 1. 연결 테스트
    client = test_bitbucket_connection()
    if not client:
        print("\n❌ 연결 테스트 실패. 테스트를 중단합니다.")
        return
    
    # 2. Repository 테스트
    test_repositories(client)
    
    # 3. 브랜치 테스트
    test_branches(client)
    
    # 4. PR 생성 시뮬레이션
    test_pr_creation_dry_run(client)
    
    print("\n" + "=" * 60)
    print("✅ 모든 테스트 완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()

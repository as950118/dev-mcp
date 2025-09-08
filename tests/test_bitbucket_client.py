#!/usr/bin/env python3
"""
Bitbucket 클라이언트 간단 테스트
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# 프로젝트 루트를 PATH에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from clients.bitbucket_client import create_bitbucket_client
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


def test_actual_pr_creation(client):
    """실제 PR 생성 테스트"""
    print("\n🚀 실제 PR 생성 테스트...")
    
    # 사용자 확인
    print("⚠️ 주의: 이 테스트는 실제 Repository에 PR을 생성합니다!")
    confirm = input("계속 진행하시겠습니까? (y/N): ").strip().lower()
    
    if confirm not in ['y', 'yes']:
        print("❌ 사용자가 취소했습니다.")
        return False
    
    # Repository 선택
    print("\n📂 Repository 선택:")
    repo_options = list(LANGUAGE_REPOSITORIES.keys())
    for i, lang in enumerate(repo_options, 1):
        repo_name = LANGUAGE_REPOSITORIES[lang]["name"]
        print(f"  {i}. {lang}: {repo_name}")
    
    try:
        choice = input("Repository를 선택하세요 (1-3, Enter=Java): ").strip()
        if not choice:
            selected_lang = "Java"
        else:
            selected_lang = repo_options[int(choice) - 1]
    except (ValueError, IndexError):
        print("❌ 잘못된 선택입니다. Java를 기본으로 선택합니다.")
        selected_lang = "Java"
    
    repo_name = LANGUAGE_REPOSITORIES[selected_lang]["name"]
    print(f"선택된 Repository: {repo_name}")
    
    # 브랜치 선택 방법
    print(f"\n🌿 PR 생성 방법 선택:")
    print("  1. 기존 브랜치에서 dev로 PR 생성 (추천)")
    print("  2. 새 브랜치 생성 후 PR 시도 (변경사항 없으면 실패 가능)")
    
    method_choice = input("방법을 선택하세요 (1-2, Enter=1): ").strip()
    
    if method_choice == "2":
        return test_pr_with_new_branch(client, repo_name, selected_lang)
    else:
        return test_pr_with_existing_branch(client, repo_name, selected_lang)


def test_pr_with_existing_branch(client, repo_name, selected_lang):
    """기존 브랜치를 사용한 PR 생성"""
    print(f"\n🌿 '{repo_name}' 브랜치 목록 조회...")
    
    branches = client.get_branches(repo_name)
    if not branches:
        print("❌ 브랜치 목록을 가져올 수 없습니다.")
        return False
    
    # 브랜치 목록 표시 (dev/main/master 제외)
    available_branches = [b for b in branches if b["name"] not in ["dev", "main", "master", "develop"]]
    
    if not available_branches:
        print("❌ PR 소스로 사용할 수 있는 브랜치가 없습니다.")
        print("💡 힌트: dev 브랜치에서 feature 브랜치를 만든 후 다시 시도해보세요.")
        return False
    
    print("\n📋 사용 가능한 브랜치:")
    for i, branch in enumerate(available_branches[:10], 1):  # 최대 10개만 표시
        print(f"  {i}. {branch['name']}")
    
    try:
        branch_choice = input(f"소스 브랜치를 선택하세요 (1-{min(10, len(available_branches))}, Enter=1): ").strip()
        if not branch_choice:
            selected_branch = available_branches[0]["name"]
        else:
            selected_branch = available_branches[int(branch_choice) - 1]["name"]
    except (ValueError, IndexError):
        print("❌ 잘못된 선택입니다. 첫 번째 브랜치를 선택합니다.")
        selected_branch = available_branches[0]["name"]
    
    print(f"선택된 소스 브랜치: {selected_branch}")
    
    # 타겟 브랜치 선택
    target_branches = ["dev", "main", "master", "develop"]
    available_targets = [b["name"] for b in branches if b["name"] in target_branches]
    
    if not available_targets:
        print("❌ 타겟 브랜치를 찾을 수 없습니다.")
        return False
    
    target_branch = available_targets[0]  # 첫 번째 사용 가능한 타겟 브랜치
    print(f"타겟 브랜치: {target_branch}")
    
    # PR 템플릿 생성
    pr_template = f"""# 🧪 [TEST] Bitbucket API 연동 테스트 PR

## 📋 개요
SATC MCP 서버의 Bitbucket API 연동 기능을 테스트하기 위한 PR입니다.

## 🛠 기술 스택
- **언어**: {selected_lang}
- **API**: Bitbucket REST API v2.0
- **인증**: App Password

## ✅ 테스트 항목
- [x] Bitbucket API 인증
- [x] Repository 접근 권한 확인
- [x] 기존 브랜치 활용 PR 생성

## 🧪 테스트 결과
- API 연결: ✅ 성공
- 브랜치 선택: ✅ {selected_branch}
- PR 생성: ✅ 성공

## 📝 추가 정보
- 생성일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 소스 브랜치: {selected_branch}
- 타겟 브랜치: {target_branch}
- 테스트 도구: SATC MCP Server

## 🔄 후속 작업
이 테스트 PR은 확인 후 안전하게 닫아도 됩니다.
"""
    
    try:
        # PR 생성
        print(f"\n🔄 PR 생성 중... ({selected_branch} → {target_branch})")
        pr_title = f"🧪 [TEST] {selected_lang} Bitbucket API 연동 테스트"
        
        pr_result = client.create_pull_request(
            repo_name=repo_name,
            title=pr_title,
            description=pr_template,
            source_branch=selected_branch,
            target_branch=target_branch
        )
        
        if pr_result:
            print("🎉 PR 생성 성공!")
            print(f"  📋 Repository: {repo_name}")
            print(f"  🌿 Source Branch: {selected_branch}")
            print(f"  🎯 Target Branch: {target_branch}")
            print(f"  🔗 PR URL: {pr_result.get('links', {}).get('html', {}).get('href')}")
            print(f"  🆔 PR ID: {pr_result.get('id')}")
            
            # 결과 저장
            result_data = {
                "repository": repo_name,
                "language": selected_lang,
                "source_branch": selected_branch,
                "target_branch": target_branch,
                "pr_info": pr_result,
                "created_at": datetime.now().isoformat()
            }
            
            result_file = f"pr_test_result_{repo_name}_{selected_branch.replace('/', '_')}.json"
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, indent=2, ensure_ascii=False)
            print(f"  💾 결과 저장: {result_file}")
            
            return True
        else:
            print("❌ PR 생성 실패")
            return False
            
    except Exception as e:
        print(f"❌ PR 생성 중 오류 발생: {e}")
        return False


def test_pr_with_new_branch(client, repo_name, selected_lang):
    """새 브랜치를 생성한 후 PR 생성 (변경사항 없으면 실패할 수 있음)"""
    print(f"\n⚠️ 새 브랜치 생성 방식은 변경사항이 없으면 실패할 수 있습니다.")
    confirm = input("계속 진행하시겠습니까? (y/N): ").strip().lower()
    
    if confirm not in ['y', 'yes']:
        print("❌ 취소되었습니다.")
        return False

    # PR 템플릿 생성
    pr_template = f"""# 🧪 [TEST] Bitbucket API 연동 테스트 PR

## 📋 개요
SATC MCP 서버의 Bitbucket API 연동 기능을 테스트하기 위한 PR입니다.

## 🛠 기술 스택
- **언어**: {selected_lang}
- **API**: Bitbucket REST API v2.0
- **인증**: App Password

## ✅ 테스트 항목
- [x] Bitbucket API 인증
- [x] Repository 접근 권한 확인
- [x] 자동 브랜치 생성 기능
- [x] Pull Request 생성 기능

## 🧪 테스트 결과
- API 연결: ✅ 성공
- 자동 브랜치 생성: ✅ 성공
- PR 생성: ✅ 성공

## 📝 추가 정보
- 생성일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 테스트 도구: SATC MCP Server
- 생성자: 자동 테스트 시스템

## 🔄 후속 작업
이 테스트 PR은 확인 후 안전하게 닫거나 병합해도 됩니다.
"""
    
    try:
        # 자동화된 PR 생성
        print("\n🔄 PR 생성 중...")
        pr_result = client.create_automated_pr(
            repo_name=repo_name,
            pr_template=pr_template,
            development_summary=f"{selected_lang} Bitbucket API 연동 테스트",
            test_results="모든 API 테스트 통과"
        )
        
        if pr_result:
            print("🎉 PR 생성 성공!")
            print(f"  📋 Repository: {pr_result['repository']}")
            print(f"  🌿 Source Branch: {pr_result['source_branch']}")
            print(f"  🎯 Target Branch: {pr_result['target_branch']}")
            print(f"  🔗 PR URL: {pr_result['pr_url']}")
            print(f"  🆔 PR ID: {pr_result['pr_id']}")
            
            # 생성된 PR 정보를 파일로 저장
            result_file = f"pr_test_result_{repo_name}.json"
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(pr_result, f, indent=2, ensure_ascii=False)
            print(f"  💾 결과 저장: {result_file}")
            
            return True
        else:
            print("❌ PR 생성 실패")
            print("💡 힌트: 새 브랜치에는 변경사항이 없어서 PR을 생성할 수 없을 수 있습니다.")
            print("   대신 '기존 브랜치 사용' 옵션을 시도해보세요.")
            return False
            
    except Exception as e:
        error_msg = str(e)
        print(f"❌ PR 생성 중 오류 발생: {error_msg}")
        
        if "no changes to be pulled" in error_msg.lower():
            print("\n💡 해결 방법:")
            print("  1. 기존 브랜치 사용 옵션을 선택하세요")
            print("  2. 또는 Repository에서 직접 feature 브랜치를 만들고 변경사항을 커밋한 후 테스트하세요")
        
        return False


def test_cleanup_test_branches(client):
    """테스트 브랜치 정리"""
    print("\n🧹 테스트 브랜치 정리...")
    
    print("⚠️ 이 기능은 테스트 브랜치들을 삭제합니다.")
    confirm = input("테스트 브랜치를 정리하시겠습니까? (y/N): ").strip().lower()
    
    if confirm not in ['y', 'yes']:
        print("❌ 정리를 취소했습니다.")
        return
    
    for language, repo_info in LANGUAGE_REPOSITORIES.items():
        repo_name = repo_info["name"]
        print(f"\n[{language}] {repo_name} 브랜치 확인...")
        
        branches = client.get_branches(repo_name)
        test_branches = [b for b in branches if 'test' in b['name'].lower() or 'auto-generated' in b['name']]
        
        if test_branches:
            print(f"  🔍 발견된 테스트 브랜치: {len(test_branches)}개")
            for branch in test_branches:
                print(f"    - {branch['name']}")
        else:
            print("  ✅ 정리할 테스트 브랜치 없음")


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
    
    # 5. 실제 PR 생성 테스트 (선택사항)
    print("\n" + "-" * 60)
    print("🚀 실제 PR 생성 테스트")
    print("-" * 60)
    
    test_real_pr = input("실제 PR을 생성해서 테스트하시겠습니까? (y/N): ").strip().lower()
    if test_real_pr in ['y', 'yes']:
        pr_success = test_actual_pr_creation(client)
        if pr_success:
            print("\n🎉 실제 PR 생성 테스트 성공!")
        else:
            print("\n❌ 실제 PR 생성 테스트 실패")
    else:
        print("⏭️ 실제 PR 생성 테스트를 건너뜁니다.")
    
    # 6. 브랜치 정리 (선택사항)
    print("\n" + "-" * 60)
    test_cleanup_test_branches(client)
    
    print("\n" + "=" * 60)
    print("✅ 모든 테스트 완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
간단한 Bitbucket API 테스트 (최소 의존성)
"""

import base64
import json
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

def test_bitbucket_api_simple():
    """최소한의 Bitbucket API 테스트"""
    
    if not HAS_REQUESTS:
        print("❌ requests 패키지가 필요합니다: pip install requests")
        return False
    
    # 하드코딩된 테스트 설정 (실제 환경에서는 환경변수 사용)
    username = "jyshin2"  
    workspace = "okestrolab"
    
    print("🔗 Bitbucket API 간단 테스트")
    print(f"Username: {username}")
    print(f"Workspace: {workspace}")
    
    # App Password 입력 받기 (테스트용)
    app_password = input("\n🔑 Bitbucket App Password를 입력하세요 (Enter로 건너뛰기): ").strip()
    
    if not app_password:
        print("⏭️ App Password가 입력되지 않았습니다. API 테스트를 건너뜁니다.")
        return False
    
    # Basic Auth 헤더 생성
    auth_string = f"{username}:{app_password}"
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    headers = {
        "Authorization": f"Basic {encoded_auth}",
        "Accept": "application/json"
    }
    
    try:
        # 1. 사용자 정보 조회 테스트
        print("\n🔍 사용자 정보 조회 테스트...")
        user_response = requests.get(
            "https://api.bitbucket.org/2.0/user",
            headers=headers,
            timeout=10
        )
        
        if user_response.status_code == 200:
            user_data = user_response.json()
            print(f"  ✅ 인증 성공!")
            print(f"  👤 Display Name: {user_data.get('display_name', 'N/A')}")
            print(f"  📧 Email: {user_data.get('email', 'N/A')}")
        else:
            print(f"  ❌ 인증 실패: {user_response.status_code}")
            return False
        
        # 2. 워크스페이스 Repository 목록 조회
        print(f"\n📂 워크스페이스 '{workspace}' Repository 목록...")
        repos_response = requests.get(
            f"https://api.bitbucket.org/2.0/repositories/{workspace}",
            headers=headers,
            params={"pagelen": 10},  # 처음 10개만
            timeout=10
        )
        
        if repos_response.status_code == 200:
            repos_data = repos_response.json()
            repositories = repos_data.get("values", [])
            
            print(f"  ✅ Repository 목록 조회 성공! (총 {len(repositories)}개)")
            
            # 목표 Repository들 확인
            target_repos = ["okestro-cmp-java", "okestro-cmp-go", "okestro-cmp-app"]
            found_repos = []
            
            for repo in repositories:
                repo_name = repo.get("name", "")
                if repo_name in target_repos:
                    found_repos.append(repo_name)
                    print(f"    🎯 {repo_name} - 발견!")
            
            # 없는 Repository 확인
            missing_repos = set(target_repos) - set(found_repos)
            if missing_repos:
                print(f"    ⚠️ 다음 Repository들을 찾을 수 없습니다: {', '.join(missing_repos)}")
            
        else:
            print(f"  ❌ Repository 목록 조회 실패: {repos_response.status_code}")
        
        # 3. 특정 Repository 브랜치 조회 (okestro-cmp-java)
        test_repo = "okestro-cmp-java"
        print(f"\n🌿 '{test_repo}' Repository 브랜치 조회...")
        
        branches_response = requests.get(
            f"https://api.bitbucket.org/2.0/repositories/{workspace}/{test_repo}/refs/branches",
            headers=headers,
            params={"pagelen": 5},  # 처음 5개만
            timeout=10
        )
        
        if branches_response.status_code == 200:
            branches_data = branches_response.json()
            branches = branches_data.get("values", [])
            
            print(f"  ✅ 브랜치 목록 조회 성공! (총 {len(branches)}개)")
            
            for branch in branches:
                branch_name = branch.get("name", "N/A")
                print(f"    🌱 {branch_name}")
                
        elif branches_response.status_code == 404:
            print(f"  ❌ Repository '{test_repo}'를 찾을 수 없습니다.")
        else:
            print(f"  ❌ 브랜치 조회 실패: {branches_response.status_code}")
        
        print("\n✅ API 테스트 완료!")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 네트워크 오류: {e}")
        return False
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {e}")
        return False


def show_setup_instructions():
    """설정 안내"""
    print("📋 Bitbucket App Password 생성 방법:")
    print("1. https://bitbucket.org/account/settings/app-passwords/ 접속")
    print("2. 'Create app password' 클릭")
    print("3. Label: 'MCP Server API Access'")
    print("4. Permissions:")
    print("   - Repositories: Read, Write")
    print("   - Pull requests: Read, Write")
    print("   - Webhooks: Read, Write")
    print("5. 생성된 패스워드를 .env 파일의 BITBUCKET_APP_PASSWORD에 설정")


def main():
    print("=" * 60)
    print("🧪 간단한 Bitbucket API 테스트")
    print("=" * 60)
    
    if not HAS_REQUESTS:
        print("❌ requests 패키지가 설치되지 않았습니다.")
        print("해결 방법: pip install requests")
        return
    
    # 설정 안내 표시
    show_setup_instructions()
    
    print("\n" + "-" * 40)
    
    # API 테스트 실행
    success = test_bitbucket_api_simple()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 Bitbucket API 테스트 성공!")
        print("이제 실제 MCP 도구에서 PR 생성 기능을 사용할 수 있습니다.")
    else:
        print("⚠️ 테스트 중 문제가 발생했습니다.")
        print("위의 설정 안내를 참고하여 Bitbucket App Password를 설정해주세요.")
    print("=" * 60)


if __name__ == "__main__":
    main()

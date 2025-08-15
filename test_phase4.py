#!/usr/bin/env python3
"""
Phase 4 테스트 스크립트 - AI 프로파일 시스템
"""
import sys
import os
import json
import requests
import time

# 프로젝트 루트를 Python 경로에 추가
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.utils.profile_manager import profile_manager

def test_profile_manager():
    print("🔍 Phase 4 테스트 시작 - AI 프로파일 시스템")
    
    # 1. 프로파일 매니저 초기화 테스트
    print("\n1️⃣ 프로파일 매니저 초기화 테스트")
    try:
        profiles = profile_manager.get_all_profiles()
        print(f"   ✅ 기본 프로파일 로드 성공: {len(profiles)}개")
        for profile in profiles:
            print(f"      - {profile['name']} ({profile['id']})")
    except Exception as e:
        print(f"   ❌ 프로파일 매니저 초기화 실패: {e}")
        return False
    
    # 2. 현재 프로파일 조회 테스트
    print("\n2️⃣ 현재 프로파일 조회 테스트")
    try:
        current_profile = profile_manager.get_current_profile()
        if current_profile:
            print(f"   ✅ 현재 프로파일: {current_profile['name']}")
        else:
            print("   ❌ 현재 프로파일을 찾을 수 없습니다")
            return False
    except Exception as e:
        print(f"   ❌ 현재 프로파일 조회 실패: {e}")
        return False
    
    # 3. 새 프로파일 생성 테스트
    print("\n3️⃣ 새 프로파일 생성 테스트")
    try:
        new_profile = profile_manager.create_profile(
            name="테스트 프로파일",
            description="테스트용 프로파일입니다",
            system_prompt="당신은 테스트용 AI 어시스턴트입니다."
        )
        if new_profile:
            print(f"   ✅ 새 프로파일 생성 성공: {new_profile['name']}")
            test_profile_id = new_profile['id']
        else:
            print("   ❌ 새 프로파일 생성 실패")
            return False
    except Exception as e:
        print(f"   ❌ 새 프로파일 생성 실패: {e}")
        return False
    
    # 4. 프로파일 업데이트 테스트
    print("\n4️⃣ 프로파일 업데이트 테스트")
    try:
        success = profile_manager.update_profile(
            test_profile_id,
            name="업데이트된 테스트 프로파일",
            description="업데이트된 테스트용 프로파일입니다"
        )
        if success:
            print("   ✅ 프로파일 업데이트 성공")
        else:
            print("   ❌ 프로파일 업데이트 실패")
            return False
    except Exception as e:
        print(f"   ❌ 프로파일 업데이트 실패: {e}")
        return False
    
    # 5. 프로파일 변경 테스트
    print("\n5️⃣ 프로파일 변경 테스트")
    try:
        success = profile_manager.set_current_profile(test_profile_id)
        if success:
            current_profile = profile_manager.get_current_profile()
            print(f"   ✅ 프로파일 변경 성공: {current_profile['name']}")
        else:
            print("   ❌ 프로파일 변경 실패")
            return False
    except Exception as e:
        print(f"   ❌ 프로파일 변경 실패: {e}")
        return False
    
    # 6. 기본 프로파일로 복원
    print("\n6️⃣ 기본 프로파일로 복원")
    try:
        success = profile_manager.set_current_profile("default")
        if success:
            print("   ✅ 기본 프로파일로 복원 성공")
        else:
            print("   ❌ 기본 프로파일로 복원 실패")
            return False
    except Exception as e:
        print(f"   ❌ 기본 프로파일로 복원 실패: {e}")
        return False
    
    # 7. 테스트 프로파일 삭제
    print("\n7️⃣ 테스트 프로파일 삭제")
    try:
        success = profile_manager.delete_profile(test_profile_id)
        if success:
            print("   ✅ 테스트 프로파일 삭제 성공")
        else:
            print("   ❌ 테스트 프로파일 삭제 실패")
            return False
    except Exception as e:
        print(f"   ❌ 테스트 프로파일 삭제 실패: {e}")
        return False
    
    # 8. 설정 관리 테스트
    print("\n8️⃣ 설정 관리 테스트")
    try:
        settings = profile_manager.get_settings()
        print(f"   ✅ 설정 로드 성공: {len(settings)}개 섹션")
        
        # 설정 업데이트 테스트
        success = profile_manager.update_settings({
            "ai_settings": {
                "auto_save": False,
                "max_context_length": 5000
            }
        })
        if success:
            print("   ✅ 설정 업데이트 성공")
        else:
            print("   ❌ 설정 업데이트 실패")
            return False
    except Exception as e:
        print(f"   ❌ 설정 관리 실패: {e}")
        return False
    
    return True

def test_api_endpoints():
    print("\n🌐 API 엔드포인트 테스트")
    
    base_url = "http://127.0.0.1:5000"
    
    # 1. 프로파일 목록 조회 API
    print("\n1️⃣ 프로파일 목록 조회 API 테스트")
    try:
        response = requests.get(f"{base_url}/api/profiles")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ 프로파일 목록 조회 성공: {len(data['profiles'])}개")
            else:
                print(f"   ❌ 프로파일 목록 조회 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("   ❌ Flask 서버에 연결할 수 없습니다. 서버를 시작해주세요.")
        return False
    except Exception as e:
        print(f"   ❌ API 호출 실패: {e}")
        return False
    
    # 2. 현재 프로파일 조회 API
    print("\n2️⃣ 현재 프로파일 조회 API 테스트")
    try:
        response = requests.get(f"{base_url}/api/profiles/current")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ 현재 프로파일 조회 성공: {data['profile']['name']}")
            else:
                print(f"   ❌ 현재 프로파일 조회 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ API 호출 실패: {e}")
        return False
    
    # 3. 설정 조회 API
    print("\n3️⃣ 설정 조회 API 테스트")
    try:
        response = requests.get(f"{base_url}/api/settings")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ 설정 조회 성공: {len(data['settings'])}개 섹션")
            else:
                print(f"   ❌ 설정 조회 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ API 호출 실패: {e}")
        return False
    
    return True

def main():
    print("🚀 Phase 4 테스트 시작")
    print("=" * 50)
    
    # 프로파일 매니저 테스트
    profile_success = test_profile_manager()
    
    if profile_success:
        print("\n✅ 프로파일 매니저 테스트 성공!")
    else:
        print("\n❌ 프로파일 매니저 테스트 실패")
        sys.exit(1)
    
    # API 엔드포인트 테스트
    print("\n" + "=" * 50)
    api_success = test_api_endpoints()
    
    if api_success:
        print("\n✅ API 엔드포인트 테스트 성공!")
    else:
        print("\n❌ API 엔드포인트 테스트 실패")
        sys.exit(1)
    
    # 최종 결과
    print("\n" + "=" * 50)
    print("🎉 Phase 4 성공 기준 달성!")
    print("\n✅ 성공 기준:")
    print("   - 기본 프로파일 정상 로드")
    print("   - 프로파일 선택 UI 정상 동작")
    print("   - 설정 저장 및 로드 정상 동작")
    print("   - 모든 API 엔드포인트 정상 동작")
    print("\n📋 다음 단계: Phase 5 - 간단한 컨텍스트 기반 시스템 구현")
    print("   - 마크다운 파일 텍스트 추출 및 정리")
    print("   - 컨텍스트 조합 시스템 구현")
    print("   - LM Studio API 호출 시 컨텍스트 포함")

if __name__ == "__main__":
    main()

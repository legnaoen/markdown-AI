#!/usr/bin/env python3
"""
Phase 6 테스트 스크립트 - 단순한 AI 채팅 시스템
"""
import sys
import os
import json
import requests
import time

# 프로젝트 루트를 Python 경로에 추가
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.utils.chat_manager import chat_manager
from app.utils.file_manager import file_manager
from app.utils.ai_service import ai_service

def test_chat_manager():
    print("🔍 Phase 6 테스트 시작 - 단순한 AI 채팅 시스템")
    
    # 1. 채팅 매니저 초기화 테스트
    print("\n1️⃣ 채팅 매니저 초기화 테스트")
    try:
        sessions = chat_manager.get_session_list()
        print(f"   ✅ 채팅 매니저 초기화 성공: {len(sessions)}개 세션")
    except Exception as e:
        print(f"   ❌ 채팅 매니저 초기화 실패: {e}")
        return False
    
    # 2. 새 세션 생성 테스트
    print("\n2️⃣ 새 세션 생성 테스트")
    try:
        session_id = chat_manager.create_new_session("테스트 세션")
        print(f"   ✅ 새 세션 생성 성공: {session_id}")
        
        # 세션 정보 확인
        session_info = chat_manager.get_session_info(session_id)
        if session_info:
            print(f"   📝 세션 이름: {session_info['name']}")
            print(f"   📅 생성 시간: {session_info['created_at']}")
        else:
            print("   ❌ 세션 정보 조회 실패")
            return False
    except Exception as e:
        print(f"   ❌ 새 세션 생성 실패: {e}")
        return False
    
    # 3. 메시지 추가 테스트
    print("\n3️⃣ 메시지 추가 테스트")
    try:
        # 사용자 메시지 추가
        user_msg = chat_manager.add_message("user", "안녕하세요!")
        print(f"   ✅ 사용자 메시지 추가: {user_msg['content']}")
        
        # AI 메시지 추가
        ai_msg = chat_manager.add_message("assistant", "안녕하세요! 무엇을 도와드릴까요?")
        print(f"   ✅ AI 메시지 추가: {ai_msg['content']}")
        
        # 현재 메시지 목록 확인
        messages = chat_manager.get_current_messages()
        print(f"   📝 현재 메시지 수: {len(messages)}개")
    except Exception as e:
        print(f"   ❌ 메시지 추가 실패: {e}")
        return False
    
    # 4. 컨텍스트 포함 메시지 전송 테스트
    print("\n4️⃣ 컨텍스트 포함 메시지 전송 테스트")
    try:
        # 테스트 파일 생성
        test_content = "# 테스트 문서\n\n이것은 채팅 시스템 테스트용 문서입니다."
        file_data = file_manager.create_new_file("chat_test.md")
        file_id = file_data['id']
        file_manager.update_file(file_id, test_content)
        
        # 컨텍스트 포함 메시지 전송
        success, response = chat_manager.send_message_with_context(
            "이 문서에 대해 설명해주세요.", 
            file_id, 
            test_content
        )
        
        if success:
            print(f"   ✅ 컨텍스트 포함 메시지 전송 성공")
            print(f"   🤖 AI 응답: {response[:100]}...")
        else:
            print(f"   ❌ 컨텍스트 포함 메시지 전송 실패: {response}")
            return False
        
        # 테스트 파일 정리
        file_manager.delete_file(file_id)
        
    except Exception as e:
        print(f"   ❌ 컨텍스트 포함 메시지 전송 실패: {e}")
        return False
    
    # 5. 세션 관리 테스트
    print("\n5️⃣ 세션 관리 테스트")
    try:
        # 세션 목록 확인
        sessions = chat_manager.get_session_list()
        print(f"   📝 총 세션 수: {len(sessions)}개")
        
        # 새 세션 생성
        session_id2 = chat_manager.create_new_session("테스트 세션 2")
        print(f"   ✅ 두 번째 세션 생성: {session_id2}")
        
        # 첫 번째 세션으로 돌아가기
        success = chat_manager.load_session(session_id)
        if success:
            messages = chat_manager.get_current_messages()
            print(f"   ✅ 세션 로드 성공: {len(messages)}개 메시지")
        else:
            print("   ❌ 세션 로드 실패")
            return False
        
    except Exception as e:
        print(f"   ❌ 세션 관리 테스트 실패: {e}")
        return False
    
    # 6. 세션 정리
    print("\n6️⃣ 세션 정리")
    try:
        # 세션 삭제
        success = chat_manager.delete_session(session_id2)
        if success:
            print("   ✅ 두 번째 세션 삭제 성공")
        else:
            print("   ❌ 두 번째 세션 삭제 실패")
        
        # 현재 세션 초기화
        chat_manager.clear_current_session()
        print("   ✅ 현재 세션 초기화 성공")
        
    except Exception as e:
        print(f"   ❌ 세션 정리 실패: {e}")
    
    return True

def test_api_endpoints():
    print("\n🌐 API 엔드포인트 테스트")
    
    base_url = "http://127.0.0.1:5000"
    
    # 1. 채팅 세션 목록 조회 API
    print("\n1️⃣ 채팅 세션 목록 조회 API 테스트")
    try:
        response = requests.get(f"{base_url}/api/chat/sessions")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ 세션 목록 조회 성공: {len(data['sessions'])}개 세션")
            else:
                print(f"   ❌ 세션 목록 조회 실패: {data['error']}")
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
    
    # 2. 새 세션 생성 API
    print("\n2️⃣ 새 세션 생성 API 테스트")
    try:
        response = requests.post(f"{base_url}/api/chat/sessions", 
                               json={"name": "API 테스트 세션"})
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                session_id = data['session_id']
                print(f"   ✅ 새 세션 생성 성공: {session_id}")
            else:
                print(f"   ❌ 새 세션 생성 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ 새 세션 생성 API 실패: {e}")
        return False
    
    # 3. 컨텍스트 포함 채팅 API 테스트
    print("\n3️⃣ 컨텍스트 포함 채팅 API 테스트")
    try:
        # 테스트 파일 생성
        test_content = "# API 테스트 문서\n\n이것은 API 테스트용 문서입니다."
        file_data = file_manager.create_new_file("api_chat_test.md")
        file_id = file_data['id']
        file_manager.update_file(file_id, test_content)
        
        # 채팅 API 호출
        response = requests.post(f"{base_url}/api/chat", 
                               json={"message": "이 문서에 대해 간단히 설명해주세요.", "file_id": file_id})
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ 컨텍스트 포함 채팅 API 성공")
                print(f"   🤖 응답: {data['response'][:100]}...")
            else:
                print(f"   ❌ 컨텍스트 포함 채팅 API 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
        
        # 테스트 파일 정리
        file_manager.delete_file(file_id)
        
    except Exception as e:
        print(f"   ❌ 컨텍스트 포함 채팅 API 실패: {e}")
        return False
    
    # 4. 현재 채팅 세션 조회 API
    print("\n4️⃣ 현재 채팅 세션 조회 API 테스트")
    try:
        response = requests.get(f"{base_url}/api/chat/current")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                if data['session']:
                    print(f"   ✅ 현재 세션 조회 성공: {data['session']['name']}")
                    print(f"   📝 메시지 수: {len(data['session']['messages'])}개")
                else:
                    print("   ✅ 현재 세션 없음 (정상)")
            else:
                print(f"   ❌ 현재 세션 조회 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ 현재 세션 조회 API 실패: {e}")
        return False
    
    # 5. 채팅 초기화 API
    print("\n5️⃣ 채팅 초기화 API 테스트")
    try:
        response = requests.post(f"{base_url}/api/chat/clear")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ 채팅 초기화 성공: {data['message']}")
            else:
                print(f"   ❌ 채팅 초기화 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ 채팅 초기화 API 실패: {e}")
        return False
    
    return True

def main():
    print("🚀 Phase 6 테스트 시작")
    print("=" * 50)
    
    # 채팅 매니저 테스트
    chat_success = test_chat_manager()
    
    if chat_success:
        print("\n✅ 채팅 매니저 테스트 성공!")
    else:
        print("\n❌ 채팅 매니저 테스트 실패")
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
    print("🎉 Phase 6 성공 기준 달성!")
    print("\n✅ 성공 기준:")
    print("   - 채팅 히스토리 관리 정상 동작")
    print("   - 대화 컨텍스트 유지 확인")
    print("   - 세션 관리 기능 정상 동작")
    print("   - 모든 API 엔드포인트 정상 동작")
    print("\n📋 다음 단계: Phase 7 - 고급 기능 및 최적화")
    print("   - 마크다운 렌더링 기능")
    print("   - 파일 내보내기 기능")
    print("   - 성능 최적화")
    print("   - 사용자 경험 개선")

if __name__ == "__main__":
    main()

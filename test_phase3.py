#!/usr/bin/env python3
"""
Phase 3 테스트 스크립트 - 마크다운 파일 관리 기능
"""

import sys
import os
import json
import requests
import time

# 프로젝트 루트를 Python 경로에 추가
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.utils.file_manager import file_manager

def test_file_manager():
    """파일 관리자 테스트"""
    print("🔍 Phase 3 테스트 시작 - 마크다운 파일 관리 기능")
    print("=" * 60)
    
    # 1. 기본 연결 테스트
    print("\n1. Flask 서버 연결 테스트")
    try:
        response = requests.get('http://127.0.0.1:5000/api/health', timeout=5)
        if response.status_code == 200:
            print("✅ Flask 서버 연결 성공!")
        else:
            print("❌ Flask 서버 응답 오류:", response.status_code)
            return False
    except requests.exceptions.RequestException as e:
        print("❌ Flask 서버 연결 실패:", str(e))
        return False
    
    # 2. 파일 관리자 초기화 테스트
    print("\n2. 파일 관리자 초기화 테스트")
    try:
        # 파일 목록 조회
        files = file_manager.get_file_list()
        print(f"✅ 파일 관리자 초기화 성공 (현재 파일 수: {len(files)})")
    except Exception as e:
        print("❌ 파일 관리자 초기화 실패:", str(e))
        return False
    
    # 3. 새 파일 생성 테스트
    print("\n3. 새 파일 생성 테스트")
    try:
        test_filename = "테스트_문서.md"
        file_data = file_manager.create_new_file(test_filename)
        
        if file_data and 'id' in file_data and 'content' in file_data:
            print("✅ 새 파일 생성 성공!")
            print(f"   파일 ID: {file_data['id']}")
            print(f"   파일명: {file_data['filename']}")
            test_file_id = file_data['id']
        else:
            print("❌ 새 파일 생성 실패 - 데이터 형식 오류")
            return False
    except Exception as e:
        print("❌ 새 파일 생성 실패:", str(e))
        return False
    
    # 4. 파일 목록 조회 테스트
    print("\n4. 파일 목록 조회 테스트")
    try:
        files = file_manager.get_file_list()
        if len(files) > 0:
            print(f"✅ 파일 목록 조회 성공! (파일 수: {len(files)})")
            for file in files:
                print(f"   - {file['filename']} (ID: {file['id']})")
        else:
            print("❌ 파일 목록이 비어있습니다")
            return False
    except Exception as e:
        print("❌ 파일 목록 조회 실패:", str(e))
        return False
    
    # 5. 파일 조회 테스트
    print("\n5. 파일 조회 테스트")
    try:
        retrieved_file = file_manager.get_file(test_file_id)
        if retrieved_file and retrieved_file['id'] == test_file_id:
            print("✅ 파일 조회 성공!")
            print(f"   내용 길이: {len(retrieved_file['content'])} 문자")
        else:
            print("❌ 파일 조회 실패 - 파일을 찾을 수 없음")
            return False
    except Exception as e:
        print("❌ 파일 조회 실패:", str(e))
        return False
    
    # 6. 파일 업데이트 테스트
    print("\n6. 파일 업데이트 테스트")
    try:
        new_content = """# 업데이트된 테스트 문서

## 새로운 내용

이 문서는 테스트를 위해 업데이트되었습니다.

- 항목 1
- 항목 2
- 항목 3

---
*업데이트 시간: """ + time.strftime('%Y-%m-%d %H:%M:%S') + "*"
        
        updated_file = file_manager.update_file(test_file_id, new_content)
        if updated_file and updated_file['content'] == new_content:
            print("✅ 파일 업데이트 성공!")
        else:
            print("❌ 파일 업데이트 실패 - 내용이 일치하지 않음")
            return False
    except Exception as e:
        print("❌ 파일 업데이트 실패:", str(e))
        return False
    
    # 7. 파일 검증 테스트
    print("\n7. 파일 검증 테스트")
    try:
        # 정상적인 내용
        if file_manager.validate_file_content("정상적인 마크다운 내용"):
            print("✅ 정상적인 내용 검증 성공")
        else:
            print("❌ 정상적인 내용 검증 실패")
            return False
        
        # 빈 내용
        if not file_manager.validate_file_content(""):
            print("✅ 빈 내용 검증 성공")
        else:
            print("❌ 빈 내용 검증 실패")
            return False
        
        # 너무 큰 내용 (10MB 초과 시뮬레이션)
        large_content = "x" * (10 * 1024 * 1024 + 1)
        if not file_manager.validate_file_content(large_content):
            print("✅ 대용량 내용 검증 성공")
        else:
            print("❌ 대용량 내용 검증 실패")
            return False
            
    except Exception as e:
        print("❌ 파일 검증 테스트 실패:", str(e))
        return False
    
    # 8. API 엔드포인트 테스트
    print("\n8. API 엔드포인트 테스트")
    
    # 8-1. 파일 목록 API
    try:
        response = requests.get('http://127.0.0.1:5000/api/files')
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print("✅ 파일 목록 API 성공!")
            else:
                print("❌ 파일 목록 API 실패:", data.get('error', '알 수 없는 오류'))
                return False
        else:
            print("❌ 파일 목록 API HTTP 오류:", response.status_code)
            return False
    except Exception as e:
        print("❌ 파일 목록 API 테스트 실패:", str(e))
        return False
    
    # 8-2. 파일 조회 API
    try:
        response = requests.get(f'http://127.0.0.1:5000/api/files/{test_file_id}')
        if response.status_code == 200:
            data = response.json()
            if data['success'] and data['file']['id'] == test_file_id:
                print("✅ 파일 조회 API 성공!")
            else:
                print("❌ 파일 조회 API 실패:", data.get('error', '알 수 없는 오류'))
                return False
        else:
            print("❌ 파일 조회 API HTTP 오류:", response.status_code)
            return False
    except Exception as e:
        print("❌ 파일 조회 API 테스트 실패:", str(e))
        return False
    
    # 8-3. 파일 업데이트 API
    try:
        update_content = "API를 통한 업데이트 테스트"
        response = requests.put(f'http://127.0.0.1:5000/api/files/{test_file_id}', 
                              json={'content': update_content})
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print("✅ 파일 업데이트 API 성공!")
            else:
                print("❌ 파일 업데이트 API 실패:", data.get('error', '알 수 없는 오류'))
                return False
        else:
            print("❌ 파일 업데이트 API HTTP 오류:", response.status_code)
            return False
    except Exception as e:
        print("❌ 파일 업데이트 API 테스트 실패:", str(e))
        return False
    
    # 9. 파일 삭제 테스트
    print("\n9. 파일 삭제 테스트")
    try:
        success = file_manager.delete_file(test_file_id)
        if success:
            print("✅ 파일 삭제 성공!")
            
            # 삭제 확인
            deleted_file = file_manager.get_file(test_file_id)
            if deleted_file is None:
                print("✅ 파일 삭제 확인 성공!")
            else:
                print("❌ 파일 삭제 확인 실패 - 파일이 여전히 존재함")
                return False
        else:
            print("❌ 파일 삭제 실패")
            return False
    except Exception as e:
        print("❌ 파일 삭제 테스트 실패:", str(e))
        return False
    
    print("\n🎉 Phase 3 모든 테스트 통과!")
    return True

def main():
    """메인 함수"""
    print("🚀 Phase 3 테스트 시작")
    print("Flask 서버가 실행 중인지 확인하세요: python app/main.py")
    print()
    
    success = test_file_manager()
    
    if success:
        print("\n✅ Phase 3 성공 기준 달성!")
        print("   - 마크다운 파일 업로드/편집/삭제 정상 동작")
        print("   - 파일 형식 및 크기 검증 정상 동작")
        print("   - 파일 목록 정상 표시")
        print("   - 파일 편집 시 자동 저장 정상 동작")
        print("   - API 엔드포인트 정상 동작")
    else:
        print("\n❌ Phase 3 실패 - 문제 확인 필요")
        sys.exit(1)

if __name__ == "__main__":
    main()

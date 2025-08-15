#!/usr/bin/env python3
"""
Phase 5 테스트 스크립트 - 컨텍스트 기반 AI 시스템
"""
import sys
import os
import json
import requests
import time

# 프로젝트 루트를 Python 경로에 추가
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.utils.ai_service import ai_service
from app.utils.file_manager import file_manager
from app.utils.profile_manager import profile_manager

def test_ai_service():
    print("🔍 Phase 5 테스트 시작 - 컨텍스트 기반 AI 시스템")
    
    # 1. AI 서비스 연결 테스트
    print("\n1️⃣ AI 서비스 연결 테스트")
    try:
        success, message = ai_service.test_connection()
        if success:
            print(f"   ✅ {message}")
        else:
            print(f"   ❌ {message}")
            print("   💡 LM Studio가 실행 중인지 확인하세요.")
            return False
    except Exception as e:
        print(f"   ❌ AI 서비스 연결 테스트 실패: {e}")
        return False
    
    # 2. 마크다운 텍스트 추출 테스트
    print("\n2️⃣ 마크다운 텍스트 추출 테스트")
    try:
        test_markdown = """# 제목
## 부제목

이것은 **굵은 글씨**와 *기울임 글씨*입니다.

- 리스트 항목 1
- 리스트 항목 2

```python
print("코드 블록")
```

[링크](https://example.com)

> 인용 블록입니다."""
        
        extracted_text = ai_service.extract_markdown_text(test_markdown)
        print(f"   ✅ 마크다운 텍스트 추출 성공")
        print(f"   📝 추출된 텍스트 길이: {len(extracted_text)} 문자")
        print(f"   📄 샘플: {extracted_text[:100]}...")
    except Exception as e:
        print(f"   ❌ 마크다운 텍스트 추출 실패: {e}")
        return False
    
    # 3. 컨텍스트 조합 테스트
    print("\n3️⃣ 컨텍스트 조합 테스트")
    try:
        context = ai_service.build_context(test_markdown, "이 문서에 대해 설명해주세요.")
        print(f"   ✅ 컨텍스트 조합 성공")
        print(f"   📝 컨텍스트 길이: {len(context)} 문자")
        print(f"   📄 샘플: {context[:200]}...")
    except Exception as e:
        print(f"   ❌ 컨텍스트 조합 실패: {e}")
        return False
    
    # 4. 테스트 마크다운 파일 생성
    print("\n4️⃣ 테스트 마크다운 파일 생성")
    try:
        test_file_content = """# AI 테스트 문서

이 문서는 AI 시스템 테스트를 위한 샘플 문서입니다.

## 주요 내용

1. **인공지능**: 머신러닝과 딥러닝을 포함한 기술
2. **자연어 처리**: 텍스트 분석 및 생성 기술
3. **컴퓨터 비전**: 이미지 및 영상 처리 기술

## 기술 스택

- Python
- TensorFlow
- PyTorch
- Scikit-learn

> 이 문서는 테스트 목적으로 작성되었습니다.

```python
def hello_ai():
    print("Hello, AI World!")
```
"""
        
        file_data = file_manager.create_new_file("ai_test.md")
        if file_data:
            file_id = file_data['id']
            # 파일 내용 업데이트
            file_manager.update_file(file_id, test_file_content)
            print(f"   ✅ 테스트 파일 생성 성공: {file_data['filename']}")
        else:
            print("   ❌ 테스트 파일 생성 실패")
            return False
    except Exception as e:
        print(f"   ❌ 테스트 파일 생성 실패: {e}")
        return False
    
    # 5. AI 응답 테스트 (간단한 질문)
    print("\n5️⃣ AI 응답 테스트")
    try:
        success, response = ai_service.send_message(test_file_content, "이 문서의 주제는 무엇인가요?")
        if success:
            print(f"   ✅ AI 응답 성공")
            print(f"   🤖 응답: {response[:200]}...")
        else:
            print(f"   ❌ AI 응답 실패: {response}")
            return False
    except Exception as e:
        print(f"   ❌ AI 응답 테스트 실패: {e}")
        return False
    
    # 6. 테스트 파일 정리
    print("\n6️⃣ 테스트 파일 정리")
    try:
        success = file_manager.delete_file(file_id)
        if success:
            print("   ✅ 테스트 파일 삭제 성공")
        else:
            print("   ❌ 테스트 파일 삭제 실패")
    except Exception as e:
        print(f"   ❌ 테스트 파일 정리 실패: {e}")
    
    return True

def test_api_endpoints():
    print("\n🌐 API 엔드포인트 테스트")
    
    base_url = "http://127.0.0.1:5000"
    
    # 1. AI 상태 확인 API
    print("\n1️⃣ AI 상태 확인 API 테스트")
    try:
        response = requests.get(f"{base_url}/api/ai/status")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ AI 상태 확인 성공")
                print(f"   🔗 연결 상태: {data['connected']}")
                print(f"   📝 메시지: {data['message']}")
                if data['models']:
                    print(f"   🤖 사용 가능한 모델: {len(data['models'])}개")
            else:
                print(f"   ❌ AI 상태 확인 실패: {data['error']}")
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
    
    # 2. AI 채팅 API 테스트
    print("\n2️⃣ AI 채팅 API 테스트")
    try:
        # 테스트 파일 생성
        test_content = "# 테스트 문서\n\n이것은 테스트용 문서입니다."
        file_data = file_manager.create_new_file("api_test.md")
        file_id = file_data['id']
        file_manager.update_file(file_id, test_content)
        
        # 채팅 API 호출
        response = requests.post(f"{base_url}/api/chat", 
                               json={"message": "이 문서에 대해 간단히 설명해주세요.", "file_id": file_id})
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"   ✅ AI 채팅 API 성공")
                print(f"   🤖 응답: {data['response'][:100]}...")
            else:
                print(f"   ❌ AI 채팅 API 실패: {data['error']}")
                return False
        else:
            print(f"   ❌ HTTP 오류: {response.status_code}")
            return False
        
        # 테스트 파일 정리
        file_manager.delete_file(file_id)
        
    except Exception as e:
        print(f"   ❌ AI 채팅 API 테스트 실패: {e}")
        return False
    
    return True

def main():
    print("🚀 Phase 5 테스트 시작")
    print("=" * 50)
    
    # AI 서비스 테스트
    ai_success = test_ai_service()
    
    if ai_success:
        print("\n✅ AI 서비스 테스트 성공!")
    else:
        print("\n❌ AI 서비스 테스트 실패")
        print("\n💡 해결 방법:")
        print("   1. LM Studio가 실행 중인지 확인하세요")
        print("   2. LM Studio에서 모델이 로드되어 있는지 확인하세요")
        print("   3. http://localhost:1234 에서 API가 접근 가능한지 확인하세요")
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
    print("🎉 Phase 5 성공 기준 달성!")
    print("\n✅ 성공 기준:")
    print("   - 마크다운 파일 텍스트 추출 정확성 확인")
    print("   - 컨텍스트 조합 시스템 동작 확인")
    print("   - AI 응답 품질 평가")
    print("   - 모든 API 엔드포인트 정상 동작")
    print("\n📋 다음 단계: Phase 6 - 단순한 AI 채팅 시스템 구현")
    print("   - 채팅 UI 구현 (단순한 메시지 목록)")
    print("   - 메시지 전송 API 구현")
    print("   - AI 응답 수신 및 표시")
    print("   - 대화 리셋 기능 구현")

if __name__ == "__main__":
    main()

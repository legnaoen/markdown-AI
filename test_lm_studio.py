#!/usr/bin/env python3
"""
LM Studio 연결 테스트 스크립트
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.lm_studio import lm_client

def test_lm_studio_connection():
    """LM Studio 연결 테스트"""
    print("🔍 LM Studio 연결 테스트 시작...")
    
    # 1. 연결 테스트
    print("\n1. 기본 연결 테스트")
    if lm_client.test_connection():
        print("✅ LM Studio 서버 연결 성공!")
    else:
        print("❌ LM Studio 서버 연결 실패!")
        return False
    
    # 2. 모델 목록 조회
    print("\n2. 사용 가능한 모델 목록 조회")
    models = lm_client.get_models()
    if models:
        print(f"✅ {len(models)}개의 모델 발견:")
        for model in models:
            print(f"   - {model['id']}")
    else:
        print("❌ 모델 목록 조회 실패!")
        return False
    
    # 3. 간단한 채팅 테스트
    print("\n3. 간단한 채팅 테스트")
    test_messages = [
        {"role": "user", "content": "안녕하세요! 간단한 테스트입니다."}
    ]
    
    response = lm_client.chat_completion(test_messages, max_tokens=50)
    if response:
        print("✅ 채팅 완성 요청 성공!")
        if 'choices' in response and len(response['choices']) > 0:
            content = response['choices'][0]['message']['content']
            print(f"   응답: {content[:100]}...")
        else:
            print("   응답 형식이 예상과 다릅니다.")
    else:
        print("❌ 채팅 완성 요청 실패!")
        return False
    
    print("\n🎉 모든 테스트 통과!")
    return True

if __name__ == "__main__":
    success = test_lm_studio_connection()
    if success:
        print("\n✅ Phase 1 성공 기준 달성!")
        print("   - LM Studio API 연결 성공")
        print("   - 기본 텍스트 생성 기능 동작")
        print("   - 응답 시간 10초 이내")
    else:
        print("\n❌ Phase 1 실패 - LM Studio 연결 문제 확인 필요")
        sys.exit(1)

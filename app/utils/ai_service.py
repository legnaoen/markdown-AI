#!/usr/bin/env python3
"""
AI 서비스 유틸리티 - LM Studio API 연동
"""

import requests
import json
import time
from typing import Dict, List, Optional, Tuple
from app.utils.profile_manager import profile_manager

class AIService:
    """AI 서비스 클래스 - LM Studio API 연동"""
    
    def __init__(self, base_url: str = "http://localhost:1234/v1"):
        self.base_url = base_url
        self.chat_endpoint = f"{base_url}/chat/completions"
        self.timeout = 30  # 30초 타임아웃
    
    def test_connection(self) -> Tuple[bool, str]:
        """LM Studio 연결 테스트"""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=5)
            if response.status_code == 200:
                return True, "LM Studio 연결 성공"
            else:
                return False, f"LM Studio 응답 오류: {response.status_code}"
        except requests.exceptions.ConnectionError:
            return False, "LM Studio에 연결할 수 없습니다. LM Studio가 실행 중인지 확인하세요."
        except requests.exceptions.Timeout:
            return False, "LM Studio 연결 시간 초과"
        except Exception as e:
            return False, f"LM Studio 연결 오류: {str(e)}"
    
    def extract_markdown_text(self, markdown_content: str) -> str:
        """마크다운 텍스트에서 순수 텍스트 추출"""
        if not markdown_content:
            return ""
        
        # 기본적인 마크다운 태그 제거
        import re
        
        # 코드 블록 제거 (```로 둘러싸인 부분)
        content = re.sub(r'```[\s\S]*?```', '', markdown_content)
        
        # 인라인 코드 제거 (`로 둘러싸인 부분)
        content = re.sub(r'`[^`]*`', '', content)
        
        # 헤더 태그 제거 (#, ##, ### 등)
        content = re.sub(r'^#{1,6}\s+', '', content, flags=re.MULTILINE)
        
        # 굵은 글씨, 기울임 글씨 제거 (** 또는 __)
        content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)
        content = re.sub(r'__([^_]+)__', r'\1', content)
        
        # 링크 제거 [텍스트](URL)
        content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)
        
        # 이미지 제거 ![alt](URL)
        content = re.sub(r'!\[([^\]]*)\]\([^)]+\)', '', content)
        
        # 리스트 마커 제거 (-, *, +)
        content = re.sub(r'^[\s]*[-*+]\s+', '', content, flags=re.MULTILINE)
        
        # 번호 리스트 제거 (1. 2. 등)
        content = re.sub(r'^[\s]*\d+\.\s+', '', content, flags=re.MULTILINE)
        
        # 인용 블록 제거 (> 로 시작하는 줄)
        content = re.sub(r'^>\s+', '', content, flags=re.MULTILINE)
        
        # 수평선 제거 (---, ***, ___)
        content = re.sub(r'^[-*_]{3,}$', '', content, flags=re.MULTILINE)
        
        # 빈 줄 정리
        content = re.sub(r'\n\s*\n', '\n\n', content)
        
        # 앞뒤 공백 제거
        content = content.strip()
        
        return content
    
    def build_context(self, markdown_content: str, user_message: str) -> str:
        """컨텍스트 조합 (시스템 프롬프트 + 마크다운 내용 + 사용자 질문)"""
        # 현재 프로파일 가져오기
        current_profile = profile_manager.get_current_profile()
        if not current_profile:
            return f"사용자 질문: {user_message}"
        
        system_prompt = current_profile.get('system_prompt', '')
        
        # 마크다운 텍스트 추출
        markdown_text = self.extract_markdown_text(markdown_content)
        
        # 컨텍스트 길이 제한 (설정에서 가져오기)
        settings = profile_manager.get_settings()
        max_context_length = settings.get('ai_settings', {}).get('max_context_length', 4000)
        
        # 마크다운 텍스트 길이 제한
        if len(markdown_text) > max_context_length:
            markdown_text = markdown_text[:max_context_length] + "..."
        
        # 컨텍스트 조합
        context = f"""시스템 프롬프트:
{system_prompt}

마크다운 문서 내용:
{markdown_text}

사용자 질문:
{user_message}

위의 마크다운 문서 내용을 바탕으로 사용자의 질문에 답변해주세요."""
        
        return context
    
    def send_message(self, markdown_content: str, user_message: str) -> Tuple[bool, str]:
        """AI에게 메시지 전송 및 응답 받기"""
        try:
            # 컨텍스트 조합
            context = self.build_context(markdown_content, user_message)
            
            # LM Studio API 요청 데이터
            request_data = {
                "model": "local-model",  # LM Studio는 모델명을 무시하고 로드된 모델 사용
                "messages": [
                    {
                        "role": "user",
                        "content": context
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 1000,
                "stream": False
            }
            
            # API 요청
            response = requests.post(
                self.chat_endpoint,
                json=request_data,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # 응답에서 텍스트 추출
                if 'choices' in data and len(data['choices']) > 0:
                    ai_response = data['choices'][0]['message']['content']
                    return True, ai_response
                else:
                    return False, "AI 응답 형식이 올바르지 않습니다."
            else:
                return False, f"LM Studio API 오류: {response.status_code} - {response.text}"
                
        except requests.exceptions.Timeout:
            return False, "AI 응답 시간 초과 (30초)"
        except requests.exceptions.ConnectionError:
            return False, "LM Studio에 연결할 수 없습니다."
        except json.JSONDecodeError:
            return False, "LM Studio 응답을 파싱할 수 없습니다."
        except Exception as e:
            return False, f"AI 서비스 오류: {str(e)}"
    
    def send_message_with_context(self, context_messages: List[Dict], user_message: str) -> Tuple[bool, str]:
        """컨텍스트 메시지 리스트를 포함한 메시지 전송"""
        try:
            # 사용자 메시지 추가
            messages = context_messages.copy()
            messages.append({
                "role": "user",
                "content": user_message
            })
            
            # LM Studio API 요청 데이터
            request_data = {
                "model": "local-model",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1000,
                "stream": False
            }
            
            # API 요청
            response = requests.post(
                self.chat_endpoint,
                json=request_data,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # 응답에서 텍스트 추출
                if 'choices' in data and len(data['choices']) > 0:
                    ai_response = data['choices'][0]['message']['content']
                    return True, ai_response
                else:
                    return False, "AI 응답 형식이 올바르지 않습니다."
            else:
                return False, f"LM Studio API 오류: {response.status_code} - {response.text}"
                
        except requests.exceptions.Timeout:
            return False, "AI 응답 시간 초과 (30초)"
        except requests.exceptions.ConnectionError:
            return False, "LM Studio에 연결할 수 없습니다."
        except json.JSONDecodeError:
            return False, "LM Studio 응답을 파싱할 수 없습니다."
        except Exception as e:
            return False, f"AI 서비스 오류: {str(e)}"
    
    def get_available_models(self) -> List[Dict]:
        """사용 가능한 모델 목록 조회"""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            else:
                return []
        except:
            return []

# 전역 인스턴스 생성
ai_service = AIService()

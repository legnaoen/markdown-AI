#!/usr/bin/env python3
"""
채팅 관리 유틸리티 - 대화 히스토리 및 컨텍스트 관리
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from app.utils.ai_service import ai_service
from app.utils.profile_manager import profile_manager

class ChatManager:
    """채팅 관리 클래스 - 대화 히스토리 및 컨텍스트 관리"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.chat_history_file = os.path.join(data_dir, "chat_history.json")
        self.current_session_id = None
        self.current_messages = []
        os.makedirs(data_dir, exist_ok=True)
        self._load_chat_history()
    
    def _load_chat_history(self):
        """채팅 히스토리 로드"""
        try:
            if os.path.exists(self.chat_history_file):
                with open(self.chat_history_file, 'r', encoding='utf-8') as f:
                    self.chat_history = json.load(f)
            else:
                self.chat_history = {"sessions": {}}
        except (FileNotFoundError, json.JSONDecodeError):
            self.chat_history = {"sessions": {}}
    
    def _save_chat_history(self):
        """채팅 히스토리 저장"""
        with open(self.chat_history_file, 'w', encoding='utf-8') as f:
            json.dump(self.chat_history, f, ensure_ascii=False, indent=2)
    
    def create_new_session(self, session_name: str = None) -> str:
        """새 채팅 세션 생성"""
        import uuid
        
        session_id = str(uuid.uuid4())
        if not session_name:
            session_name = f"대화 {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        self.chat_history["sessions"][session_id] = {
            "name": session_name,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "messages": []
        }
        
        self.current_session_id = session_id
        self.current_messages = []
        self._save_chat_history()
        
        return session_id
    
    def load_session(self, session_id: str) -> bool:
        """채팅 세션 로드"""
        if session_id in self.chat_history["sessions"]:
            self.current_session_id = session_id
            self.current_messages = self.chat_history["sessions"][session_id]["messages"].copy()
            return True
        return False
    
    def get_session_list(self) -> List[Dict]:
        """세션 목록 반환"""
        sessions = []
        for session_id, session_data in self.chat_history["sessions"].items():
            sessions.append({
                "id": session_id,
                "name": session_data["name"],
                "created_at": session_data["created_at"],
                "updated_at": session_data["updated_at"],
                "message_count": len(session_data["messages"])
            })
        
        # 최신 순으로 정렬
        sessions.sort(key=lambda x: x["updated_at"], reverse=True)
        return sessions
    
    def add_message(self, role: str, content: str, file_id: str = None) -> Dict:
        """메시지 추가"""
        if not self.current_session_id:
            self.create_new_session()
        
        message = {
            "id": f"msg_{len(self.current_messages)}_{datetime.now().timestamp()}",
            "role": role,
            "content": content,
            "file_id": file_id,
            "timestamp": datetime.now().isoformat()
        }
        
        self.current_messages.append(message)
        
        # 세션 업데이트
        self.chat_history["sessions"][self.current_session_id]["messages"] = self.current_messages
        self.chat_history["sessions"][self.current_session_id]["updated_at"] = datetime.now().isoformat()
        
        self._save_chat_history()
        return message
    
    def get_current_messages(self) -> List[Dict]:
        """현재 세션의 메시지 목록 반환"""
        return self.current_messages.copy()
    
    def clear_current_session(self):
        """현재 세션 메시지 초기화"""
        if self.current_session_id:
            self.current_messages = []
            self.chat_history["sessions"][self.current_session_id]["messages"] = []
            self.chat_history["sessions"][self.current_session_id]["updated_at"] = datetime.now().isoformat()
            self._save_chat_history()
    
    def delete_session(self, session_id: str) -> bool:
        """세션 삭제"""
        if session_id in self.chat_history["sessions"]:
            del self.chat_history["sessions"][session_id]
            
            # 현재 세션이 삭제된 경우 초기화
            if self.current_session_id == session_id:
                self.current_session_id = None
                self.current_messages = []
            
            self._save_chat_history()
            return True
        return False
    
    def send_message_with_context(self, user_message: str, file_id: str = None, file_content: str = "") -> Tuple[bool, str]:
        """컨텍스트를 포함한 메시지 전송"""
        # 사용자 메시지 추가
        self.add_message("user", user_message, file_id)
        
        # 대화 컨텍스트 구성
        context_messages = self._build_conversation_context(file_content)
        
        try:
            # AI 서비스로 메시지 전송 (컨텍스트 포함)
            success, response = ai_service.send_message_with_context(context_messages, user_message)
            
            if success:
                # AI 응답 추가
                self.add_message("assistant", response, file_id)
                return True, response
            else:
                # 오류 메시지 추가
                error_msg = f"오류: {response}"
                self.add_message("assistant", error_msg, file_id)
                return False, response
                
        except Exception as e:
            error_msg = f"시스템 오류: {str(e)}"
            self.add_message("assistant", error_msg, file_id)
            return False, error_msg
    
    def _build_conversation_context(self, file_content: str = "") -> List[Dict]:
        """대화 컨텍스트 구성"""
        # 현재 프로파일 가져오기
        current_profile = profile_manager.get_current_profile()
        system_prompt = current_profile.get('system_prompt', '') if current_profile else ''
        
        # 시스템 메시지 추가
        context_messages = []
        if system_prompt:
            context_messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        # 파일 내용이 있는 경우 컨텍스트로 추가
        if file_content:
            extracted_content = ai_service.extract_markdown_text(file_content)
            if extracted_content:
                context_messages.append({
                    "role": "system",
                    "content": f"참고할 문서 내용:\n{extracted_content}"
                })
        
        # 이전 대화 메시지들 추가 (최근 10개)
        recent_messages = self.current_messages[-10:] if len(self.current_messages) > 10 else self.current_messages
        for msg in recent_messages:
            context_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        return context_messages
    
    def get_session_info(self, session_id: str = None) -> Optional[Dict]:
        """세션 정보 반환"""
        target_id = session_id or self.current_session_id
        if target_id and target_id in self.chat_history["sessions"]:
            session_data = self.chat_history["sessions"][target_id].copy()
            session_data["id"] = target_id
            return session_data
        return None

# 전역 인스턴스 생성
chat_manager = ChatManager()

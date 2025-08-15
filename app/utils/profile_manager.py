#!/usr/bin/env python3
"""
AI 프로파일 관리 유틸리티
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Optional
import yaml

class AIProfileManager:
    """AI 프로파일 관리 클래스"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.settings_file = os.path.join(data_dir, "settings.json")
        self.profiles_file = os.path.join(data_dir, "ai_profiles.json")
        os.makedirs(data_dir, exist_ok=True)
        self._init_default_profiles()
        self._load_settings()
    
    def _init_default_profiles(self):
        """기본 AI 프로파일 초기화"""
        if not os.path.exists(self.profiles_file):
            default_profiles = {
                "profiles": {
                    "default": {
                        "name": "기본 프로파일",
                        "description": "일반적인 대화 및 문서 분석을 위한 기본 프로파일",
                        "system_prompt": """당신은 도움이 되는 AI 어시스턴트입니다. 
사용자가 제공하는 마크다운 문서의 내용을 바탕으로 질문에 답변해주세요.
답변은 친근하고 이해하기 쉽게 작성해주세요.""",
                        "created_at": datetime.now().isoformat(),
                        "updated_at": datetime.now().isoformat()
                    },
                    "writer": {
                        "name": "작가 프로파일",
                        "description": "글쓰기 및 문서 작성에 특화된 프로파일",
                        "system_prompt": """당신은 전문적인 글쓰기 어시스턴트입니다.
사용자가 제공하는 마크다운 문서를 바탕으로 글쓰기, 편집, 구조화에 도움을 드립니다.
명확하고 논리적인 글쓰기를 지향합니다.""",
                        "created_at": datetime.now().isoformat(),
                        "updated_at": datetime.now().isoformat()
                    },
                    "analyst": {
                        "name": "분석가 프로파일",
                        "description": "데이터 분석 및 인사이트 도출에 특화된 프로파일",
                        "system_prompt": """당신은 데이터 분석 전문가입니다.
사용자가 제공하는 마크다운 문서의 내용을 분석하고, 
패턴, 트렌드, 인사이트를 도출하여 답변해주세요.
객관적이고 정확한 분석을 제공합니다.""",
                        "created_at": datetime.now().isoformat(),
                        "updated_at": datetime.now().isoformat()
                    }
                },
                "current_profile": "default"
            }
            self._save_profiles(default_profiles)
    
    def _load_settings(self):
        """설정 파일 로드"""
        if not os.path.exists(self.settings_file):
            default_settings = {
                "ai_settings": {
                    "current_profile": "default",
                    "auto_save": True,
                    "max_context_length": 4000
                },
                "ui_settings": {
                    "theme": "light",
                    "font_size": "medium"
                },
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            self._save_settings(default_settings)
    
    def _save_profiles(self, profiles: Dict):
        """프로파일 저장"""
        with open(self.profiles_file, 'w', encoding='utf-8') as f:
            json.dump(profiles, f, ensure_ascii=False, indent=2)
    
    def _save_settings(self, settings: Dict):
        """설정 저장"""
        with open(self.settings_file, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    
    def _load_profiles(self) -> Dict:
        """프로파일 로드"""
        try:
            with open(self.profiles_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"profiles": {}, "current_profile": "default"}
    
    def _load_settings_data(self) -> Dict:
        """설정 데이터 로드"""
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def get_all_profiles(self) -> List[Dict]:
        """모든 프로파일 목록 반환"""
        profiles_data = self._load_profiles()
        profiles = []
        
        for profile_id, profile in profiles_data.get("profiles", {}).items():
            profiles.append({
                "id": profile_id,
                "name": profile.get("name", "Unknown"),
                "description": profile.get("description", ""),
                "is_current": profile_id == profiles_data.get("current_profile", "default")
            })
        
        return profiles
    
    def get_current_profile(self) -> Optional[Dict]:
        """현재 선택된 프로파일 반환"""
        profiles_data = self._load_profiles()
        current_id = profiles_data.get("current_profile", "default")
        
        if current_id in profiles_data.get("profiles", {}):
            profile = profiles_data["profiles"][current_id].copy()
            profile["id"] = current_id
            return profile
        
        return None
    
    def get_profile(self, profile_id: str) -> Optional[Dict]:
        """특정 프로파일 반환"""
        profiles_data = self._load_profiles()
        
        if profile_id in profiles_data.get("profiles", {}):
            profile = profiles_data["profiles"][profile_id].copy()
            profile["id"] = profile_id
            return profile
        
        return None
    
    def set_current_profile(self, profile_id: str) -> bool:
        """현재 프로파일 설정"""
        profiles_data = self._load_profiles()
        
        if profile_id in profiles_data.get("profiles", {}):
            profiles_data["current_profile"] = profile_id
            self._save_profiles(profiles_data)
            
            # 설정 파일도 업데이트
            settings = self._load_settings_data()
            if "ai_settings" not in settings:
                settings["ai_settings"] = {}
            settings["ai_settings"]["current_profile"] = profile_id
            settings["updated_at"] = datetime.now().isoformat()
            self._save_settings(settings)
            
            return True
        
        return False
    
    def create_profile(self, name: str, system_prompt: str) -> str:
        """새 프로파일 생성"""
        import uuid
        
        profile_id = str(uuid.uuid4())
        profiles_data = self._load_profiles()
        
        if "profiles" not in profiles_data:
            profiles_data["profiles"] = {}
        
        profiles_data["profiles"][profile_id] = {
            "name": name,
            "system_prompt": system_prompt,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        self._save_profiles(profiles_data)
        return profile_id
    
    def update_profile(self, profile_id: str, name: str, system_prompt: str) -> bool:
        """프로파일 수정"""
        profiles_data = self._load_profiles()
        
        if profile_id in profiles_data.get("profiles", {}):
            profiles_data["profiles"][profile_id]["name"] = name
            profiles_data["profiles"][profile_id]["system_prompt"] = system_prompt
            profiles_data["profiles"][profile_id]["updated_at"] = datetime.now().isoformat()
            self._save_profiles(profiles_data)
            return True
        return False
    
    def delete_profile(self, profile_id: str) -> bool:
        """프로파일 삭제"""
        profiles_data = self._load_profiles()
        
        if profile_id in profiles_data.get("profiles", {}):
            profile = profiles_data["profiles"][profile_id]
            
            # 기본 프로파일은 삭제 불가
            if profile_id == profiles_data.get("current_profile", "default"):
                return False
            
            del profiles_data["profiles"][profile_id]
            self._save_profiles(profiles_data)
            return True
        return False
        
        self._save_profiles(profiles_data)
        
        return self.get_profile(profile_id)
    
    def update_profile(self, profile_id: str, name: str = None, description: str = None, system_prompt: str = None) -> bool:
        """프로파일 업데이트"""
        profiles_data = self._load_profiles()
        
        if profile_id not in profiles_data.get("profiles", {}):
            return False
        
        profile = profiles_data["profiles"][profile_id]
        
        if name is not None:
            profile["name"] = name
        if description is not None:
            profile["description"] = description
        if system_prompt is not None:
            profile["system_prompt"] = system_prompt
        
        profile["updated_at"] = datetime.now().isoformat()
        
        self._save_profiles(profiles_data)
        return True
    
    def delete_profile(self, profile_id: str) -> bool:
        """프로파일 삭제"""
        profiles_data = self._load_profiles()
        
        if profile_id not in profiles_data.get("profiles", {}):
            return False
        
        # 기본 프로파일은 삭제 불가
        if profile_id == "default":
            return False
        
        # 현재 프로파일이 삭제되는 경우 기본 프로파일로 변경
        if profile_id == profiles_data.get("current_profile"):
            profiles_data["current_profile"] = "default"
        
        del profiles_data["profiles"][profile_id]
        self._save_profiles(profiles_data)
        
        # 설정 파일도 업데이트
        settings = self._load_settings_data()
        if "ai_settings" in settings and settings["ai_settings"].get("current_profile") == profile_id:
            settings["ai_settings"]["current_profile"] = "default"
            settings["updated_at"] = datetime.now().isoformat()
            self._save_settings(settings)
        
        return True
    
    def get_settings(self) -> Dict:
        """전체 설정 반환"""
        return self._load_settings_data()
    
    def update_settings(self, settings: Dict) -> bool:
        """설정 업데이트"""
        try:
            current_settings = self._load_settings_data()
            current_settings.update(settings)
            current_settings["updated_at"] = datetime.now().isoformat()
            self._save_settings(current_settings)
            return True
        except Exception:
            return False

# 전역 인스턴스 생성
profile_manager = AIProfileManager()

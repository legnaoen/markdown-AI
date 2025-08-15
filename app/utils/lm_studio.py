import requests
import json
import yaml
from typing import Dict, List, Optional

class LMStudioClient:
    def __init__(self, config_path: str = "config/settings.yaml"):
        """LM Studio 클라이언트 초기화"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        self.api_url = config['lm_studio']['api_url']
        self.chat_endpoint = config['lm_studio']['chat_endpoint']
        self.models_endpoint = config['lm_studio']['models_endpoint']
        self.default_model = config['lm_studio']['default_model']
        self.timeout = config['lm_studio']['timeout']
        
        self.chat_url = f"{self.api_url}{self.chat_endpoint}"
        self.models_url = f"{self.api_url}{self.models_endpoint}"
    
    def get_models(self) -> List[Dict]:
        """사용 가능한 모델 목록 조회"""
        try:
            response = requests.get(self.models_url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            return data.get('data', [])
        except requests.RequestException as e:
            print(f"모델 목록 조회 실패: {e}")
            return []
    
    def chat_completion(self, 
                       messages: List[Dict], 
                       model: Optional[str] = None,
                       max_tokens: int = 1000,
                       temperature: float = 0.7) -> Optional[Dict]:
        """채팅 완성 요청"""
        if model is None:
            model = self.default_model
            
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            response = requests.post(
                self.chat_url, 
                json=payload, 
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"채팅 완성 요청 실패: {e}")
            return None
    
    def test_connection(self) -> bool:
        """LM Studio 연결 테스트"""
        try:
            models = self.get_models()
            return len(models) > 0
        except Exception as e:
            print(f"연결 테스트 실패: {e}")
            return False

# 전역 인스턴스
lm_client = LMStudioClient()

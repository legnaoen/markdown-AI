#!/usr/bin/env python3
"""
Markdown AI Chatbot 메인 애플리케이션
"""

import sys
import os
import yaml

# 프로젝트 루트를 Python 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app

def load_config():
    """설정 파일 로드"""
    config_path = os.path.join(project_root, 'config', 'settings.yaml')
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def main():
    """메인 함수"""
    config = load_config()
    
    app = create_app()
    
    print(f"🚀 Markdown AI Chatbot 시작 중...")
    print(f"   서버: {config['app']['host']}:{config['app']['port']}")
    print(f"   디버그 모드: {config['app']['debug']}")
    print(f"   LM Studio: {config['lm_studio']['api_url']}")
    
    app.run(
        host=config['app']['host'],
        port=config['app']['port'],
        debug=config['app']['debug']
    )

if __name__ == '__main__':
    main()

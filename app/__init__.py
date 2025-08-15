from flask import Flask
import yaml
import os

def create_app():
    """Flask 애플리케이션 팩토리 함수"""
    # 프로젝트 루트 경로
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 템플릿과 정적 파일 경로 설정
    template_dir = os.path.join(project_root, 'templates')
    static_dir = os.path.join(project_root, 'static')
    
    app = Flask(__name__, 
                template_folder=template_dir,
                static_folder=static_dir)
    
    # 설정 로드
    config_path = os.path.join(project_root, 'config', 'settings.yaml')
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Flask 설정
    app.config['SECRET_KEY'] = config['app']['secret_key']
    app.config['DEBUG'] = config['app']['debug']
    app.config['MAX_CONTENT_LENGTH'] = config['upload']['max_file_size']
    
    # 블루프린트 등록
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)
    
    return app

from flask import Blueprint, render_template, request, jsonify
import os
import sys

# 프로젝트 루트를 Python 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from app.utils.file_manager import file_manager
from app.utils.profile_manager import profile_manager
from app.utils.ai_service import ai_service
from app.utils.chat_manager import chat_manager
from app.utils.markdown_renderer import markdown_renderer

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@main_bp.route('/api/health')
def health_check():
    """헬스 체크 API"""
    return jsonify({
        'status': 'healthy',
        'message': 'Markdown AI Chatbot is running'
    })

# 마크다운 파일 관리 API
@main_bp.route('/api/files', methods=['GET'])
def get_files():
    """파일 목록 조회"""
    try:
        files = file_manager.get_file_list()
        return jsonify({
            'success': True,
            'files': files
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/files', methods=['POST'])
def upload_file():
    """파일 업로드"""
    try:
        # 파일 업로드 처리
        if 'file' in request.files:
            file = request.files['file']
            if file.filename == '':
                return jsonify({
                    'success': False,
                    'error': '파일이 선택되지 않았습니다'
                }), 400
            
            # 파일 확장자 검증
            if not file.filename.lower().endswith('.md'):
                return jsonify({
                    'success': False,
                    'error': '마크다운 파일(.md)만 업로드 가능합니다'
                }), 400
            
            # 파일 내용 읽기
            content = file.read().decode('utf-8')
            
            # 파일 내용 검증
            if not file_manager.validate_file_content(content):
                return jsonify({
                    'success': False,
                    'error': '파일 크기가 너무 크거나 내용이 유효하지 않습니다'
                }), 400
            
            # 파일 업로드
            file_data = file_manager.upload_file(content, file.filename)
            
            return jsonify({
                'success': True,
                'file': file_data
            })
        
        # 텍스트 내용으로 업로드
        elif request.is_json:
            data = request.get_json()
            content = data.get('content', '')
            filename = data.get('filename', '')
            
            if not content:
                return jsonify({
                    'success': False,
                    'error': '파일 내용이 필요합니다'
                }), 400
            
            # 파일 내용 검증
            if not file_manager.validate_file_content(content):
                return jsonify({
                    'success': False,
                    'error': '파일 크기가 너무 크거나 내용이 유효하지 않습니다'
                }), 400
            
            # 파일 업로드
            file_data = file_manager.upload_file(content, filename)
            
            return jsonify({
                'success': True,
                'file': file_data
            })
        
        else:
            return jsonify({
                'success': False,
                'error': '파일 또는 내용이 필요합니다'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/files/new', methods=['POST'])
def create_new_file():
    """새 파일 생성"""
    try:
        data = request.get_json() or {}
        filename = data.get('filename', '')
        
        file_data = file_manager.create_new_file(filename)
        
        return jsonify({
            'success': True,
            'file': file_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/files/<file_id>', methods=['GET'])
def get_file(file_id):
    """파일 조회"""
    try:
        file_data = file_manager.get_file(file_id)
        
        if not file_data:
            return jsonify({
                'success': False,
                'error': '파일을 찾을 수 없습니다'
            }), 404
        
        return jsonify({
            'success': True,
            'file': file_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/files/<file_id>', methods=['PUT'])
def update_file(file_id):
    """파일 업데이트"""
    try:
        data = request.get_json()
        
        if not data or 'content' not in data:
            return jsonify({
                'success': False,
                'error': '파일 내용이 필요합니다'
            }), 400
        
        content = data['content']
        
        # 파일 내용 검증
        if not file_manager.validate_file_content(content):
            return jsonify({
                'success': False,
                'error': '파일 크기가 너무 크거나 내용이 유효하지 않습니다'
            }), 400
        
        file_data = file_manager.update_file(file_id, content)
        
        return jsonify({
            'success': True,
            'file': file_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/files/<file_id>', methods=['DELETE'])
def delete_file(file_id):
    """파일 삭제"""
    try:
        success = file_manager.delete_file(file_id)
        
        if not success:
            return jsonify({
                'success': False,
                'error': '파일 삭제에 실패했습니다'
            }), 500
        
        return jsonify({
            'success': True,
            'message': '파일이 삭제되었습니다'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# AI 채팅 API
@main_bp.route('/api/chat', methods=['POST'])
def send_chat_message():
    """AI 채팅 메시지 전송 (컨텍스트 포함)"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        file_id = data.get('file_id')
        
        if not message:
            return jsonify({
                'success': False,
                'error': '메시지가 필요합니다.'
            }), 400
        
        # 마크다운 파일 내용 가져오기
        markdown_content = ""
        if file_id:
            file_data = file_manager.get_file(file_id)
            if file_data:
                markdown_content = file_data.get('content', '')
        
        # 채팅 매니저로 메시지 전송 (컨텍스트 포함)
        success, response = chat_manager.send_message_with_context(message, file_id, markdown_content)
        
        if success:
            return jsonify({
                'success': True,
                'response': response
            })
        else:
            return jsonify({
                'success': False,
                'error': response
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 채팅 세션 관리 API
@main_bp.route('/api/chat/sessions', methods=['GET'])
def get_chat_sessions():
    """채팅 세션 목록 조회"""
    try:
        sessions = chat_manager.get_session_list()
        return jsonify({
            'success': True,
            'sessions': sessions
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/chat/sessions', methods=['POST'])
def create_chat_session():
    """새 채팅 세션 생성"""
    try:
        data = request.get_json() or {}
        session_name = data.get('name')
        
        session_id = chat_manager.create_new_session(session_name)
        
        return jsonify({
            'success': True,
            'session_id': session_id
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/chat/sessions/<session_id>', methods=['GET'])
def get_chat_session(session_id):
    """채팅 세션 조회"""
    try:
        session_info = chat_manager.get_session_info(session_id)
        if session_info:
            return jsonify({
                'success': True,
                'session': session_info
            })
        else:
            return jsonify({
                'success': False,
                'error': '세션을 찾을 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/chat/sessions/<session_id>', methods=['PUT'])
def load_chat_session(session_id):
    """채팅 세션 로드"""
    try:
        success = chat_manager.load_session(session_id)
        if success:
            session_info = chat_manager.get_session_info(session_id)
            return jsonify({
                'success': True,
                'session': session_info
            })
        else:
            return jsonify({
                'success': False,
                'error': '세션을 찾을 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/chat/sessions/<session_id>', methods=['DELETE'])
def delete_chat_session(session_id):
    """채팅 세션 삭제"""
    try:
        success = chat_manager.delete_session(session_id)
        if success:
            return jsonify({
                'success': True,
                'message': '세션이 삭제되었습니다.'
            })
        else:
            return jsonify({
                'success': False,
                'error': '세션을 찾을 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/chat/current', methods=['GET'])
def get_current_chat():
    """현재 채팅 세션 정보 조회"""
    try:
        session_info = chat_manager.get_session_info()
        if session_info:
            return jsonify({
                'success': True,
                'session': session_info
            })
        else:
            return jsonify({
                'success': True,
                'session': None
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/chat/clear', methods=['POST'])
def clear_current_chat():
    """현재 채팅 세션 초기화"""
    try:
        chat_manager.clear_current_session()
        return jsonify({
            'success': True,
            'message': '채팅이 초기화되었습니다.'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/ai/status', methods=['GET'])
def get_ai_status():
    """AI 서비스 상태 확인"""
    try:
        success, message = ai_service.test_connection()
        models = ai_service.get_available_models()
        
        return jsonify({
            'success': True,
            'connected': success,
            'message': message,
            'models': models
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# AI 프로파일 관리 API
@main_bp.route('/api/profiles', methods=['GET'])
def get_profiles():
    """프로파일 목록 조회"""
    try:
        profiles = profile_manager.get_all_profiles()
        current_profile = profile_manager.get_current_profile()
        
        return jsonify({
            'success': True,
            'profiles': profiles,
            'current_profile': current_profile
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/profiles/<profile_id>', methods=['GET'])
def get_profile(profile_id):
    """특정 프로파일 조회"""
    try:
        profile = profile_manager.get_profile(profile_id)
        if profile:
            return jsonify({
                'success': True,
                'profile': profile
            })
        else:
            return jsonify({
                'success': False,
                'error': '프로파일을 찾을 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/profiles/current', methods=['GET'])
def get_current_profile():
    """현재 프로파일 조회"""
    try:
        profile = profile_manager.get_current_profile()
        if profile:
            return jsonify({
                'success': True,
                'profile': profile
            })
        else:
            return jsonify({
                'success': False,
                'error': '현재 프로파일을 찾을 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/profiles/current', methods=['PUT'])
def set_current_profile():
    """현재 프로파일 설정"""
    try:
        data = request.get_json()
        profile_id = data.get('profile_id')
        
        if not profile_id:
            return jsonify({
                'success': False,
                'error': '프로파일 ID가 필요합니다.'
            }), 400
        
        success = profile_manager.set_current_profile(profile_id)
        if success:
            return jsonify({
                'success': True,
                'message': '현재 프로파일이 변경되었습니다.'
            })
        else:
            return jsonify({
                'success': False,
                'error': '프로파일을 찾을 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/profiles', methods=['POST'])
def create_profile():
    """새 프로파일 생성"""
    try:
        data = request.get_json()
        name = data.get('name')
        description = data.get('description', '')
        system_prompt = data.get('system_prompt')
        
        if not name or not system_prompt:
            return jsonify({
                'success': False,
                'error': '이름과 시스템 프롬프트가 필요합니다.'
            }), 400
        
        profile = profile_manager.create_profile(name, description, system_prompt)
        if profile:
            return jsonify({
                'success': True,
                'profile': profile,
                'message': '프로파일이 생성되었습니다.'
            })
        else:
            return jsonify({
                'success': False,
                'error': '프로파일 생성에 실패했습니다.'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/profiles/<profile_id>', methods=['PUT'])
def update_profile(profile_id):
    """프로파일 업데이트"""
    try:
        data = request.get_json()
        name = data.get('name')
        description = data.get('description')
        system_prompt = data.get('system_prompt')
        
        success = profile_manager.update_profile(profile_id, name, description, system_prompt)
        if success:
            profile = profile_manager.get_profile(profile_id)
            return jsonify({
                'success': True,
                'profile': profile,
                'message': '프로파일이 업데이트되었습니다.'
            })
        else:
            return jsonify({
                'success': False,
                'error': '프로파일을 찾을 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/profiles/<profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    """프로파일 삭제"""
    try:
        success = profile_manager.delete_profile(profile_id)
        if success:
            return jsonify({
                'success': True,
                'message': '프로파일이 삭제되었습니다.'
            })
        else:
            return jsonify({
                'success': False,
                'error': '프로파일을 찾을 수 없거나 삭제할 수 없습니다.'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/settings', methods=['GET'])
def get_settings():
    """설정 조회"""
    try:
        settings = profile_manager.get_settings()
        return jsonify({
            'success': True,
            'settings': settings
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@main_bp.route('/api/settings', methods=['PUT'])
def update_settings():
    """설정 업데이트"""
    try:
        data = request.get_json()
        success = profile_manager.update_settings(data)
        if success:
            return jsonify({
                'success': True,
                'message': '설정이 업데이트되었습니다.'
            })
        else:
            return jsonify({
                'success': False,
                'error': '설정 업데이트에 실패했습니다.'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 마크다운 렌더링 API
@main_bp.route('/api/render', methods=['POST'])
def render_markdown():
    """마크다운을 HTML로 렌더링"""
    try:
        data = request.get_json()
        markdown_content = data.get('content', '')
        
        if not markdown_content:
            return jsonify({
                'success': False,
                'error': '마크다운 내용이 필요합니다.'
            }), 400
        
        # 마크다운 렌더링
        html_content = markdown_renderer.render_markdown(markdown_content)
        
        return jsonify({
            'success': True,
            'html': html_content
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 파일 내보내기 API
@main_bp.route('/api/export/<file_id>', methods=['GET'])
def export_file(file_id):
    """파일 내보내기 (다운로드)"""
    try:
        file_data = file_manager.get_file(file_id)
        
        if not file_data:
            return jsonify({
                'success': False,
                'error': '파일을 찾을 수 없습니다.'
            }), 404
        
        from flask import send_file
        import io
        
        # 파일 내용을 메모리에 저장
        file_content = file_data['content']
        file_stream = io.BytesIO(file_content.encode('utf-8'))
        file_stream.seek(0)
        
        return send_file(
            file_stream,
            as_attachment=True,
            download_name=file_data['filename'],
            mimetype='text/markdown'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

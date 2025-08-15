#!/usr/bin/env python3
"""
마크다운 파일 관리 유틸리티
"""

import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional
import yaml

class MarkdownFileManager:
    """마크다운 파일 관리 클래스"""
    
    def __init__(self, data_dir: str = "data/markdown_files"):
        """초기화"""
        self.data_dir = data_dir
        self.files_index = os.path.join(data_dir, "files_index.json")
        
        # 데이터 디렉토리 생성
        os.makedirs(data_dir, exist_ok=True)
        
        # 파일 인덱스 초기화
        self._init_files_index()
    
    def _init_files_index(self):
        """파일 인덱스 초기화"""
        if not os.path.exists(self.files_index):
            self._save_files_index({})
    
    def _load_files_index(self) -> Dict:
        """파일 인덱스 로드"""
        try:
            with open(self.files_index, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def _save_files_index(self, index: Dict):
        """파일 인덱스 저장"""
        with open(self.files_index, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
    
    def _generate_file_id(self) -> str:
        """고유 파일 ID 생성"""
        return str(uuid.uuid4())
    
    def _get_file_path(self, file_id: str) -> str:
        """파일 경로 반환"""
        return os.path.join(self.data_dir, f"{file_id}.json")
    
    def upload_file(self, file_content: str, original_filename: str = None) -> Dict:
        """파일 업로드"""
        try:
            # 파일 ID 생성
            file_id = self._generate_file_id()
            
            # 파일 메타데이터 생성
            now = datetime.now().isoformat()
            file_data = {
                "id": file_id,
                "filename": original_filename or f"document_{now[:10]}.md",
                "content": file_content,
                "created_at": now,
                "updated_at": now
            }
            
            # 파일 저장
            file_path = self._get_file_path(file_id)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(file_data, f, ensure_ascii=False, indent=2)
            
            # 인덱스 업데이트
            index = self._load_files_index()
            index[file_id] = {
                "id": file_id,
                "filename": file_data["filename"],
                "created_at": file_data["created_at"],
                "updated_at": file_data["updated_at"]
            }
            self._save_files_index(index)
            
            return file_data
            
        except Exception as e:
            raise Exception(f"파일 업로드 실패: {str(e)}")
    
    def create_new_file(self, filename: str = None) -> Dict:
        """새 파일 생성"""
        try:
            # 기본 파일명 생성
            if not filename:
                now = datetime.now()
                filename = f"새_문서_{now.strftime('%Y%m%d_%H%M%S')}.md"
            
            # 기본 마크다운 템플릿
            default_content = f"""# {filename.replace('.md', '')}

## 개요

여기에 문서의 개요를 작성하세요.

## 내용

여기에 주요 내용을 작성하세요.

## 결론

여기에 결론을 작성하세요.

---
*생성일: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
            
            return self.upload_file(default_content, filename)
            
        except Exception as e:
            raise Exception(f"새 파일 생성 실패: {str(e)}")
    
    def get_file_list(self) -> List[Dict]:
        """파일 목록 조회"""
        try:
            index = self._load_files_index()
            return list(index.values())
        except Exception as e:
            raise Exception(f"파일 목록 조회 실패: {str(e)}")
    
    def get_file(self, file_id: str) -> Optional[Dict]:
        """파일 조회"""
        try:
            file_path = self._get_file_path(file_id)
            if not os.path.exists(file_path):
                return None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
                
        except Exception as e:
            raise Exception(f"파일 조회 실패: {str(e)}")
    
    def update_file(self, file_id: str, content: str) -> Dict:
        """파일 업데이트"""
        try:
            # 기존 파일 로드
            file_data = self.get_file(file_id)
            if not file_data:
                raise Exception("파일을 찾을 수 없습니다")
            
            # 내용 업데이트
            file_data["content"] = content
            file_data["updated_at"] = datetime.now().isoformat()
            
            # 파일 저장
            file_path = self._get_file_path(file_id)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(file_data, f, ensure_ascii=False, indent=2)
            
            # 인덱스 업데이트
            index = self._load_files_index()
            if file_id in index:
                index[file_id]["updated_at"] = file_data["updated_at"]
                self._save_files_index(index)
            
            return file_data
            
        except Exception as e:
            raise Exception(f"파일 업데이트 실패: {str(e)}")
    
    def delete_file(self, file_id: str) -> bool:
        """파일 삭제"""
        try:
            file_path = self._get_file_path(file_id)
            
            # 파일 삭제
            if os.path.exists(file_path):
                os.remove(file_path)
            
            # 인덱스에서 제거
            index = self._load_files_index()
            if file_id in index:
                del index[file_id]
                self._save_files_index(index)
            
            return True
            
        except Exception as e:
            raise Exception(f"파일 삭제 실패: {str(e)}")
    
    def validate_file_content(self, content: str) -> bool:
        """파일 내용 검증"""
        if not content or not isinstance(content, str):
            return False
        
        # 파일 크기 제한 (10MB)
        if len(content.encode('utf-8')) > 10 * 1024 * 1024:
            return False
        
        return True
    
    def validate_filename(self, filename: str) -> bool:
        """파일명 검증"""
        if not filename or not isinstance(filename, str):
            return False
        
        # 파일명 길이 제한
        if len(filename) > 255:
            return False
        
        # 허용되지 않는 문자 제거
        invalid_chars = '<>:"/\\|?*'
        if any(char in filename for char in invalid_chars):
            return False
        
        return True

# 전역 인스턴스
file_manager = MarkdownFileManager()

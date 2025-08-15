#!/usr/bin/env python3
"""
마크다운 렌더링 유틸리티 - 마크다운을 HTML로 변환
"""

import re
from typing import Dict, List, Optional

class MarkdownRenderer:
    """마크다운 렌더링 클래스 - 기본적인 마크다운을 HTML로 변환"""
    
    def __init__(self):
        self.escape_chars = ['<', '>', '&', '"', "'"]
        self.escape_map = {
            '<': '&lt;',
            '>': '&gt;',
            '&': '&amp;',
            '"': '&quot;',
            "'": '&#39;'
        }
    
    def escape_html(self, text: str) -> str:
        """HTML 특수 문자 이스케이프"""
        for char in self.escape_chars:
            text = text.replace(char, self.escape_map[char])
        return text
    
    def render_markdown(self, markdown_text: str) -> str:
        """마크다운을 HTML로 렌더링"""
        if not markdown_text:
            return ""
        
        # 줄바꿈을 <br>로 변환
        html = markdown_text
        
        # 코드 블록 처리 (```로 둘러싸인 부분)
        html = self._process_code_blocks(html)
        
        # 인라인 코드 처리 (`로 둘러싸인 부분)
        html = self._process_inline_code(html)
        
        # 헤더 처리 (#, ##, ### 등)
        html = self._process_headers(html)
        
        # 굵은 글씨 처리 (** 또는 __)
        html = self._process_bold(html)
        
        # 기울임 글씨 처리 (* 또는 _)
        html = self._process_italic(html)
        
        # 링크 처리 [텍스트](URL)
        html = self._process_links(html)
        
        # 이미지 처리 ![alt](URL)
        html = self._process_images(html)
        
        # 리스트 처리 (-, *, +)
        html = self._process_lists(html)
        
        # 번호 리스트 처리 (1. 2. 등)
        html = self._process_numbered_lists(html)
        
        # 인용 블록 처리 (> 로 시작하는 줄)
        html = self._process_blockquotes(html)
        
        # 수평선 처리 (---, ***, ___)
        html = self._process_horizontal_rules(html)
        
        # 줄바꿈 처리
        html = self._process_line_breaks(html)
        
        return html
    
    def _process_code_blocks(self, text: str) -> str:
        """코드 블록 처리"""
        def replace_code_block(match):
            code = match.group(1)
            language = match.group(2) or ''
            escaped_code = self.escape_html(code)
            return f'<pre><code class="language-{language}">{escaped_code}</code></pre>'
        
        return re.sub(r'```(\w+)?\n(.*?)\n```', replace_code_block, text, flags=re.DOTALL)
    
    def _process_inline_code(self, text: str) -> str:
        """인라인 코드 처리"""
        def replace_inline_code(match):
            code = match.group(1)
            escaped_code = self.escape_html(code)
            return f'<code>{escaped_code}</code>'
        
        return re.sub(r'`([^`]+)`', replace_inline_code, text)
    
    def _process_headers(self, text: str) -> str:
        """헤더 처리"""
        lines = text.split('\n')
        processed_lines = []
        
        for line in lines:
            # 이미 코드 블록이나 다른 처리된 라인이면 건너뛰기
            if line.strip().startswith('<'):
                processed_lines.append(line)
                continue
            
            # 헤더 매칭
            header_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if header_match:
                level = len(header_match.group(1))
                content = header_match.group(2)
                escaped_content = self.escape_html(content)
                processed_lines.append(f'<h{level}>{escaped_content}</h{level}>')
            else:
                processed_lines.append(line)
        
        return '\n'.join(processed_lines)
    
    def _process_bold(self, text: str) -> str:
        """굵은 글씨 처리"""
        def replace_bold(match):
            content = match.group(1)
            escaped_content = self.escape_html(content)
            return f'<strong>{escaped_content}</strong>'
        
        # **text** 또는 __text__ 처리
        text = re.sub(r'\*\*([^*]+)\*\*', replace_bold, text)
        text = re.sub(r'__([^_]+)__', replace_bold, text)
        return text
    
    def _process_italic(self, text: str) -> str:
        """기울임 글씨 처리"""
        def replace_italic(match):
            content = match.group(1)
            escaped_content = self.escape_html(content)
            return f'<em>{escaped_content}</em>'
        
        # *text* 또는 _text_ 처리 (이미 굵은 글씨로 처리된 부분 제외)
        text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', replace_italic, text)
        text = re.sub(r'(?<!_)_([^_]+)_(?!_)', replace_italic, text)
        return text
    
    def _process_links(self, text: str) -> str:
        """링크 처리"""
        def replace_link(match):
            link_text = match.group(1)
            url = match.group(2)
            escaped_text = self.escape_html(link_text)
            return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{escaped_text}</a>'
        
        return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', replace_link, text)
    
    def _process_images(self, text: str) -> str:
        """이미지 처리"""
        def replace_image(match):
            alt_text = match.group(1)
            url = match.group(2)
            escaped_alt = self.escape_html(alt_text)
            return f'<img src="{url}" alt="{escaped_alt}" class="img-fluid">'
        
        return re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', replace_image, text)
    
    def _process_lists(self, text: str) -> str:
        """리스트 처리"""
        lines = text.split('\n')
        processed_lines = []
        in_list = False
        
        for line in lines:
            # 이미 처리된 라인이면 건너뛰기
            if line.strip().startswith('<'):
                if in_list:
                    processed_lines.append('</ul>')
                    in_list = False
                processed_lines.append(line)
                continue
            
            # 리스트 항목 매칭
            list_match = re.match(r'^(\s*)[-*+]\s+(.+)$', line)
            if list_match:
                if not in_list:
                    processed_lines.append('<ul>')
                    in_list = True
                content = list_match.group(2)
                escaped_content = self.escape_html(content)
                processed_lines.append(f'<li>{escaped_content}</li>')
            else:
                if in_list:
                    processed_lines.append('</ul>')
                    in_list = False
                processed_lines.append(line)
        
        if in_list:
            processed_lines.append('</ul>')
        
        return '\n'.join(processed_lines)
    
    def _process_numbered_lists(self, text: str) -> str:
        """번호 리스트 처리"""
        lines = text.split('\n')
        processed_lines = []
        in_list = False
        
        for line in lines:
            # 이미 처리된 라인이면 건너뛰기
            if line.strip().startswith('<'):
                if in_list:
                    processed_lines.append('</ol>')
                    in_list = False
                processed_lines.append(line)
                continue
            
            # 번호 리스트 항목 매칭
            list_match = re.match(r'^(\s*)\d+\.\s+(.+)$', line)
            if list_match:
                if not in_list:
                    processed_lines.append('<ol>')
                    in_list = True
                content = list_match.group(2)
                escaped_content = self.escape_html(content)
                processed_lines.append(f'<li>{escaped_content}</li>')
            else:
                if in_list:
                    processed_lines.append('</ol>')
                    in_list = False
                processed_lines.append(line)
        
        if in_list:
            processed_lines.append('</ol>')
        
        return '\n'.join(processed_lines)
    
    def _process_blockquotes(self, text: str) -> str:
        """인용 블록 처리"""
        lines = text.split('\n')
        processed_lines = []
        in_quote = False
        
        for line in lines:
            # 이미 처리된 라인이면 건너뛰기
            if line.strip().startswith('<'):
                if in_quote:
                    processed_lines.append('</blockquote>')
                    in_quote = False
                processed_lines.append(line)
                continue
            
            # 인용 블록 매칭
            quote_match = re.match(r'^>\s+(.+)$', line)
            if quote_match:
                if not in_quote:
                    processed_lines.append('<blockquote>')
                    in_quote = True
                content = quote_match.group(1)
                escaped_content = self.escape_html(content)
                processed_lines.append(f'<p>{escaped_content}</p>')
            else:
                if in_quote:
                    processed_lines.append('</blockquote>')
                    in_quote = False
                processed_lines.append(line)
        
        if in_quote:
            processed_lines.append('</blockquote>')
        
        return '\n'.join(processed_lines)
    
    def _process_horizontal_rules(self, text: str) -> str:
        """수평선 처리"""
        lines = text.split('\n')
        processed_lines = []
        
        for line in lines:
            # 이미 처리된 라인이면 건너뛰기
            if line.strip().startswith('<'):
                processed_lines.append(line)
                continue
            
            # 수평선 매칭
            if re.match(r'^[-*_]{3,}$', line.strip()):
                processed_lines.append('<hr>')
            else:
                processed_lines.append(line)
        
        return '\n'.join(processed_lines)
    
    def _process_line_breaks(self, text: str) -> str:
        """줄바꿈 처리"""
        lines = text.split('\n')
        processed_lines = []
        
        for line in lines:
            # 이미 HTML 태그가 있으면 그대로 유지
            if line.strip().startswith('<'):
                processed_lines.append(line)
            elif line.strip() == '':
                processed_lines.append('<br>')
            else:
                # 일반 텍스트는 이스케이프하고 줄바꿈 추가
                escaped_line = self.escape_html(line)
                processed_lines.append(f'{escaped_line}<br>')
        
        return '\n'.join(processed_lines)
    
    def render_simple(self, markdown_text: str) -> str:
        """간단한 마크다운 렌더링 (기본적인 변환만)"""
        if not markdown_text:
            return ""
        
        html = markdown_text
        
        # 코드 블록
        html = re.sub(r'```([\s\S]*?)```', r'<pre><code>\1</code></pre>', html)
        
        # 인라인 코드
        html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)
        
        # 굵은 글씨
        html = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', html)
        
        # 기울임 글씨
        html = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', html)
        
        # 줄바꿈
        html = html.replace('\n', '<br>')
        
        return html

# 전역 인스턴스 생성
markdown_renderer = MarkdownRenderer()

// Markdown AI Chatbot - Frontend JavaScript

class MarkdownAIChatbot {
    constructor() {
        this.currentFileId = null;
        this.currentFileContent = '';
        this.autoSaveTimer = null;
        this.autoSaveInterval = 3000; // 3초마다 자동 저장
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.loadFileList();
        this.loadProfiles();
        this.checkConnection();
        this.loadCurrentChat();
    }
    
    bindEvents() {
        // 파일 업로드 버튼
        document.getElementById('upload-btn').addEventListener('click', () => {
            document.getElementById('file-input').click();
        });
        
        // 파일 입력 처리
        document.getElementById('file-input').addEventListener('change', (e) => {
            this.handleFileUpload(e.target.files[0]);
        });
        
        // 새 파일 생성 버튼
        document.getElementById('new-file-btn').addEventListener('click', () => {
            this.createNewFile();
        });
        
        // 저장 버튼
        document.getElementById('save-btn').addEventListener('click', () => {
            this.saveCurrentFile();
        });
        
        // 미리보기 버튼
        document.getElementById('preview-btn').addEventListener('click', () => {
            this.togglePreview();
        });
        
        // 내보내기 버튼
        document.getElementById('export-btn').addEventListener('click', () => {
            this.exportFile();
        });
        
        // 마크다운 에디터 변경 이벤트
        document.getElementById('markdown-editor').addEventListener('input', (e) => {
            this.handleEditorChange(e.target.value);
        });
        
        // 채팅 리셋 버튼
        document.getElementById('reset-chat-btn').addEventListener('click', () => {
            this.resetChat();
        });
        
        // 메시지 전송 버튼
        document.getElementById('send-btn').addEventListener('click', () => {
            this.sendMessage();
        });
        
        // Enter 키로 메시지 전송
        document.getElementById('message-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // 프로파일 선택 변경
        document.getElementById('ai-profile-select').addEventListener('change', (e) => {
            this.changeProfile(e.target.value);
        });
        
                        // 프로파일 편집 버튼
                document.getElementById('profile-edit-btn').addEventListener('click', () => {
                    this.showProfileEditor();
                });

                // 프로파일 저장 버튼
                document.getElementById('save-profile-btn').addEventListener('click', () => {
                    this.saveProfile();
                });

                // 프로파일 삭제 버튼
                document.getElementById('delete-profile-btn').addEventListener('click', () => {
                    this.deleteProfile();
                });
    }
    
    // 연결 상태 확인
    async checkConnection() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            
            const statusElement = document.getElementById('connection-status');
            if (data.status === 'healthy') {
                statusElement.innerHTML = '🟢 서버 연결됨';
                statusElement.className = 'navbar-text text-success';
            } else {
                statusElement.innerHTML = '🔴 서버 연결 실패';
                statusElement.className = 'navbar-text text-danger';
            }
        } catch (error) {
            const statusElement = document.getElementById('connection-status');
            statusElement.innerHTML = '🔴 서버 연결 실패';
            statusElement.className = 'navbar-text text-danger';
        }
        
        // AI 서비스 상태 확인
        this.checkAIServiceStatus();
    }
    
    // AI 서비스 상태 확인
    async checkAIServiceStatus() {
        try {
            const response = await fetch('/api/ai/status');
            const data = await response.json();
            
            if (data.success && data.connected) {
                // AI 서비스가 연결된 경우 상태 표시 업데이트
                const statusElement = document.getElementById('connection-status');
                if (statusElement.innerHTML.includes('서버 연결됨')) {
                    statusElement.innerHTML = '🟢 서버 + AI 연결됨';
                }
            }
        } catch (error) {
            // AI 서비스 연결 실패는 조용히 처리 (기본 기능은 계속 동작)
            console.log('AI 서비스 연결 확인 실패:', error.message);
        }
    }
    
    // 파일 목록 로드
    async loadFileList() {
        try {
            const response = await fetch('/api/files');
            const data = await response.json();
            
            if (data.success) {
                this.displayFileList(data.files);
            } else {
                this.showError('파일 목록을 불러오는데 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('파일 목록을 불러오는데 실패했습니다: ' + error.message);
        }
    }
    
    // 파일 목록 표시
    displayFileList(files) {
        const fileList = document.getElementById('file-list');
        
        if (files.length === 0) {
            fileList.innerHTML = '<li class="list-group-item text-muted">파일이 없습니다.</li>';
            return;
        }
        
        fileList.innerHTML = files.map(file => `
            <li class="list-group-item d-flex justify-content-between align-items-center file-item" 
                data-file-id="${file.id}">
                <div class="flex-grow-1">
                    <div class="fw-bold">${this.escapeHtml(file.filename)}</div>
                    <small class="text-muted">
                        수정: ${new Date(file.updated_at).toLocaleString()}
                    </small>
                </div>
                <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-primary btn-sm" onclick="app.openFile('${file.id}')">
                        📖 열기
                    </button>
                    <button class="btn btn-outline-danger btn-sm" onclick="app.deleteFile('${file.id}')">
                        🗑️ 삭제
                    </button>
                </div>
            </li>
        `).join('');
    }
    
    // 파일 업로드 처리
    async handleFileUpload(file) {
        if (!file) return;
        
        // 파일 확장자 검증
        if (!file.name.toLowerCase().endsWith('.md')) {
            this.showError('마크다운 파일(.md)만 업로드 가능합니다.');
            return;
        }
        
        // 파일 크기 검증 (10MB)
        if (file.size > 10 * 1024 * 1024) {
            this.showError('파일 크기가 10MB를 초과합니다.');
            return;
        }
        
        try {
            const formData = new FormData();
            formData.append('file', file);
            
            const response = await fetch('/api/files', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('파일이 성공적으로 업로드되었습니다.');
                this.loadFileList();
                this.openFile(data.file.id);
            } else {
                this.showError('파일 업로드에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('파일 업로드에 실패했습니다: ' + error.message);
        }
    }
    
    // 새 파일 생성
    async createNewFile() {
        const filename = prompt('새 파일의 이름을 입력하세요 (확장자 제외):');
        if (!filename) return;
        
        try {
            const response = await fetch('/api/files/new', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    filename: filename + '.md'
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('새 파일이 생성되었습니다.');
                this.loadFileList();
                this.openFile(data.file.id);
            } else {
                this.showError('새 파일 생성에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('새 파일 생성에 실패했습니다: ' + error.message);
        }
    }
    
    // 파일 열기
    async openFile(fileId) {
        try {
            const response = await fetch(`/api/files/${fileId}`);
            const data = await response.json();
            
            if (data.success) {
                this.currentFileId = fileId;
                this.currentFileContent = data.file.content;
                
                // 에디터에 내용 설정
                document.getElementById('markdown-editor').value = data.file.content;
                document.getElementById('editor-title').textContent = `📝 ${data.file.filename}`;
                
                // 버튼 활성화
                document.getElementById('save-btn').disabled = false;
                document.getElementById('preview-btn').disabled = false;
                document.getElementById('export-btn').disabled = false;
                
                // 파일 목록에서 선택 상태 표시
                this.updateFileSelection(fileId);
                
                this.showSuccess('파일을 열었습니다.');
            } else {
                this.showError('파일을 열 수 없습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('파일을 열 수 없습니다: ' + error.message);
        }
    }
    
    // 파일 선택 상태 업데이트
    updateFileSelection(fileId) {
        // 모든 파일 항목에서 선택 상태 제거
        document.querySelectorAll('.file-item').forEach(item => {
            item.classList.remove('active');
        });
        
        // 선택된 파일 항목에 선택 상태 추가
        const selectedItem = document.querySelector(`[data-file-id="${fileId}"]`);
        if (selectedItem) {
            selectedItem.classList.add('active');
        }
    }
    
    // 에디터 변경 처리
    handleEditorChange(content) {
        this.currentFileContent = content;
        
        // 자동 저장 타이머 설정
        if (this.autoSaveTimer) {
            clearTimeout(this.autoSaveTimer);
        }
        
        this.autoSaveTimer = setTimeout(() => {
            this.autoSave();
        }, this.autoSaveInterval);
    }
    
    // 자동 저장
    async autoSave() {
        if (!this.currentFileId || !this.currentFileContent) return;
        
        try {
            const response = await fetch(`/api/files/${this.currentFileId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    content: this.currentFileContent
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // 자동 저장 성공 시 파일 목록 업데이트
                this.loadFileList();
            }
        } catch (error) {
            console.error('자동 저장 실패:', error);
        }
    }
    
    // 수동 저장
    async saveCurrentFile() {
        if (!this.currentFileId) {
            this.showError('저장할 파일이 없습니다.');
            return;
        }
        
        try {
            const response = await fetch(`/api/files/${this.currentFileId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    content: this.currentFileContent
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('파일이 저장되었습니다.');
                this.loadFileList();
            } else {
                this.showError('파일 저장에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('파일 저장에 실패했습니다: ' + error.message);
        }
    }
    
    // 파일 삭제
    async deleteFile(fileId) {
        if (!confirm('정말로 이 파일을 삭제하시겠습니까?')) {
            return;
        }
        
        try {
            const response = await fetch(`/api/files/${fileId}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('파일이 삭제되었습니다.');
                
                // 현재 열린 파일이 삭제된 경우 에디터 초기화
                if (this.currentFileId === fileId) {
                    this.clearEditor();
                }
                
                this.loadFileList();
            } else {
                this.showError('파일 삭제에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('파일 삭제에 실패했습니다: ' + error.message);
        }
    }
    
    // 에디터 초기화
    clearEditor() {
        this.currentFileId = null;
        this.currentFileContent = '';
        document.getElementById('markdown-editor').value = '';
        document.getElementById('editor-title').textContent = '📝 편집기';
        document.getElementById('save-btn').disabled = true;
        document.getElementById('preview-btn').disabled = true;
        document.getElementById('export-btn').disabled = true;
        
        // 파일 선택 상태 제거
        document.querySelectorAll('.file-item').forEach(item => {
            item.classList.remove('active');
        });
    }
    
    // 미리보기 토글
    async togglePreview() {
        const content = this.currentFileContent;
        if (!content) {
            this.showError('미리보기할 내용이 없습니다.');
            return;
        }
        
        try {
            // 마크다운 렌더링 API 호출
            const response = await fetch('/api/render', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    content: content
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // 미리보기 모달 표시
                this.showPreviewModal(data.html);
            } else {
                this.showError('미리보기 생성에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('미리보기 생성에 실패했습니다: ' + error.message);
        }
    }
    
    // 미리보기 모달 표시
    showPreviewModal(htmlContent) {
        // 기존 모달이 있으면 제거
        const existingModal = document.getElementById('preview-modal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // 모달 생성
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.id = 'preview-modal';
        modal.setAttribute('tabindex', '-1');
        modal.setAttribute('aria-labelledby', 'preview-modal-label');
        modal.setAttribute('aria-hidden', 'true');
        
        modal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title" id="preview-modal-label">📖 마크다운 미리보기</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <div class="markdown-preview" style="max-height: 500px; overflow-y: auto;">
                            ${htmlContent}
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">닫기</button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // Bootstrap 모달 표시
        const bootstrapModal = new bootstrap.Modal(modal);
        bootstrapModal.show();
        
        // 모달이 닫힐 때 제거
        modal.addEventListener('hidden.bs.modal', () => {
            modal.remove();
        });
    }
    
    // 파일 내보내기
    async exportFile() {
        if (!this.currentFileId) {
            this.showError('내보낼 파일이 없습니다.');
            return;
        }
        
        try {
            // 파일 다운로드 링크 생성
            const downloadUrl = `/api/export/${this.currentFileId}`;
            const link = document.createElement('a');
            link.href = downloadUrl;
            link.download = '';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            
            this.showSuccess('파일이 다운로드되었습니다.');
        } catch (error) {
            this.showError('파일 내보내기에 실패했습니다: ' + error.message);
        }
    }
    
    // 채팅 리셋
    async resetChat() {
        if (confirm('대화 내용을 모두 지우시겠습니까?')) {
            try {
                const response = await fetch('/api/chat/clear', {
                    method: 'POST'
                });
                
                const data = await response.json();
                if (data.success) {
                    this.displayChatMessages([]);
                    document.getElementById('message-input').value = '';
                    this.showSuccess('채팅이 초기화되었습니다.');
                } else {
                    this.showError('채팅 초기화에 실패했습니다: ' + data.error);
                }
            } catch (error) {
                this.showError('채팅 초기화에 실패했습니다: ' + error.message);
            }
        }
    }
    
    // 채팅 메시지 표시
    displayChatMessages(messages) {
        const chatMessages = document.getElementById('chat-messages');
        
        if (messages.length === 0) {
            chatMessages.innerHTML = `
                <div class="text-center text-muted mt-5">
                    <p>AI와 대화를 시작하세요!</p>
                </div>
            `;
            return;
        }
        
        chatMessages.innerHTML = '';
        
        messages.forEach(message => {
            this.addMessageToDisplay(message.role, message.content);
        });
    }
    
    // 메시지를 화면에 추가
    addMessageToDisplay(role, content) {
        const chatMessages = document.getElementById('chat-messages');
        
        // 기존 "대화를 시작하세요" 메시지 제거
        const startMessage = chatMessages.querySelector('.text-center.text-muted');
        if (startMessage) {
            startMessage.remove();
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `mb-3 ${role === 'user' ? 'text-end' : 'text-start'}`;
        
        const messageContent = document.createElement('div');
        messageContent.className = `d-inline-block p-3 rounded ${
            role === 'user' 
                ? 'bg-primary text-white' 
                : 'bg-light text-dark'
        }`;
        messageContent.style.maxWidth = '80%';
        messageContent.textContent = content;
        
        messageDiv.appendChild(messageContent);
        chatMessages.appendChild(messageDiv);
        
        // 스크롤을 맨 아래로
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    // 현재 채팅 세션 로드
    async loadCurrentChat() {
        try {
            const response = await fetch('/api/chat/current');
            const data = await response.json();
            
            if (data.success && data.session) {
                this.displayChatMessages(data.session.messages);
            }
        } catch (error) {
            console.log('현재 채팅 로드 실패:', error.message);
        }
    }
    
    // 메시지 전송
    async sendMessage() {
        const messageInput = document.getElementById('message-input');
        const message = messageInput.value.trim();
        
        if (!message) return;
        
        // 메시지 입력창 비우기
        messageInput.value = '';
        
        // 사용자 메시지 표시
        this.addMessage('user', message);
        
        // 로딩 메시지 표시
        const loadingId = this.addLoadingMessage();
        
        try {
            // AI 응답 요청
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    file_id: this.currentFileId
                })
            });
            
            const data = await response.json();
            
            // 로딩 메시지 제거
            this.removeLoadingMessage(loadingId);
            
            if (data.success) {
                // AI 응답 표시
                this.addMessage('ai', data.response);
            } else {
                // 오류 메시지 표시
                this.addMessage('ai', `오류: ${data.error}`);
            }
        } catch (error) {
            // 로딩 메시지 제거
            this.removeLoadingMessage(loadingId);
            
            // 오류 메시지 표시
            this.addMessage('ai', `연결 오류: ${error.message}`);
        }
    }
    
    // 로딩 메시지 추가
    addLoadingMessage() {
        const chatMessages = document.getElementById('chat-messages');
        const loadingId = 'loading-' + Date.now();
        
        const loadingDiv = document.createElement('div');
        loadingDiv.className = 'mb-3 text-start';
        loadingDiv.id = loadingId;
        
        const loadingContent = document.createElement('div');
        loadingContent.className = 'd-inline-block p-3 rounded bg-light text-dark';
        loadingContent.style.maxWidth = '80%';
        loadingContent.innerHTML = '🤖 AI가 응답을 생성하고 있습니다...';
        
        loadingDiv.appendChild(loadingContent);
        chatMessages.appendChild(loadingDiv);
        
        // 스크롤을 맨 아래로
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return loadingId;
    }
    
    // 로딩 메시지 제거
    removeLoadingMessage(loadingId) {
        const loadingElement = document.getElementById(loadingId);
        if (loadingElement) {
            loadingElement.remove();
        }
    }
    
    // 메시지 추가
    addMessage(role, content) {
        const chatMessages = document.getElementById('chat-messages');
        
        // 기존 "대화를 시작하세요" 메시지 제거
        const startMessage = chatMessages.querySelector('.text-center.text-muted');
        if (startMessage) {
            startMessage.remove();
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `mb-3 ${role === 'user' ? 'text-end' : 'text-start'}`;
        
        const messageContent = document.createElement('div');
        messageContent.className = `d-inline-block p-3 rounded ${
            role === 'user' 
                ? 'bg-primary text-white' 
                : 'bg-light text-dark'
        }`;
        messageContent.style.maxWidth = '80%';
        messageContent.textContent = content;
        
        messageDiv.appendChild(messageContent);
        chatMessages.appendChild(messageDiv);
        
        // 스크롤을 맨 아래로
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    // 성공 메시지 표시
    showSuccess(message) {
        // 간단한 알림 (향후 토스트 알림으로 개선 예정)
        console.log('✅ ' + message);
    }
    
    // 오류 메시지 표시
    showError(message) {
        // 간단한 알림 (향후 토스트 알림으로 개선 예정)
        console.error('❌ ' + message);
        alert('오류: ' + message);
    }
    
    // HTML 이스케이프
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    // AI 프로파일 관리 메서드들
    async loadProfiles() {
        try {
            const response = await fetch('/api/profiles');
            const data = await response.json();
            
            if (data.success) {
                this.displayProfiles(data.profiles, data.current_profile);
            } else {
                this.showError('프로파일 목록을 불러오는데 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('프로파일 목록을 불러오는데 실패했습니다: ' + error.message);
        }
    }
    
    displayProfiles(profiles, currentProfile) {
        const select = document.getElementById('ai-profile-select');
        select.innerHTML = '';
        
        profiles.forEach(profile => {
            const option = document.createElement('option');
            option.value = profile.id;
            option.textContent = profile.name;
            if (profile.is_current) {
                option.selected = true;
            }
            select.appendChild(option);
        });
    }
    
    async changeProfile(profileId) {
        try {
            const response = await fetch('/api/profiles/current', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    profile_id: profileId
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('프로파일이 변경되었습니다.');
                // 채팅 리셋
                this.resetChat();
            } else {
                this.showError('프로파일 변경에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('프로파일 변경에 실패했습니다: ' + error.message);
        }
    }
    
    showProfileEditor() {
        // 프로파일 목록 로드
        this.loadProfilesForEditor();
        
        // 모달 표시
        const modal = new bootstrap.Modal(document.getElementById('profile-editor-modal'));
        modal.show();
    }

    // 프로파일 편집을 위한 목록 로드
    async loadProfilesForEditor() {
        try {
            const response = await fetch('/api/profiles');
            const data = await response.json();
            
            if (data.success) {
                this.displayProfileSelector(data.profiles);
            }
        } catch (error) {
            this.showError('프로파일 목록을 불러오는데 실패했습니다.');
        }
    }

    // 프로파일 선택기 표시
    displayProfileSelector(profiles) {
        const selector = document.getElementById('profile-selector');
        selector.innerHTML = '<option value="">새 프로파일 만들기</option>';
        
        profiles.forEach(profile => {
            const option = document.createElement('option');
            option.value = profile.id;
            option.textContent = profile.name;
            selector.appendChild(option);
        });
        
        // 프로파일 선택 이벤트
        selector.addEventListener('change', (e) => {
            this.loadProfileForEditing(e.target.value);
        });
    }

    // 프로파일 편집 폼에 로드
    async loadProfileForEditing(profileId) {
        if (!profileId) {
            // 새 프로파일 모드
            document.getElementById('profile-name').value = '';
            document.getElementById('profile-prompt').value = '';
            document.getElementById('delete-profile-btn').style.display = 'none';
            return;
        }
        
        try {
            const response = await fetch(`/api/profiles/${profileId}`);
            const data = await response.json();
            
            if (data.success) {
                const profile = data.profile;
                document.getElementById('profile-name').value = profile.name;
                document.getElementById('profile-prompt').value = profile.system_prompt;
                document.getElementById('delete-profile-btn').style.display = 'inline-block';
                document.getElementById('delete-profile-btn').dataset.profileId = profileId;
            }
        } catch (error) {
            this.showError('프로파일을 불러오는데 실패했습니다.');
        }
    }

    // 프로파일 저장
    async saveProfile() {
        const name = document.getElementById('profile-name').value.trim();
        const prompt = document.getElementById('profile-prompt').value.trim();
        const profileId = document.getElementById('delete-profile-btn').dataset.profileId;
        
        if (!name || !prompt) {
            this.showError('프로파일 이름과 시스템 프롬프트를 모두 입력해주세요.');
            return;
        }
        
        try {
            const url = profileId ? `/api/profiles/${profileId}` : '/api/profiles';
            const method = profileId ? 'PUT' : 'POST';
            
            const response = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, system_prompt: prompt })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('프로파일이 저장되었습니다.');
                bootstrap.Modal.getInstance(document.getElementById('profile-editor-modal')).hide();
                this.loadProfiles(); // 기존 프로파일 목록 새로고침
            } else {
                this.showError('프로파일 저장에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('프로파일 저장에 실패했습니다: ' + error.message);
        }
    }

    // 프로파일 삭제
    async deleteProfile() {
        const profileId = document.getElementById('delete-profile-btn').dataset.profileId;
        
        if (!profileId) return;
        
        if (!confirm('이 프로파일을 삭제하시겠습니까?')) return;
        
        try {
            const response = await fetch(`/api/profiles/${profileId}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('프로파일이 삭제되었습니다.');
                this.loadProfileForEditing(''); // 새 프로파일 모드로 전환
                this.loadProfiles(); // 기존 프로파일 목록 새로고침
            } else {
                this.showError('프로파일 삭제에 실패했습니다: ' + data.error);
            }
        } catch (error) {
            this.showError('프로파일 삭제에 실패했습니다: ' + error.message);
        }
    }
}

// 애플리케이션 초기화
const app = new MarkdownAIChatbot();

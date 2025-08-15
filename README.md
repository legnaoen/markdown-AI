# 📝 Markdown AI Chatbot

마크다운 파일을 편집하고 AI와 대화할 수 있는 웹 애플리케이션입니다.

## 🚀 주요 기능

- **📁 마크다운 파일 관리**: 업로드, 생성, 편집, 삭제
- **🤖 AI 채팅**: LM Studio와 연동하여 컨텍스트 기반 대화
- **👁️ 마크다운 미리보기**: 실시간 마크다운 렌더링
- **📤 파일 내보내기**: 마크다운 파일 다운로드
- **💾 자동 저장**: 편집 내용 자동 저장
- **🔄 세션 관리**: 채팅 히스토리 및 세션 관리
- **⚙️ AI 프로파일**: 다양한 AI 프로파일 설정

## 🛠️ 기술 스택

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **UI Framework**: Bootstrap 5
- **AI Integration**: LM Studio API
- **Data Storage**: JSON 파일 기반

## 📋 요구사항

- Python 3.8+
- LM Studio (로컬 AI 모델 실행용)
- 웹 브라우저 (Chrome, Firefox, Safari, Edge)

## 🚀 설치 및 실행

### 1. 저장소 클론
```bash
git clone https://github.com/legnaoen/markdown-AI.git
cd markdown-AI
```

### 2. 가상환경 생성 및 활성화
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. 의존성 설치
```bash
pip install -r requirements.txt
```

### 4. LM Studio 설정
1. [LM Studio](https://lmstudio.ai/) 다운로드 및 설치
2. 원하는 AI 모델 다운로드
3. LM Studio에서 모델 로드 후 API 서버 시작 (기본 포트: 1234)

### 5. 애플리케이션 실행
```bash
python app/main.py
```

### 6. 브라우저에서 접속
```
http://127.0.0.1:5000
```

## 📁 프로젝트 구조

```
markdown-AI/
├── app/
│   ├── main.py              # Flask 애플리케이션 진입점
│   ├── routes/
│   │   └── main.py          # API 라우트 정의
│   └── utils/
│       ├── file_manager.py  # 파일 관리 유틸리티
│       ├── profile_manager.py # AI 프로파일 관리
│       ├── ai_service.py    # AI 서비스 연동
│       ├── chat_manager.py  # 채팅 세션 관리
│       └── markdown_renderer.py # 마크다운 렌더링
├── static/
│   ├── css/
│   │   └── style.css        # 커스텀 스타일
│   └── js/
│       └── app.js           # 프론트엔드 로직
├── templates/
│   └── index.html           # 메인 HTML 템플릿
├── data/                    # 데이터 저장 디렉토리
├── tests/                   # 테스트 파일들
├── requirements.txt         # Python 의존성
├── ssot.md                  # 프로젝트 문서
└── README.md               # 프로젝트 설명
```

## 🔧 API 엔드포인트

### 파일 관리
- `GET /api/files` - 파일 목록 조회
- `POST /api/files/new` - 새 파일 생성
- `GET /api/files/<file_id>` - 파일 내용 조회
- `PUT /api/files/<file_id>` - 파일 내용 업데이트
- `DELETE /api/files/<file_id>` - 파일 삭제
- `GET /api/export/<file_id>` - 파일 내보내기

### AI 채팅
- `POST /api/chat` - AI와 대화
- `GET /api/chat/current` - 현재 채팅 세션 조회
- `POST /api/chat/clear` - 채팅 초기화
- `GET /api/chat/sessions` - 세션 목록 조회

### AI 프로파일
- `GET /api/profiles` - 프로파일 목록 조회
- `PUT /api/profiles/current` - 현재 프로파일 변경

### 마크다운 렌더링
- `POST /api/render` - 마크다운을 HTML로 렌더링

### 시스템
- `GET /api/health` - 서버 상태 확인
- `GET /api/ai/status` - AI 서비스 상태 확인

## 🎯 사용법

### 1. 파일 관리
- **업로드**: "📤 업로드" 버튼으로 마크다운 파일 업로드
- **새 파일**: "➕ 새 파일" 버튼으로 새 파일 생성
- **편집**: 중앙 패널에서 마크다운 내용 편집
- **저장**: "💾 저장" 버튼 또는 자동 저장

### 2. AI 채팅
- **프로파일 선택**: 드롭다운에서 AI 프로파일 선택
- **대화**: 오른쪽 패널에서 AI와 대화
- **컨텍스트**: 현재 편집 중인 마크다운 파일 내용이 대화 컨텍스트에 포함
- **세션 관리**: 채팅 히스토리 자동 저장 및 관리

### 3. 미리보기 및 내보내기
- **미리보기**: "👁️ 미리보기" 버튼으로 렌더링된 마크다운 확인
- **내보내기**: "📤 내보내기" 버튼으로 마크다운 파일 다운로드

## 🔄 개발 단계

### ✅ 완료된 단계
- **Phase 1**: 기본 웹 애플리케이션 구조
- **Phase 2**: 마크다운 파일 관리 시스템
- **Phase 3**: UI/UX 개선 및 레이아웃 최적화
- **Phase 4**: AI 프로파일 시스템
- **Phase 5**: AI 서비스 연동 및 컨텍스트 처리
- **Phase 6**: 채팅 세션 관리
- **Phase 7**: 마크다운 렌더링 및 파일 내보내기

### 🚧 향후 개발 예정
- 프로파일 편집 기능
- 고급 마크다운 렌더링 (표, 수식 등)
- 파일 버전 관리
- 다중 사용자 지원
- 성능 최적화

## 🐛 문제 해결

### 버튼이 클릭되지 않는 경우
- 브라우저 캐시 삭제 후 새로고침
- `Ctrl+F5`로 강제 새로고침

### AI 연결 오류
- LM Studio가 실행 중인지 확인
- LM Studio API 서버가 포트 1234에서 실행 중인지 확인

### 파일 업로드 오류
- 파일 크기가 10MB 이하인지 확인
- 파일 확장자가 `.md`인지 확인

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 문의

프로젝트에 대한 문의사항이 있으시면 [GitHub Issues](https://github.com/legnaoen/markdown-AI/issues)를 통해 연락해주세요.

---

**개발자**: legnaoen  
**최종 업데이트**: 2024년 12월 19일

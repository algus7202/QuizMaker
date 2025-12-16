# 📚 강의노트 퀴즈 생성기

PDF 강의노트를 업로드하여 AI가 자동으로 다양한 유형의 퀴즈를 생성하는 웹 애플리케이션입니다.

## ✨ 주요 기능

- **PDF 텍스트 추출**: PyPDF2를 사용한 안정적인 텍스트 추출
- **AI 퀴즈 생성**: Google Gemini API를 활용한 지능적인 문제 생성
- **다양한 문제 유형**: 4지선다, OX퀴즈, 단답형, 짝짓기 문제
- **웹 인터페이스**: Streamlit 기반의 직관적인 사용자 인터페이스
- **실시간 진행 상황**: 각 처리 단계별 진행 상황 표시

## 📋 생성되는 퀴즈

- **4지선다 문제**: 5문제 (각 4개 선택지)
- **OX 퀴즈**: 5문제 (참/거짓 판단)
- **단답형 문제**: 2문제 (간단한 답변)
- **짝짓기 문제**: 1문제 (4개 항목 매칭)

**총 13개 문제**가 자동으로 생성됩니다.

## 🚀 빠른 시작

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. Google Gemini API 키 발급

1. [Google AI Studio](https://makersuite.google.com/app/apikey)에 접속
2. 새 API 키 생성
3. API 키를 안전한 곳에 보관

### 3. 애플리케이션 실행

#### 방법 1: 실행 스크립트 사용 (권장)
```bash
python run_app.py
```

#### 방법 2: Streamlit 직접 실행
```bash
streamlit run main.py
```

### 4. 웹 브라우저에서 사용

1. 웹 브라우저가 자동으로 열립니다 (보통 http://localhost:8501)
2. 사이드바에 Google Gemini API 키 입력
3. PDF 강의노트 파일 업로드
4. "퀴즈 생성하기" 버튼 클릭
5. 생성된 퀴즈 확인

## 📁 프로젝트 구조

```
lecture-quiz-generator/
├── main.py                 # Streamlit 메인 애플리케이션
├── run_app.py             # 애플리케이션 실행 스크립트
├── requirements.txt       # Python 의존성
├── src/                   # 소스 코드
│   ├── pdf_processor.py   # PDF 처리 모듈
│   ├── ai_engine.py       # AI 엔진 모듈
│   ├── response_parser.py # 응답 파서 모듈
│   └── __init__.py
├── tests/                 # 테스트 코드
│   ├── test_pdf_processor.py
│   ├── test_ai_engine.py
│   ├── test_response_parser.py
│   └── __init__.py
└── .kiro/specs/          # 설계 문서
    └── lecture-quiz-generator/
        ├── requirements.md
        ├── design.md
        └── tasks.md
```

## 🔧 기술 스택

- **Frontend**: Streamlit
- **PDF 처리**: PyPDF2
- **AI 엔진**: Google Gemini API
- **테스팅**: pytest, hypothesis
- **언어**: Python 3.8+

## 📝 사용 예시

1. **PDF 업로드**: 강의노트 PDF 파일을 선택
2. **자동 처리**: AI가 텍스트를 분석하고 퀴즈 생성
3. **결과 확인**: 탭별로 구분된 다양한 유형의 문제 확인
4. **즉시 사용**: 생성된 퀴즈를 바로 학습에 활용

## ⚠️ 주의사항

- Google Gemini API 키가 필요합니다
- PDF 파일은 텍스트가 포함된 파일이어야 합니다 (이미지만 있는 PDF는 지원하지 않음)
- 인터넷 연결이 필요합니다 (AI API 호출)
- API 사용량에 따라 요금이 발생할 수 있습니다

## 🐛 문제 해결

### 일반적인 문제들

1. **API 키 오류**: Google AI Studio에서 올바른 API 키를 발급받았는지 확인
2. **PDF 읽기 실패**: PDF에 텍스트가 포함되어 있는지 확인
3. **퀴즈 생성 실패**: 인터넷 연결 상태 및 API 할당량 확인

### 로그 확인

애플리케이션 실행 중 오류가 발생하면 터미널에서 상세한 오류 메시지를 확인할 수 있습니다.

## 🧪 테스트 실행

```bash
# 모든 테스트 실행
pytest

# 커버리지 포함 테스트
pytest --cov=src

# 특정 테스트 파일 실행
pytest tests/test_pdf_processor.py
```

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.
"""
Streamlit 메인 애플리케이션
사용자 인터페이스를 제공하는 메인 앱입니다.
"""

import streamlit as st
import traceback
from typing import Dict, Optional, List

from src.pdf_processor import PDFProcessor, PDFProcessorError
from src.ai_engine import AIEngine, AIEngineError
from src.response_parser import ResponseParser, ResponseParserError

def main():
    """메인 Streamlit 애플리케이션"""
    st.set_page_config(
        page_title="강의노트 퀴즈 생성기",
        page_icon="📚",
        layout="wide"
    )
    
    st.title("📚 강의노트 퀴즈 생성기")
    st.markdown("PDF 강의노트를 업로드하여 자동으로 다양한 유형의 퀴즈를 생성하세요!")
    
    # 사이드바에 API 키 입력
    with st.sidebar:
        st.header("🔑 설정")
        api_key = st.text_input(
             "Google Gemini API 키",
             type="password",
             help="Google AI Studio에서 발급받은 API 키를 입력하세요."
        )

              
        
        if api_key:
            st.success("✅ API 키가 입력되었습니다.")
        else:
            st.warning("⚠️ API 키를 입력해주세요.")
        
        st.markdown("---")
        st.markdown("### 📋 생성되는 퀴즈")
        st.markdown("""
        - **4지선다**: 5문제
        - **OX퀴즈**: 5문제  
        - **단답형**: 2문제
        - **짝짓기**: 1문제
        
        **총 13문제**가 생성됩니다.
        """)
    
    # 메인 영역
    if not api_key:
        st.info("👈 사이드바에서 Google Gemini API 키를 입력해주세요.")
        st.markdown("### 🚀 시작하기")
        st.markdown("""
        1. [Google AI Studio](https://makersuite.google.com/app/apikey)에서 API 키를 발급받으세요
        2. 사이드바에 API 키를 입력하세요
        3. PDF 강의노트를 업로드하세요
        4. 퀴즈가 자동으로 생성됩니다!
        """)
        return
    
    # 파일 업로드
    st.header("📄 PDF 파일 업로드")
    
    # 업로드 방식 선택
    upload_mode = st.radio(
        "업로드 방식을 선택하세요:",
        ["단일 파일", "여러 파일"],
        horizontal=True
    )
    
    uploaded_files = []
    
    if upload_mode == "단일 파일":
        uploaded_file = st.file_uploader(
            "강의노트 PDF 파일을 선택하세요",
            type=['pdf'],
            help="PDF 형식의 강의노트 파일만 업로드 가능합니다."
        )
        if uploaded_file is not None:
            uploaded_files = [uploaded_file]
    else:
        uploaded_files = st.file_uploader(
            "강의노트 PDF 파일들을 선택하세요 (여러 개 선택 가능)",
            type=['pdf'],
            accept_multiple_files=True,
            help="PDF 형식의 강의노트 파일들을 여러 개 업로드할 수 있습니다."
        )
    
    if uploaded_files:
        st.success(f"✅ 파일 업로드 완료: {len(uploaded_files)}개 파일")
        for file in uploaded_files:
            st.write(f"- {file.name}")
        
        # 퀴즈 생성 버튼
        if st.button("🎯 퀴즈 생성하기", type="primary"):
            generate_quiz_from_multiple_files(uploaded_files, api_key)


def generate_quiz_from_multiple_files(uploaded_files: List, api_key: str):
    """여러 PDF 파일로부터 퀴즈 생성 프로세스"""
    
    # 진행 상황 표시
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # 1. 모든 PDF에서 텍스트 추출
        status_text.text(f"📖 {len(uploaded_files)}개 PDF 파일에서 텍스트를 추출하는 중...")
        progress_bar.progress(10)
        
        pdf_processor = PDFProcessor()
        all_texts = []
        
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"📖 파일 {i+1}/{len(uploaded_files)} 처리 중: {uploaded_file.name}")
            
            try:
                extracted_text = pdf_processor.extract_text_from_pdf(uploaded_file)
                
                # 텍스트 품질 검증
                if pdf_processor.validate_pdf_content(extracted_text):
                    all_texts.append(extracted_text)
                    st.success(f"✅ {uploaded_file.name} 처리 완료")
                else:
                    st.warning(f"⚠️ {uploaded_file.name}의 텍스트 품질이 좋지 않아 제외됩니다.")
            except Exception as e:
                st.error(f"❌ {uploaded_file.name} 처리 실패: {str(e)}")
                continue
        
        if not all_texts:
            st.error("❌ 처리 가능한 PDF 파일이 없습니다. 다른 파일들을 시도해보세요.")
            return
        
        # 모든 텍스트 합치기
        combined_text = "\n\n".join(all_texts)
        
        # 텍스트 청킹 (필요시)
        text_chunks = pdf_processor.chunk_text_if_needed(combined_text)
        final_text = text_chunks[0] if text_chunks else combined_text
        
        st.success(f"✅ 총 {len(all_texts)}개 파일에서 텍스트 추출 완료 (총 길이: {len(final_text)} 문자)")
        progress_bar.progress(30)
        
        # 2. AI 엔진 초기화
        status_text.text("🤖 AI 엔진을 초기화하는 중...")
        progress_bar.progress(40)
        
        ai_engine = AIEngine(api_key)
        
        # 3. 퀴즈 생성
        status_text.text("🎯 AI가 퀴즈를 생성하는 중... (1-2분 소요)")
        progress_bar.progress(60)
        
        quiz_data = ai_engine.generate_quiz(final_text)
        
        # 4. 응답 파싱 및 검증
        status_text.text("📋 퀴즈 데이터를 처리하는 중...")
        progress_bar.progress(80)
        
        response_parser = ResponseParser()
        if not response_parser.validate_quiz_structure(quiz_data):
            st.error("❌ 생성된 퀴즈 데이터의 구조가 올바르지 않습니다. 다시 시도해주세요.")
            return
        
        formatted_quiz = response_parser.format_quiz_for_display(quiz_data)
        
        # 5. 완료
        status_text.text("✅ 퀴즈 생성 완료!")
        progress_bar.progress(100)
        
        # 결과 표시
        st.balloons()
        display_quiz_results(formatted_quiz)
        
    except PDFProcessorError as e:
        st.error(f"❌ PDF 처리 오류: {str(e)}")
    except AIEngineError as e:
        st.error(f"❌ AI 엔진 오류: {str(e)}")
    except ResponseParserError as e:
        st.error(f"❌ 응답 처리 오류: {str(e)}")
    except Exception as e:
        st.error(f"❌ 예상치 못한 오류가 발생했습니다: {str(e)}")
        st.error("상세 오류 정보:")
        st.code(traceback.format_exc())
    finally:
        progress_bar.empty()
        status_text.empty()


def display_quiz_results(quiz_data: Dict):
    """퀴즈 결과를 표시합니다."""
    st.header("🎉 생성된 퀴즈")
    st.markdown("---")
    
    # 탭으로 문제 유형 분리
    tab1, tab2, tab3, tab4 = st.tabs(["4지선다 (5문제)", "OX퀴즈 (5문제)", "단답형 (2문제)", "짝짓기 (1문제)"])
    
    with tab1:
        display_multiple_choice(quiz_data['multiple_choice'])
    
    with tab2:
        display_true_false(quiz_data['true_false'])
    
    with tab3:
        display_short_answer(quiz_data['short_answer'])
    
    with tab4:
        display_matching(quiz_data['matching'])



def display_multiple_choice(questions):
    """4지선다 문제 표시"""
    st.subheader("📝 4지선다 문제")
    
    for q in questions:
        with st.container():
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**문제 {q['number']}:** {q['question']}")
                for i, option in enumerate(q['options']):
                    prefix = "✅" if i == q['correct_index'] else "○"
                    st.markdown(f"{prefix} {chr(65+i)}. {option}")
            
            with col2:
                st.markdown("**정답**")
                st.success(f"{chr(65+q['correct_index'])}. {q['correct_answer']}")
                st.markdown("**설명**")
                st.info(q['explanation'])
            
            st.markdown("---")


def display_true_false(questions):
    """OX 퀴즈 표시"""
    st.subheader("⭕ OX 퀴즈")
    
    for q in questions:
        with st.container():
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**문제 {q['number']}:** {q['statement']}")
            
            with col2:
                st.markdown("**정답**")
                if q['correct_bool']:
                    st.success("⭕ 참")
                else:
                    st.error("❌ 거짓")
                st.markdown("**설명**")
                st.info(q['explanation'])
            
            st.markdown("---")


def display_short_answer(questions):
    """단답형 문제 표시"""
    st.subheader("✏️ 단답형 문제")
    
    for q in questions:
        with st.container():
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**문제 {q['number']}:** {q['question']}")
            
            with col2:
                st.markdown("**정답**")
                st.success(q['answer'])
                st.markdown("**설명**")
                st.info(q['explanation'])
            
            st.markdown("---")


def display_matching(questions):
    """짝짓기 문제 표시"""
    st.subheader("🔗 짝짓기 문제")
    
    if questions:
        q = questions[0]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**다음 항목들을 올바르게 짝지으세요:**")
            
            # 항목들 표시
            st.markdown("**항목들:**")
            for i, item in enumerate(q['items']):
                st.markdown(f"{i+1}. {item}")
            
            st.markdown("**설명들:**")
            for i, desc in enumerate(q['descriptions']):
                st.markdown(f"{chr(65+i)}. {desc}")
        
        with col2:
            st.markdown("**정답**")
            for i, (item, desc) in enumerate(q['matched_pairs']):
                st.success(f"{i+1}. {item} → {desc}")
            
            st.markdown("**설명**")
            st.info(q['explanation'])


if __name__ == "__main__":

    main()








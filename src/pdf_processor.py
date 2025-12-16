"""
PDF 처리 모듈
PDF 파일에서 텍스트를 추출하고 처리하는 기능을 제공합니다.
"""

import io
import re
from typing import List, Optional, Union
from abc import ABC, abstractmethod
import PyPDF2


class PDFProcessorInterface(ABC):
    """PDF 처리기 인터페이스"""
    
    @abstractmethod
    def extract_text_from_pdf(self, uploaded_file) -> str:
        """PDF 파일에서 텍스트를 추출합니다."""
        pass
    
    @abstractmethod
    def validate_pdf_content(self, text: str) -> bool:
        """추출된 텍스트의 품질을 검증합니다."""
        pass
    
    @abstractmethod
    def chunk_text_if_needed(self, text: str, max_tokens: int = 3000) -> List[str]:
        """텍스트를 토큰 제한에 맞게 청킹합니다."""
        pass


class PDFProcessorError(Exception):
    """PDF 처리 관련 예외"""
    pass


class PDFProcessor(PDFProcessorInterface):
    """PDF 처리기 구현체"""
    
    def extract_text_from_pdf(self, uploaded_file) -> str:
        """
        PDF 파일에서 텍스트를 추출합니다.
        
        Args:
            uploaded_file: Streamlit의 UploadedFile 객체 또는 파일 경로
            
        Returns:
            str: 추출된 텍스트
            
        Raises:
            PDFProcessorError: PDF 처리 중 오류 발생 시
        """
        try:
            # 파일 형식 검증
            if not self._validate_file_format(uploaded_file):
                raise PDFProcessorError("유효하지 않은 파일 형식입니다. PDF 파일만 지원됩니다.")
            
            # 파일 객체 준비
            if hasattr(uploaded_file, 'read'):
                # Streamlit UploadedFile 객체인 경우
                file_bytes = uploaded_file.read()
                uploaded_file.seek(0)  # 파일 포인터 리셋
                pdf_file = io.BytesIO(file_bytes)
            else:
                # 파일 경로인 경우
                with open(uploaded_file, 'rb') as f:
                    pdf_file = io.BytesIO(f.read())
            
            # PDF 텍스트 추출
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            if len(pdf_reader.pages) == 0:
                raise PDFProcessorError("PDF 파일에 페이지가 없습니다.")
            
            extracted_text = ""
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        extracted_text += page_text + "\n"
                except Exception as e:
                    # 개별 페이지 오류는 로그만 남기고 계속 진행
                    print(f"페이지 {page_num + 1} 텍스트 추출 중 오류: {e}")
                    continue
            
            # 텍스트 정리
            extracted_text = self._clean_extracted_text(extracted_text)
            
            if not extracted_text.strip():
                raise PDFProcessorError("PDF에서 읽을 수 있는 텍스트를 찾을 수 없습니다.")
            
            return extracted_text
            
        except PyPDF2.errors.PdfReadError as e:
            raise PDFProcessorError(f"PDF 파일을 읽을 수 없습니다: {str(e)}")
        except Exception as e:
            if isinstance(e, PDFProcessorError):
                raise
            raise PDFProcessorError(f"PDF 처리 중 예상치 못한 오류가 발생했습니다: {str(e)}")
    
    def _validate_file_format(self, uploaded_file) -> bool:
        """
        파일 형식이 PDF인지 검증합니다.
        
        Args:
            uploaded_file: 검증할 파일
            
        Returns:
            bool: PDF 파일이면 True, 아니면 False
        """
        try:
            # Streamlit UploadedFile 객체인 경우
            if hasattr(uploaded_file, 'type'):
                return uploaded_file.type == 'application/pdf'
            
            # 파일 경로인 경우
            if isinstance(uploaded_file, str):
                return uploaded_file.lower().endswith('.pdf')
            
            # 파일 객체인 경우 - PDF 헤더 확인
            if hasattr(uploaded_file, 'read'):
                current_pos = uploaded_file.tell() if hasattr(uploaded_file, 'tell') else 0
                header = uploaded_file.read(4)
                if hasattr(uploaded_file, 'seek'):
                    uploaded_file.seek(current_pos)
                return header == b'%PDF'
            
            return False
            
        except Exception:
            return False
    
    def _clean_extracted_text(self, text: str) -> str:
        """
        추출된 텍스트를 정리합니다.
        
        Args:
            text: 정리할 텍스트
            
        Returns:
            str: 정리된 텍스트
        """
        if not text:
            return ""
        
        # 연속된 공백과 줄바꿈 정리
        text = re.sub(r'\s+', ' ', text)
        
        # 특수 문자 정리 (일부 PDF에서 나타나는 인코딩 문제)
        text = re.sub(r'[^\w\s가-힣.,!?;:()\-\[\]{}"\']', ' ', text)
        
        # 연속된 공백 다시 정리
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def validate_pdf_content(self, text: str) -> bool:
        """
        추출된 텍스트의 품질을 검증합니다.
        
        Args:
            text: 검증할 텍스트
            
        Returns:
            bool: 텍스트 품질이 좋으면 True, 아니면 False
        """
        if not text or not isinstance(text, str):
            return False
        
        # 텍스트 길이 검증 (너무 짧으면 의미있는 내용이 아닐 가능성)
        if len(text.strip()) < 10:
            return False
        
        # 읽을 수 있는 문자의 비율 검증
        readable_chars = sum(1 for c in text if c.isalnum() or c.isspace() or c in '.,!?;:()')
        total_chars = len(text)
        
        if total_chars == 0:
            return False
        
        readable_ratio = readable_chars / total_chars
        
        # 읽을 수 있는 문자가 70% 이상이어야 함
        if readable_ratio < 0.7:
            return False
        
        # 의미있는 단어가 있는지 검증 (최소 3글자 이상의 단어가 5개 이상)
        words = re.findall(r'\b\w{3,}\b', text)
        if len(words) < 5:
            return False
        
        return True
    
    def chunk_text_if_needed(self, text: str, max_tokens: int = 3000) -> List[str]:
        """
        텍스트를 토큰 제한에 맞게 청킹합니다.
        
        Args:
            text: 청킹할 텍스트
            max_tokens: 최대 토큰 수 (대략적으로 문자 수의 1/4로 계산)
            
        Returns:
            List[str]: 청킹된 텍스트 리스트
        """
        if not text or not isinstance(text, str) or not text.strip():
            return []
        
        # 대략적인 토큰 수 계산 (1 토큰 ≈ 4 문자)
        estimated_tokens = len(text) / 4
        
        # 토큰 제한을 초과하지 않으면 그대로 반환
        if estimated_tokens <= max_tokens:
            return [text]
        
        # 청킹이 필요한 경우
        max_chars_per_chunk = max_tokens * 4
        chunks = []
        
        # 문단 단위로 먼저 분할 시도
        paragraphs = text.split('\n\n')
        current_chunk = ""
        
        for paragraph in paragraphs:
            # 현재 청크에 문단을 추가했을 때 크기 확인
            potential_chunk = current_chunk + ("\n\n" if current_chunk else "") + paragraph
            
            if len(potential_chunk) <= max_chars_per_chunk:
                current_chunk = potential_chunk
            else:
                # 현재 청크가 있으면 저장
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # 문단 자체가 너무 큰 경우 문장 단위로 분할
                if len(paragraph) > max_chars_per_chunk:
                    sentence_chunks = self._chunk_by_sentences(paragraph, max_chars_per_chunk)
                    chunks.extend(sentence_chunks)
                    current_chunk = ""
                else:
                    current_chunk = paragraph
        
        # 마지막 청크 추가
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # 빈 청크 제거
        chunks = [chunk for chunk in chunks if chunk.strip()]
        
        return chunks if chunks else [text]  # 청킹에 실패하면 원본 반환
    
    def _chunk_by_sentences(self, text: str, max_chars: int) -> List[str]:
        """
        텍스트를 문장 단위로 청킹합니다.
        
        Args:
            text: 청킹할 텍스트
            max_chars: 청크당 최대 문자 수
            
        Returns:
            List[str]: 청킹된 텍스트 리스트
        """
        # 문장 분할 (한국어와 영어 모두 고려)
        sentences = re.split(r'[.!?]\s+|[。！？]\s*', text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # 문장 끝에 구두점 추가 (분할 과정에서 제거되었을 수 있음)
            if not sentence.endswith(('.', '!', '?', '。', '！', '？')):
                sentence += '.'
            
            potential_chunk = current_chunk + (" " if current_chunk else "") + sentence
            
            if len(potential_chunk) <= max_chars:
                current_chunk = potential_chunk
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # 문장 자체가 너무 큰 경우 강제로 분할
                if len(sentence) > max_chars:
                    word_chunks = self._chunk_by_words(sentence, max_chars)
                    chunks.extend(word_chunks)
                    current_chunk = ""
                else:
                    current_chunk = sentence
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _chunk_by_words(self, text: str, max_chars: int) -> List[str]:
        """
        텍스트를 단어 단위로 청킹합니다 (최후의 수단).
        
        Args:
            text: 청킹할 텍스트
            max_chars: 청크당 최대 문자 수
            
        Returns:
            List[str]: 청킹된 텍스트 리스트
        """
        words = text.split()
        chunks = []
        current_chunk = ""
        
        for word in words:
            potential_chunk = current_chunk + (" " if current_chunk else "") + word
            
            if len(potential_chunk) <= max_chars:
                current_chunk = potential_chunk
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = word
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
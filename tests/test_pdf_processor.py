"""
PDF 처리기 테스트
"""

import io
import pytest
from hypothesis import given, strategies as st
from unittest.mock import Mock

from src.pdf_processor import PDFProcessor, PDFProcessorError


class MockUploadedFile:
    """Streamlit UploadedFile 모킹을 위한 클래스"""
    def __init__(self, content: bytes, file_type: str, name: str = "test.pdf"):
        self.content = content
        self.type = file_type
        self.name = name
        self._position = 0
    
    def read(self, size=-1):
        if size == -1:
            result = self.content[self._position:]
            self._position = len(self.content)
        else:
            result = self.content[self._position:self._position + size]
            self._position += len(result)
        return result
    
    def seek(self, position):
        self._position = position
    
    def tell(self):
        return self._position


class TestPDFProcessor:
    """PDF 처리기 테스트 클래스"""
    
    def setup_method(self):
        """각 테스트 메서드 실행 전 설정"""
        self.processor = PDFProcessor()
    
    def test_pdf_processor_initialization(self):
        """PDF 처리기 초기화 테스트"""
        processor = PDFProcessor()
        assert processor is not None
    
    # 속성 3: 파일 형식 검증
    @given(st.text(min_size=1))
    def test_file_format_validation_property(self, random_content):
        """**Feature: lecture-quiz-generator, Property 3: 파일 형식 검증**
        **Validates: Requirements 1.2**
        
        모든 업로드된 파일에 대해, PDF가 아닌 파일은 거부되고 적절한 오류 메시지가 표시되어야 합니다
        """
        # 비PDF 파일 타입들 테스트
        non_pdf_types = ["text/plain", "image/jpeg", "application/msword", "text/html"]
        
        for file_type in non_pdf_types:
            # 비PDF 파일 생성
            mock_file = MockUploadedFile(
                content=random_content.encode('utf-8'),
                file_type=file_type,
                name=f"test.{file_type.split('/')[-1]}"
            )
            
            # PDF가 아닌 파일은 PDFProcessorError를 발생시켜야 함
            with pytest.raises(PDFProcessorError) as exc_info:
                self.processor.extract_text_from_pdf(mock_file)
            
            # 오류 메시지가 파일 형식 관련이어야 함
            assert "파일 형식" in str(exc_info.value) or "PDF" in str(exc_info.value)
    
    @given(st.binary(min_size=4))
    def test_pdf_header_validation_property(self, random_bytes):
        """PDF 헤더가 없는 파일들이 올바르게 거부되는지 테스트"""
        # PDF 헤더(%PDF)가 아닌 바이너리 데이터
        if not random_bytes.startswith(b'%PDF'):
            mock_file = MockUploadedFile(
                content=random_bytes,
                file_type="application/pdf",  # 타입은 PDF로 설정하지만 실제 내용은 아님
                name="fake.pdf"
            )
            
            # 잘못된 PDF 파일은 오류를 발생시켜야 함
            with pytest.raises(PDFProcessorError):
                self.processor.extract_text_from_pdf(mock_file)
    
    # 속성 4: 텍스트 추출 일관성
    def test_text_extraction_consistency_property(self):
        """**Feature: lecture-quiz-generator, Property 4: 텍스트 추출 일관성**
        **Validates: Requirements 1.3**
        
        모든 유효한 PDF 파일에 대해, 텍스트 추출 프로세스는 읽을 수 있는 모든 내용을 추출하거나 
        실패 시 명확한 오류를 제공해야 합니다
        """
        # 간단한 PDF 생성 (최소한의 유효한 PDF 구조)
        simple_pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj
2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj
3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
>>
endobj
4 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
100 700 Td
(Hello World) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000206 00000 n 
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
300
%%EOF"""
        
        mock_pdf = MockUploadedFile(
            content=simple_pdf_content,
            file_type="application/pdf",
            name="test.pdf"
        )
        
        # 유효한 PDF에서는 텍스트를 추출하거나 명확한 오류를 제공해야 함
        try:
            result = self.processor.extract_text_from_pdf(mock_pdf)
            # 성공한 경우 문자열이어야 함
            assert isinstance(result, str)
            # 빈 문자열이 아니어야 함 (텍스트가 있는 PDF이므로)
            assert len(result.strip()) > 0
        except PDFProcessorError as e:
            # 실패한 경우 명확한 오류 메시지가 있어야 함
            assert len(str(e)) > 0
            assert isinstance(e, PDFProcessorError)
    
    def test_empty_pdf_handling_consistency(self):
        """빈 PDF 파일 처리 일관성 테스트"""
        # 페이지가 없는 PDF
        empty_pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj
2 0 obj
<<
/Type /Pages
/Kids []
/Count 0
>>
endobj
xref
0 3
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
trailer
<<
/Size 3
/Root 1 0 R
>>
startxref
100
%%EOF"""
        
        mock_empty_pdf = MockUploadedFile(
            content=empty_pdf_content,
            file_type="application/pdf",
            name="empty.pdf"
        )
        
        # 빈 PDF는 명확한 오류를 제공해야 함
        with pytest.raises(PDFProcessorError) as exc_info:
            self.processor.extract_text_from_pdf(mock_empty_pdf)
        
        # 오류 메시지가 페이지 관련이어야 함
        assert "페이지" in str(exc_info.value) or "텍스트" in str(exc_info.value)
    
    # 속성 8: 텍스트 청킹 일관성
    @given(st.text(min_size=100, max_size=50000))
    def test_text_chunking_consistency_property(self, text):
        """**Feature: lecture-quiz-generator, Property 8: 텍스트 청킹 일관성**
        **Validates: Requirements 6.2**
        
        모든 토큰 제한을 초과하는 텍스트에 대해, 청킹 프로세스는 원본 내용을 보존하면서 
        처리 가능한 세그먼트로 분할해야 합니다
        """
        max_tokens = 100  # 작은 값으로 설정하여 청킹이 발생하도록 함
        
        chunks = self.processor.chunk_text_if_needed(text, max_tokens)
        
        # 청킹 결과는 리스트여야 함
        assert isinstance(chunks, list)
        
        # 적어도 하나의 청크는 있어야 함
        assert len(chunks) > 0
        
        # 모든 청크는 문자열이어야 함
        for chunk in chunks:
            assert isinstance(chunk, str)
        
        # 청크들을 합쳤을 때 원본 내용이 보존되어야 함 (공백 정규화 고려)
        combined = " ".join(chunk.strip() for chunk in chunks if chunk.strip())
        original_normalized = " ".join(text.split())
        
        # 내용의 핵심이 보존되었는지 확인 (완전히 동일하지 않을 수 있지만 주요 단어들은 보존)
        if original_normalized:
            original_words = set(original_normalized.split())
            combined_words = set(combined.split())
            
            # 원본 단어의 최소 80%는 보존되어야 함
            if len(original_words) > 0:
                preserved_ratio = len(original_words & combined_words) / len(original_words)
                assert preserved_ratio >= 0.8, f"단어 보존 비율이 너무 낮음: {preserved_ratio}"
        
        # 각 청크는 토큰 제한을 준수해야 함 (대략적으로)
        max_chars = max_tokens * 4
        for chunk in chunks:
            if chunk.strip():  # 빈 청크가 아닌 경우만
                assert len(chunk) <= max_chars * 1.1, f"청크가 너무 큼: {len(chunk)} > {max_chars}"
    
    @given(st.text(min_size=1, max_size=1000))
    def test_small_text_no_chunking_property(self, small_text):
        """작은 텍스트는 청킹되지 않아야 함"""
        max_tokens = 1000  # 큰 값으로 설정
        
        chunks = self.processor.chunk_text_if_needed(small_text, max_tokens)
        
        # 작은 텍스트는 하나의 청크로만 반환되어야 함
        assert len(chunks) == 1
        assert chunks[0] == small_text
    
    def test_empty_text_chunking(self):
        """빈 텍스트 청킹 테스트"""
        empty_texts = ["", None, "   ", "\n\n"]
        
        for empty_text in empty_texts:
            chunks = self.processor.chunk_text_if_needed(empty_text, 100)
            
            if empty_text is None or not empty_text or not empty_text.strip():
                assert chunks == []
            else:
                # 공백만 있는 경우에도 빈 리스트 반환
                assert chunks == []
    
    # 단위 테스트들
    def test_valid_pdf_processing(self):
        """유효한 PDF 파일 처리 테스트"""
        # 간단한 유효한 PDF 내용
        valid_pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj
2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj
3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
>>
endobj
4 0 obj
<<
/Length 50
>>
stream
BT
/F1 12 Tf
100 700 Td
(Test Content) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000206 00000 n 
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
320
%%EOF"""
        
        mock_pdf = MockUploadedFile(
            content=valid_pdf_content,
            file_type="application/pdf",
            name="valid.pdf"
        )
        
        # 유효한 PDF에서 텍스트 추출이 성공하거나 명확한 오류 제공
        try:
            result = self.processor.extract_text_from_pdf(mock_pdf)
            assert isinstance(result, str)
        except PDFProcessorError as e:
            # 명확한 오류 메시지가 있어야 함
            assert len(str(e)) > 0
    
    def test_invalid_file_format_handling(self):
        """잘못된 파일 형식 처리 테스트"""
        # 텍스트 파일
        text_file = MockUploadedFile(
            content=b"This is just text content",
            file_type="text/plain",
            name="test.txt"
        )
        
        with pytest.raises(PDFProcessorError) as exc_info:
            self.processor.extract_text_from_pdf(text_file)
        
        assert "파일 형식" in str(exc_info.value)
        
        # 이미지 파일
        image_file = MockUploadedFile(
            content=b"\x89PNG\r\n\x1a\n",  # PNG 헤더
            file_type="image/png",
            name="test.png"
        )
        
        with pytest.raises(PDFProcessorError) as exc_info:
            self.processor.extract_text_from_pdf(image_file)
        
        assert "파일 형식" in str(exc_info.value)
    
    def test_empty_pdf_handling(self):
        """빈 PDF 및 오류 케이스 테스트"""
        # 페이지가 없는 PDF
        empty_pdf = MockUploadedFile(
            content=b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj
2 0 obj
<<
/Type /Pages
/Kids []
/Count 0
>>
endobj
xref
0 3
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
trailer
<<
/Size 3
/Root 1 0 R
>>
startxref
100
%%EOF""",
            file_type="application/pdf",
            name="empty.pdf"
        )
        
        with pytest.raises(PDFProcessorError) as exc_info:
            self.processor.extract_text_from_pdf(empty_pdf)
        
        assert "페이지" in str(exc_info.value)
    
    def test_corrupted_pdf_handling(self):
        """손상된 PDF 처리 테스트"""
        # 잘못된 PDF 헤더
        corrupted_pdf = MockUploadedFile(
            content=b"This is not a PDF file",
            file_type="application/pdf",
            name="corrupted.pdf"
        )
        
        with pytest.raises(PDFProcessorError):
            self.processor.extract_text_from_pdf(corrupted_pdf)
    
    def test_text_content_validation(self):
        """텍스트 내용 검증 테스트"""
        # 유효한 텍스트
        valid_text = "이것은 유효한 텍스트입니다. 충분한 길이와 의미있는 내용을 가지고 있습니다."
        assert self.processor.validate_pdf_content(valid_text) == True
        
        # 너무 짧은 텍스트
        short_text = "짧음"
        assert self.processor.validate_pdf_content(short_text) == False
        
        # 빈 텍스트
        assert self.processor.validate_pdf_content("") == False
        assert self.processor.validate_pdf_content(None) == False
        
        # 특수문자만 있는 텍스트
        special_chars = "!@#$%^&*()_+"
        assert self.processor.validate_pdf_content(special_chars) == False
        
        # 공백만 있는 텍스트
        whitespace_text = "   \n\t   "
        assert self.processor.validate_pdf_content(whitespace_text) == False
    
    def test_text_chunking_functionality(self):
        """텍스트 청킹 기능 테스트"""
        # 짧은 텍스트 (청킹 불필요)
        short_text = "이것은 짧은 텍스트입니다."
        chunks = self.processor.chunk_text_if_needed(short_text, 1000)
        assert len(chunks) == 1
        assert chunks[0] == short_text
        
        # 긴 텍스트 (청킹 필요)
        long_text = "이것은 매우 긴 텍스트입니다. " * 100
        chunks = self.processor.chunk_text_if_needed(long_text, 50)  # 작은 토큰 제한
        assert len(chunks) > 1
        
        # 모든 청크가 문자열이어야 함
        for chunk in chunks:
            assert isinstance(chunk, str)
            assert len(chunk.strip()) > 0
        
        # 빈 텍스트 처리
        empty_chunks = self.processor.chunk_text_if_needed("", 100)
        assert empty_chunks == []
    
    def test_file_format_validation_methods(self):
        """파일 형식 검증 메서드 테스트"""
        # PDF 타입 파일
        pdf_file = MockUploadedFile(
            content=b"%PDF-1.4",
            file_type="application/pdf",
            name="test.pdf"
        )
        assert self.processor._validate_file_format(pdf_file) == True
        
        # 비PDF 타입 파일
        text_file = MockUploadedFile(
            content=b"text content",
            file_type="text/plain",
            name="test.txt"
        )
        assert self.processor._validate_file_format(text_file) == False
        
        # 파일 경로 테스트
        assert self.processor._validate_file_format("test.pdf") == True
        assert self.processor._validate_file_format("test.txt") == False
        assert self.processor._validate_file_format("TEST.PDF") == True  # 대소문자 무관
    
    def test_text_cleaning_functionality(self):
        """텍스트 정리 기능 테스트"""
        # 연속된 공백 정리
        messy_text = "이것은    매우     지저분한\n\n\n텍스트입니다."
        cleaned = self.processor._clean_extracted_text(messy_text)
        assert "    " not in cleaned
        assert "\n\n\n" not in cleaned
        
        # 특수문자 정리
        special_text = "텍스트§¶•‡†‡내용"
        cleaned = self.processor._clean_extracted_text(special_text)
        # 한글과 기본 구두점은 보존되어야 함
        assert "텍스트" in cleaned
        assert "내용" in cleaned
        
        # 빈 텍스트 처리
        assert self.processor._clean_extracted_text("") == ""
        assert self.processor._clean_extracted_text(None) == ""
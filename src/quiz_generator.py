"""
퀴즈 생성기 메인 모듈
전체 워크플로우를 조율하는 메인 엔진입니다.
"""

from typing import Dict, Optional
from abc import ABC, abstractmethod

from .pdf_processor import PDFProcessorInterface
from .ai_engine import AIEngineInterface
from .response_parser import ResponseParserInterface


class QuizGeneratorInterface(ABC):
    """퀴즈 생성기 인터페이스"""
    
    @abstractmethod
    def generate_quiz_from_pdf(self, uploaded_file, api_key: str) -> Dict:
        """PDF 파일로부터 퀴즈를 생성합니다."""
        pass


class QuizGenerator(QuizGeneratorInterface):
    """퀴즈 생성기 구현체"""
    
    def __init__(
        self,
        pdf_processor: PDFProcessorInterface,
        ai_engine: AIEngineInterface,
        response_parser: ResponseParserInterface
    ):
        """퀴즈 생성기를 초기화합니다."""
        self.pdf_processor = pdf_processor
        self.ai_engine = ai_engine
        self.response_parser = response_parser
    
    def generate_quiz_from_pdf(self, uploaded_file, api_key: str) -> Dict:
        """PDF 파일로부터 퀴즈를 생성합니다."""
        # 구현은 다음 태스크에서 진행
        raise NotImplementedError("구현 예정")
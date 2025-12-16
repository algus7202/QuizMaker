"""
퀴즈 생성기 테스트
"""

import pytest
from unittest.mock import Mock

from src.quiz_generator import QuizGenerator
from src.pdf_processor import PDFProcessorInterface
from src.ai_engine import AIEngineInterface
from src.response_parser import ResponseParserInterface


class TestQuizGenerator:
    """퀴즈 생성기 테스트 클래스"""
    
    def setup_method(self):
        """각 테스트 메서드 실행 전 설정"""
        self.pdf_processor = Mock(spec=PDFProcessorInterface)
        self.ai_engine = Mock(spec=AIEngineInterface)
        self.response_parser = Mock(spec=ResponseParserInterface)
        
        self.generator = QuizGenerator(
            self.pdf_processor,
            self.ai_engine,
            self.response_parser
        )
    
    def test_quiz_generator_initialization(self):
        """퀴즈 생성기 초기화 테스트"""
        assert self.generator is not None
        assert self.generator.pdf_processor is not None
        assert self.generator.ai_engine is not None
        assert self.generator.response_parser is not None
    
    # 실제 구현 테스트는 다음 태스크에서 추가될 예정
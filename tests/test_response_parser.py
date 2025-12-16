"""
응답 파서 테스트
"""

import pytest
from hypothesis import given, strategies as st

from src.response_parser import ResponseParser


class TestResponseParser:
    """응답 파서 테스트 클래스"""
    
    def setup_method(self):
        """각 테스트 메서드 실행 전 설정"""
        self.parser = ResponseParser()
    
    def test_response_parser_initialization(self):
        """응답 파서 초기화 테스트"""
        parser = ResponseParser()
        assert parser is not None
    
    # 실제 구현 테스트는 다음 태스크에서 추가될 예정
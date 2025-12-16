"""
AI 엔진 테스트
"""

import pytest
from hypothesis import given, strategies as st

from src.ai_engine import AIEngine


class TestAIEngine:
    """AI 엔진 테스트 클래스"""
    
    def test_ai_engine_initialization(self):
        """AI 엔진 초기화 테스트"""
        engine = AIEngine("test_api_key")
        assert engine is not None
        assert engine.api_key == "test_api_key"
    
    # 실제 구현 테스트는 다음 태스크에서 추가될 예정
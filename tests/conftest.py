"""
Pytest 설정 및 공통 픽스처
"""

import pytest
from hypothesis import settings, Verbosity

# Hypothesis 설정
settings.register_profile("default", max_examples=100, verbosity=Verbosity.normal)
settings.load_profile("default")


@pytest.fixture
def sample_pdf_text():
    """테스트용 샘플 PDF 텍스트"""
    return """
    컴퓨터 과학 개론
    
    1. 알고리즘이란?
    알고리즘은 문제를 해결하기 위한 단계별 절차입니다.
    
    2. 데이터 구조
    데이터 구조는 데이터를 효율적으로 저장하고 관리하는 방법입니다.
    
    3. 프로그래밍 언어
    프로그래밍 언어는 컴퓨터와 소통하기 위한 도구입니다.
    """


@pytest.fixture
def sample_quiz_json():
    """테스트용 샘플 퀴즈 JSON"""
    return {
        "multiple_choice": [
            {
                "question": "알고리즘이란 무엇인가?",
                "options": ["문제 해결 절차", "데이터 저장 방법", "프로그래밍 도구", "컴퓨터 하드웨어"],
                "correct_answer": 0,
                "explanation": "알고리즘은 문제를 해결하기 위한 단계별 절차입니다."
            }
        ],
        "true_false": [
            {
                "statement": "데이터 구조는 데이터를 효율적으로 관리하는 방법이다.",
                "correct_answer": True,
                "explanation": "맞습니다. 데이터 구조는 데이터를 효율적으로 저장하고 관리하는 방법입니다."
            }
        ],
        "short_answer": [
            {
                "question": "프로그래밍 언어의 목적은?",
                "answer": "컴퓨터와 소통하기 위한 도구",
                "explanation": "프로그래밍 언어는 사람과 컴퓨터 간의 의사소통을 위한 도구입니다."
            }
        ],
        "matching": [
            {
                "items": ["알고리즘", "데이터구조", "프로그래밍언어", "컴퓨터"],
                "descriptions": ["문제해결절차", "데이터관리방법", "소통도구", "전자기기"],
                "correct_matches": [0, 1, 2, 3],
                "explanation": "각 개념과 정의가 올바르게 매칭됩니다."
            }
        ]
    }
"""
AI 엔진 모듈
Google Gemini API를 사용하여 퀴즈를 생성하는 기능을 제공합니다.
"""

import json
import re
from typing import Dict, Optional
from abc import ABC, abstractmethod

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class AIEngineInterface(ABC):
    """AI 엔진 인터페이스"""
    
    @abstractmethod
    def generate_quiz(self, text: str) -> Dict:
        """텍스트를 기반으로 퀴즈를 생성합니다."""
        pass
    
    @abstractmethod
    def validate_api_key(self, api_key: str) -> bool:
        """API 키의 유효성을 검증합니다."""
        pass


class AIEngineError(Exception):
    """AI 엔진 관련 예외"""
    pass


class AIEngine(AIEngineInterface):
    """AI 엔진 구현체"""
    
    def __init__(self, api_key: str):
        """AI 엔진을 초기화합니다."""
        if not GEMINI_AVAILABLE:
            raise AIEngineError("google-generativeai 패키지가 설치되지 않았습니다.")
        
        self.api_key = api_key
        if not self.validate_api_key(api_key):
            raise AIEngineError("유효하지 않은 API 키입니다.")
        
        # Gemini 설정
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        
        # 생성 설정
        self.generation_config = {
            "temperature": 0.7,
            "top_p": 0.8,
            "top_k": 40,
            "max_output_tokens": 4096,
        }
    
    def generate_quiz(self, text: str) -> Dict:
        """텍스트를 기반으로 퀴즈를 생성합니다."""
        if not text or not text.strip():
            raise AIEngineError("텍스트가 비어있습니다.")
        
        try:
            prompt = self._create_quiz_prompt(text)
            
            # API 호출
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config
            )
            
            if not response.text:
                raise AIEngineError("AI로부터 응답을 받지 못했습니다.")
            
            # JSON 파싱 시도
            quiz_data = self._parse_ai_response(response.text)
            return quiz_data
            
        except Exception as e:
            if isinstance(e, AIEngineError):
                raise
            raise AIEngineError(f"퀴즈 생성 중 오류가 발생했습니다: {str(e)}")
    
    def validate_api_key(self, api_key: str) -> bool:
        """API 키의 유효성을 검증합니다."""
        if not api_key or not isinstance(api_key, str):
            return False
        
        # 기본적인 형식 검증 (Google API 키는 보통 39자)
        if len(api_key) < 30:
            return False
        
        # 영숫자와 하이픈, 언더스코어만 허용
        if not re.match(r'^[A-Za-z0-9_-]+$', api_key):
            return False
        
        return True
    
    def _create_quiz_prompt(self, text: str) -> str:
        """퀴즈 생성을 위한 프롬프트를 생성합니다."""
        prompt = f"""당신은 교육 전문가입니다. 주어진 강의노트 내용을 바탕으로 다음 조건에 맞는 퀴즈를 생성해주세요:

1. 4지선다형 5문제 (각 문제마다 4개의 선택지와 정답 인덱스, 설명 포함)
2. OX퀴즈 5문제 (참/거짓 진술과 정답, 설명 포함)
3. 단답형 2문제 (문제와 예상 답안, 설명 포함)
4. 짝짓기 1문제 (4개 항목과 4개 설명의 매칭, 설명 포함)

중요 조건:
- 모든 문제는 서로 다른 개념을 다뤄야 함
- 강의 내용 전체를 골고루 커버해야 함
- 응답은 반드시 유효한 JSON 형식이어야 함
- 모든 문제, 답안, 설명은 한국어로 작성해주세요
- JSON만 반환하고 다른 텍스트는 포함하지 마세요

JSON 구조:
{{
  "multiple_choice": [
    {{
      "question": "문제 내용",
      "options": ["선택지1", "선택지2", "선택지3", "선택지4"],
      "correct_answer": 0,
      "explanation": "정답 설명"
    }}
  ],
  "true_false": [
    {{
      "statement": "참/거짓 진술",
      "correct_answer": true,
      "explanation": "정답 설명"
    }}
  ],
  "short_answer": [
    {{
      "question": "단답형 문제",
      "answer": "예상 답안",
      "explanation": "답안 설명"
    }}
  ],
  "matching": [
    {{
      "items": ["항목1", "항목2", "항목3", "항목4"],
      "descriptions": ["설명1", "설명2", "설명3", "설명4"],
      "correct_matches": [0, 1, 2, 3],
      "explanation": "매칭 설명"
    }}
  ]
}}

강의노트 내용:
{text}

위 JSON 구조에 맞춰 한국어로 퀴즈를 생성해주세요."""
        
        return prompt
    
    def _parse_ai_response(self, response: str) -> Dict:
        """AI 응답을 파싱합니다."""
        try:
            # JSON 부분만 추출 시도
            response = response.strip()
            
            # ```json 블록이 있는 경우 처리
            if '```json' in response:
                start = response.find('```json') + 7
                end = response.find('```', start)
                if end != -1:
                    response = response[start:end].strip()
            elif '```' in response:
                start = response.find('```') + 3
                end = response.find('```', start)
                if end != -1:
                    response = response[start:end].strip()
            
            # JSON 파싱
            quiz_data = json.loads(response)
            
            # 기본 구조 검증
            required_keys = ['multiple_choice', 'true_false', 'short_answer', 'matching']
            for key in required_keys:
                if key not in quiz_data:
                    raise AIEngineError(f"필수 키 '{key}'가 응답에 없습니다.")
            
            return quiz_data
            
        except json.JSONDecodeError as e:
            raise AIEngineError(f"AI 응답을 JSON으로 파싱할 수 없습니다: {str(e)}")
        except Exception as e:
            raise AIEngineError(f"AI 응답 처리 중 오류가 발생했습니다: {str(e)}")
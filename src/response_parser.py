"""
응답 파서 모듈
AI 응답을 파싱하고 검증하는 기능을 제공합니다.
"""

import json
from typing import Dict, List, Any
from abc import ABC, abstractmethod


class ResponseParserInterface(ABC):
    """응답 파서 인터페이스"""
    
    @abstractmethod
    def parse_quiz_json(self, json_str: str) -> Dict:
        """JSON 문자열을 퀴즈 데이터로 파싱합니다."""
        pass
    
    @abstractmethod
    def validate_quiz_structure(self, quiz_data: Dict) -> bool:
        """퀴즈 데이터 구조의 유효성을 검증합니다."""
        pass
    
    @abstractmethod
    def format_quiz_for_display(self, quiz_data: Dict) -> Dict:
        """퀴즈 데이터를 표시용으로 포맷합니다."""
        pass


class ResponseParserError(Exception):
    """응답 파서 관련 예외"""
    pass


class ResponseParser(ResponseParserInterface):
    """응답 파서 구현체"""
    
    def parse_quiz_json(self, json_str: str) -> Dict:
        """JSON 문자열을 퀴즈 데이터로 파싱합니다."""
        try:
            quiz_data = json.loads(json_str)
            
            if not self.validate_quiz_structure(quiz_data):
                raise ResponseParserError("퀴즈 데이터 구조가 유효하지 않습니다.")
            
            return quiz_data
            
        except json.JSONDecodeError as e:
            raise ResponseParserError(f"JSON 파싱 오류: {str(e)}")
        except Exception as e:
            if isinstance(e, ResponseParserError):
                raise
            raise ResponseParserError(f"퀴즈 데이터 파싱 중 오류가 발생했습니다: {str(e)}")
    
    def validate_quiz_structure(self, quiz_data: Dict) -> bool:
        """퀴즈 데이터 구조의 유효성을 검증합니다."""
        try:
            # 필수 키 확인
            required_keys = ['multiple_choice', 'true_false', 'short_answer', 'matching']
            for key in required_keys:
                if key not in quiz_data:
                    return False
            
            # 4지선다 검증 (5문제)
            mc_questions = quiz_data['multiple_choice']
            if not isinstance(mc_questions, list) or len(mc_questions) != 5:
                return False
            
            for q in mc_questions:
                if not all(key in q for key in ['question', 'options', 'correct_answer', 'explanation']):
                    return False
                if not isinstance(q['options'], list) or len(q['options']) != 4:
                    return False
                if not isinstance(q['correct_answer'], int) or q['correct_answer'] not in [0, 1, 2, 3]:
                    return False
            
            # OX 퀴즈 검증 (5문제)
            tf_questions = quiz_data['true_false']
            if not isinstance(tf_questions, list) or len(tf_questions) != 5:
                return False
            
            for q in tf_questions:
                if not all(key in q for key in ['statement', 'correct_answer', 'explanation']):
                    return False
                if not isinstance(q['correct_answer'], bool):
                    return False
            
            # 단답형 검증 (2문제)
            sa_questions = quiz_data['short_answer']
            if not isinstance(sa_questions, list) or len(sa_questions) != 2:
                return False
            
            for q in sa_questions:
                if not all(key in q for key in ['question', 'answer', 'explanation']):
                    return False
            
            # 짝짓기 검증 (1문제)
            matching_questions = quiz_data['matching']
            if not isinstance(matching_questions, list) or len(matching_questions) != 1:
                return False
            
            m = matching_questions[0]
            if not all(key in m for key in ['items', 'descriptions', 'correct_matches', 'explanation']):
                return False
            if not isinstance(m['items'], list) or len(m['items']) != 4:
                return False
            if not isinstance(m['descriptions'], list) or len(m['descriptions']) != 4:
                return False
            if not isinstance(m['correct_matches'], list) or len(m['correct_matches']) != 4:
                return False
            
            return True
            
        except Exception:
            return False
    
    def format_quiz_for_display(self, quiz_data: Dict) -> Dict:
        """퀴즈 데이터를 표시용으로 포맷합니다."""
        try:
            formatted_data = {
                'multiple_choice': [],
                'true_false': [],
                'short_answer': [],
                'matching': []
            }
            
            # 4지선다 포맷팅
            for i, q in enumerate(quiz_data['multiple_choice'], 1):
                formatted_q = {
                    'number': i,
                    'question': q['question'],
                    'options': q['options'],
                    'correct_answer': q['options'][q['correct_answer']],
                    'correct_index': q['correct_answer'],
                    'explanation': q['explanation']
                }
                formatted_data['multiple_choice'].append(formatted_q)
            
            # OX 퀴즈 포맷팅
            for i, q in enumerate(quiz_data['true_false'], 1):
                formatted_q = {
                    'number': i,
                    'statement': q['statement'],
                    'correct_answer': "참" if q['correct_answer'] else "거짓",
                    'correct_bool': q['correct_answer'],
                    'explanation': q['explanation']
                }
                formatted_data['true_false'].append(formatted_q)
            
            # 단답형 포맷팅
            for i, q in enumerate(quiz_data['short_answer'], 1):
                formatted_q = {
                    'number': i,
                    'question': q['question'],
                    'answer': q['answer'],
                    'explanation': q['explanation']
                }
                formatted_data['short_answer'].append(formatted_q)
            
            # 짝짓기 포맷팅
            if quiz_data['matching']:
                m = quiz_data['matching'][0]
                formatted_m = {
                    'number': 1,
                    'items': m['items'],
                    'descriptions': m['descriptions'],
                    'correct_matches': m['correct_matches'],
                    'matched_pairs': [],
                    'explanation': m['explanation']
                }
                
                # 정답 매칭 생성
                for i, match_idx in enumerate(m['correct_matches']):
                    formatted_m['matched_pairs'].append((
                        m['items'][i],
                        m['descriptions'][match_idx]
                    ))
                
                formatted_data['matching'].append(formatted_m)
            
            return formatted_data
            
        except Exception as e:
            raise ResponseParserError(f"퀴즈 데이터 포맷팅 중 오류가 발생했습니다: {str(e)}")
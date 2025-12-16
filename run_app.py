#!/usr/bin/env python3
"""
강의노트 퀴즈 생성기 실행 스크립트
"""

import subprocess
import sys
import os

def main():
    """애플리케이션 실행"""
    try:
        # Streamlit 앱 실행
        print("🚀 강의노트 퀴즈 생성기를 시작합니다...")
        print("📱 웹 브라우저에서 자동으로 열립니다.")
        print("🛑 종료하려면 Ctrl+C를 누르세요.")
        
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "main.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ])
        
    except KeyboardInterrupt:
        print("\n👋 애플리케이션을 종료합니다.")
    except Exception as e:
        print(f"❌ 오류가 발생했습니다: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
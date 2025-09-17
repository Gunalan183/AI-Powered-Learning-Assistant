#!/usr/bin/env python3
"""
Script to run the Streamlit frontend
"""

import subprocess
import sys
import os

if __name__ == "__main__":
    print("🎨 Starting AI Learning Assistant Frontend...")
    print("🌐 Streamlit will open in your browser automatically")
    print("🔄 Press Ctrl+C to stop the server")
    
    # Run streamlit
    frontend_path = os.path.join(os.path.dirname(__file__), 'frontend', 'streamlit_app.py')
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", frontend_path,
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Frontend stopped!")
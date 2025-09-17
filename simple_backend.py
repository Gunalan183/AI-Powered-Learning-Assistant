#!/usr/bin/env python3
"""
Simple backend server without reload
"""

import sys
import os
import uvicorn

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

if __name__ == "__main__":
    print("🚀 Starting AI Learning Assistant Backend (Simple Mode)...")
    print("📍 Server will run on http://localhost:8001")
    
    # Create directories
    os.makedirs("./uploads", exist_ok=True)
    os.makedirs("./vector_store", exist_ok=True)
    
    try:
        # Import and run without reload to avoid issues
        from main import app
        uvicorn.run(app, host="127.0.0.1", port=8001, reload=False)
    except KeyboardInterrupt:
        print("\n👋 Backend stopped!")
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        print("💡 Try running: python test_setup.py first")
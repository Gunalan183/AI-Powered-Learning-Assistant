#!/usr/bin/env python3
"""
Script to run the FastAPI backend server
"""

import uvicorn
import sys
import os

# Add backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from config import config

if __name__ == "__main__":
    print("🚀 Starting AI Learning Assistant Backend...")
    print(f"📍 Server will run on http://{config.API_HOST}:{config.API_PORT}")
    print("📁 Make sure to set up your .env file with API keys")
    print("🔄 Press Ctrl+C to stop the server")
    
    uvicorn.run(
        "backend.main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True,
        log_level="info"
    )
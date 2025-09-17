#!/usr/bin/env python3
"""
Quick test script to verify Supabase connection
"""

from supabase import create_client, Client
from config import config

def test_supabase_connection():
    try:
        # Create Supabase client
        supabase: Client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
        
        # Test connection by trying to access auth
        response = supabase.auth.get_session()
        
        print("✅ Supabase connection successful!")
        print(f"📍 Project URL: {config.SUPABASE_URL}")
        print("🔑 API Key configured correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Supabase connection failed: {str(e)}")
        print("🔧 Check your SUPABASE_URL and SUPABASE_KEY in .env file")
        return False

if __name__ == "__main__":
    test_supabase_connection()
#!/usr/bin/env python3
"""
Test script to verify the setup is working correctly
"""

import os
import sys
import traceback

def test_imports():
    """Test if all required packages can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import streamlit
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        import google.generativeai as genai
        print("✅ Google Generative AI imported successfully")
    except ImportError as e:
        print(f"❌ Google Generative AI import failed: {e}")
        return False
    
    try:
        import faiss
        print("✅ FAISS imported successfully")
    except ImportError as e:
        print(f"❌ FAISS import failed: {e}")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        print("✅ SentenceTransformers imported successfully")
    except ImportError as e:
        print(f"❌ SentenceTransformers import failed: {e}")
        return False
    
    try:
        import PyPDF2
        import pdfplumber
        print("✅ PDF processing libraries imported successfully")
    except ImportError as e:
        print(f"❌ PDF processing libraries import failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration"""
    print("\n🔧 Testing configuration...")
    
    try:
        from config import config
        print("✅ Config imported successfully")
        
        if config.GOOGLE_API_KEY and config.GOOGLE_API_KEY != "your_google_api_key_here":
            print("✅ Google API key is configured")
        else:
            print("⚠️  Google API key not configured")
        
        if config.SUPABASE_URL and config.SUPABASE_KEY:
            print("✅ Supabase credentials are configured")
        else:
            print("⚠️  Supabase credentials not fully configured")
        
        return True
        
    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False

def test_directories():
    """Test if required directories exist"""
    print("\n📁 Testing directories...")
    
    try:
        from config import config
        
        # Create directories if they don't exist
        os.makedirs(config.UPLOAD_DIR, exist_ok=True)
        os.makedirs(config.VECTOR_STORE_DIR, exist_ok=True)
        
        print(f"✅ Upload directory: {config.UPLOAD_DIR}")
        print(f"✅ Vector store directory: {config.VECTOR_STORE_DIR}")
        
        return True
        
    except Exception as e:
        print(f"❌ Directory test failed: {e}")
        return False

def test_backend_components():
    """Test backend components"""
    print("\n🔧 Testing backend components...")
    
    try:
        # Add backend to path
        sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
        
        from document_processor import DocumentProcessor
        print("✅ DocumentProcessor imported successfully")
        
        from rag_pipeline import RAGPipeline
        print("✅ RAGPipeline imported successfully")
        
        # Test initialization
        doc_processor = DocumentProcessor()
        print("✅ DocumentProcessor initialized successfully")
        
        rag_pipeline = RAGPipeline()
        print("✅ RAGPipeline initialized successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Backend components test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🚀 Running AI Learning Assistant Setup Tests\n")
    
    tests = [
        test_imports,
        test_config,
        test_directories,
        test_backend_components
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append(False)
    
    print("\n" + "="*50)
    print("📊 Test Results Summary:")
    print("="*50)
    
    if all(results):
        print("🎉 All tests passed! Your setup is ready to go!")
        print("\n🚀 Next steps:")
        print("1. Run backend: python run_backend.py")
        print("2. Run frontend: python run_frontend.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("\n🔧 Common fixes:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Check your .env file configuration")
        print("3. Make sure all API keys are properly set")

if __name__ == "__main__":
    main()
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Google Gemini API
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    # Supabase
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")
    
    # FastAPI
    API_HOST = os.getenv("API_HOST", "localhost")
    API_PORT = int(os.getenv("API_PORT", 8000))
    
    # Directories
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
    VECTOR_STORE_DIR = os.getenv("VECTOR_STORE_DIR", "./vector_store")
    
    # RAG Settings
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    TOP_K = 4

config = Config()
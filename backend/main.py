from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
from typing import List, Optional
import uuid

from document_processor import DocumentProcessor
from rag_pipeline import RAGPipeline
from config import config

app = FastAPI(title="AI Learning Assistant API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
doc_processor = DocumentProcessor()
rag_pipeline = RAGPipeline()

class QueryRequest(BaseModel):
    question: str
    doc_ids: Optional[List[str]] = None
    top_k: Optional[int] = 4

class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]
    metadata: dict

@app.on_event("startup")
async def startup_event():
    """Create necessary directories on startup"""
    os.makedirs(config.UPLOAD_DIR, exist_ok=True)
    os.makedirs(config.VECTOR_STORE_DIR, exist_ok=True)

@app.get("/")
async def root():
    return {"message": "AI Learning Assistant API is running!"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and process a document"""
    try:
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1]
        filename = f"{file_id}{file_extension}"
        file_path = os.path.join(config.UPLOAD_DIR, filename)
        
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process document
        doc_info = await doc_processor.process_document(file_path, file_id)
        
        # Add document to RAG index
        await rag_pipeline.add_document_to_index(file_id)
        
        return {
            "status": "success",
            "doc_id": file_id,
            "filename": file.filename,
            "pages": doc_info.get("pages", 0),
            "message": "Document uploaded and processed successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query documents using RAG pipeline"""
    try:
        result = await rag_pipeline.query(
            question=request.question,
            doc_ids=request.doc_ids,
            top_k=request.top_k
        )
        
        return QueryResponse(
            answer=result["answer"],
            sources=result["sources"],
            metadata=result["metadata"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = []
        if os.path.exists(config.UPLOAD_DIR):
            for filename in os.listdir(config.UPLOAD_DIR):
                file_path = os.path.join(config.UPLOAD_DIR, filename)
                if os.path.isfile(file_path):
                    stat = os.stat(file_path)
                    documents.append({
                        "filename": filename,
                        "size": stat.st_size,
                        "created_at": stat.st_ctime
                    })
        
        return {"documents": documents}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.API_HOST, port=config.API_PORT)
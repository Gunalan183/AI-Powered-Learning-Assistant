import os
from typing import Dict, List
import PyPDF2
import pdfplumber
import re
from config import config

class DocumentProcessor:
    def __init__(self):
        self.chunk_size = config.CHUNK_SIZE
        self.chunk_overlap = config.CHUNK_OVERLAP
    
    async def process_document(self, file_path: str, doc_id: str) -> Dict:
        """Process uploaded document and extract text"""
        try:
            # Extract text based on file type
            if file_path.lower().endswith('.pdf'):
                text, pages = self._extract_pdf_text(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_path}")
            
            # Split text into chunks
            chunks = self._split_text_into_chunks(text)
            
            # Store chunks for later indexing
            self._store_chunks(doc_id, chunks)
            
            return {
                "doc_id": doc_id,
                "pages": pages,
                "chunks": len(chunks),
                "text_length": len(text)
            }
            
        except Exception as e:
            raise Exception(f"Error processing document: {str(e)}")
    
    def _extract_pdf_text(self, file_path: str) -> tuple:
        """Extract text from PDF using pdfplumber"""
        text = ""
        pages = 0
        
        try:
            with pdfplumber.open(file_path) as pdf:
                pages = len(pdf.pages)
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            # Fallback to PyPDF2
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    pages = len(pdf_reader.pages)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as fallback_error:
                raise Exception(f"Failed to extract PDF text: {str(e)}, Fallback error: {str(fallback_error)}")
        
        return text.strip(), pages
    
    def _split_text_into_chunks(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        # Simple sentence-based chunking
        sentences = re.split(r'[.!?]+', text)
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # If adding this sentence would exceed chunk size, start a new chunk
            if len(current_chunk) + len(sentence) > self.chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    # Start new chunk with overlap
                    overlap_words = current_chunk.split()[-self.chunk_overlap:]
                    current_chunk = " ".join(overlap_words) + " " + sentence
                else:
                    current_chunk = sentence
            else:
                current_chunk += " " + sentence if current_chunk else sentence
        
        # Add the last chunk
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _store_chunks(self, doc_id: str, chunks: List[str]) -> None:
        """Store document chunks for later retrieval"""
        # Create directory for this document
        doc_dir = os.path.join(config.VECTOR_STORE_DIR, doc_id)
        os.makedirs(doc_dir, exist_ok=True)
        
        # Store chunks as text files (simple implementation)
        for i, chunk in enumerate(chunks):
            chunk_file = os.path.join(doc_dir, f"chunk_{i}.txt")
            with open(chunk_file, 'w', encoding='utf-8') as f:
                f.write(chunk)
    
    def get_document_chunks(self, doc_id: str) -> List[str]:
        """Retrieve stored chunks for a document"""
        chunks = []
        doc_dir = os.path.join(config.VECTOR_STORE_DIR, doc_id)
        
        if os.path.exists(doc_dir):
            chunk_files = sorted([f for f in os.listdir(doc_dir) if f.startswith('chunk_')])
            for chunk_file in chunk_files:
                chunk_path = os.path.join(doc_dir, chunk_file)
                with open(chunk_path, 'r', encoding='utf-8') as f:
                    chunks.append(f.read())
        
        return chunks
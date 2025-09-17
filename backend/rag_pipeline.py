import os
import google.generativeai as genai
from typing import Dict, List, Optional
import faiss
import numpy as np
import pickle
import asyncio
import hashlib
from config import config
from document_processor import DocumentProcessor

class RAGPipeline:
    def __init__(self):
        # Configure Google Gemini
        genai.configure(api_key=config.GOOGLE_API_KEY)
        # Use the correct model name for the current API version
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Use simple hash-based embeddings for now (can be upgraded later)
        self.embedding_dim = 384
        
        # Initialize document processor
        self.doc_processor = DocumentProcessor()
        
        # FAISS index
        self.index = None
        self.chunk_metadata = []
        
        # Load existing index if available
        self._load_index()
    
    def _load_index(self):
        """Load existing FAISS index and metadata"""
        index_path = os.path.join(config.VECTOR_STORE_DIR, "faiss_index.bin")
        metadata_path = os.path.join(config.VECTOR_STORE_DIR, "chunk_metadata.pkl")
        
        if os.path.exists(index_path) and os.path.exists(metadata_path):
            try:
                self.index = faiss.read_index(index_path)
                with open(metadata_path, 'rb') as f:
                    self.chunk_metadata = pickle.load(f)
                print(f"Loaded existing index with {len(self.chunk_metadata)} chunks")
            except Exception as e:
                print(f"Error loading index: {e}")
                self._initialize_empty_index()
        else:
            self._initialize_empty_index()
    
    def _initialize_empty_index(self):
        """Initialize empty FAISS index"""
        # Create FAISS index with fixed dimension
        self.index = faiss.IndexFlatIP(self.embedding_dim)  # Inner product for cosine similarity
        self.chunk_metadata = []
    
    def _save_index(self):
        """Save FAISS index and metadata"""
        index_path = os.path.join(config.VECTOR_STORE_DIR, "faiss_index.bin")
        metadata_path = os.path.join(config.VECTOR_STORE_DIR, "chunk_metadata.pkl")
        
        faiss.write_index(self.index, index_path)
        with open(metadata_path, 'wb') as f:
            pickle.dump(self.chunk_metadata, f)
    
    async def add_document_to_index(self, doc_id: str):
        """Add document chunks to FAISS index"""
        try:
            # Get document chunks
            chunks = self.doc_processor.get_document_chunks(doc_id)
            
            if not chunks:
                raise ValueError(f"No chunks found for document {doc_id}")
            
            # Generate simple embeddings (hash-based for now)
            embeddings = self._generate_simple_embeddings(chunks)
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            
            # Add to index
            self.index.add(embeddings.astype('float32'))
            
            # Store metadata
            for i, chunk in enumerate(chunks):
                self.chunk_metadata.append({
                    "doc_id": doc_id,
                    "chunk_id": i,
                    "text": chunk
                })
            
            # Save updated index
            self._save_index()
            
            return {"status": "success", "chunks_added": len(chunks)}
            
        except Exception as e:
            raise Exception(f"Error adding document to index: {str(e)}")
    
    async def query(self, question: str, doc_ids: Optional[List[str]] = None, top_k: int = 4) -> Dict:
        """Query documents using RAG pipeline"""
        try:
            if self.index.ntotal == 0:
                return {
                    "answer": "No documents have been indexed yet. Please upload some documents first.",
                    "sources": [],
                    "metadata": {"model": "gemini-pro", "chunks_searched": 0}
                }
            
            # Generate query embedding
            query_embedding = self._generate_simple_embeddings([question])
            faiss.normalize_L2(query_embedding)
            
            # Search FAISS index
            scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
            
            # Retrieve relevant chunks
            relevant_chunks = []
            sources = []
            
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.chunk_metadata):
                    chunk_meta = self.chunk_metadata[idx]
                    
                    # Filter by doc_ids if specified
                    if doc_ids and chunk_meta["doc_id"] not in doc_ids:
                        continue
                    
                    relevant_chunks.append(chunk_meta["text"])
                    sources.append({
                        "doc_id": chunk_meta["doc_id"],
                        "chunk_id": chunk_meta["chunk_id"],
                        "text_snippet": chunk_meta["text"][:200] + "...",
                        "score": float(score)
                    })
            
            # Generate answer using Gemini
            context = "\n\n".join(relevant_chunks)
            answer = await self._generate_answer(question, context)
            
            return {
                "answer": answer,
                "sources": sources,
                "metadata": {
                    "model": "gemini-1.5-flash",
                    "chunks_searched": len(relevant_chunks),
                    "total_chunks": self.index.ntotal
                }
            }
            
        except Exception as e:
            raise Exception(f"Error processing query: {str(e)}")
    
    async def _generate_answer(self, question: str, context: str) -> str:
        """Generate answer using Google Gemini with retry logic"""
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                # Shorter, more focused prompt
                prompt = f"""Context: {context[:2000]}...

Question: {question}

Answer based on the context above:"""
                
                # Configure generation with timeout settings
                generation_config = genai.types.GenerationConfig(
                    max_output_tokens=500,
                    temperature=0.7,
                )
                
                # Use asyncio to run the synchronous generate_content in a thread
                loop = asyncio.get_event_loop()
                
                # Add timeout wrapper
                response = await asyncio.wait_for(
                    loop.run_in_executor(
                        None, 
                        lambda: self.model.generate_content(
                            prompt, 
                            generation_config=generation_config
                        )
                    ),
                    timeout=30.0  # 30 second timeout
                )
                
                if response and response.text:
                    return response.text.strip()
                else:
                    return "I couldn't generate a proper response. Please try again."
                    
            except asyncio.TimeoutError:
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay)
                    continue
                return "Request timed out. Please check your internet connection and try again."
                
            except Exception as e:
                error_msg = str(e).lower()
                
                # Handle specific error types
                if "dns" in error_msg or "getaddrinfo" in error_msg:
                    if attempt < max_retries - 1:
                        await asyncio.sleep(retry_delay * 2)  # Longer delay for DNS issues
                        continue
                    return "Network connection issue. Please check your internet connection and try again."
                
                elif "503" in error_msg or "unavailable" in error_msg:
                    if attempt < max_retries - 1:
                        await asyncio.sleep(retry_delay)
                        continue
                    return "Google AI service is temporarily unavailable. Please try again in a few moments."
                
                elif "quota" in error_msg or "limit" in error_msg:
                    return "API quota exceeded. Please check your Google AI API usage limits."
                
                elif "authentication" in error_msg or "api key" in error_msg:
                    return "API key issue. Please check your Google AI API key configuration."
                
                else:
                    if attempt < max_retries - 1:
                        await asyncio.sleep(retry_delay)
                        continue
                    return f"Error generating answer: {str(e)}"
        
        # Fallback: return a simple response based on context
        return self._generate_fallback_answer(question, context)
    
    def _generate_fallback_answer(self, question: str, context: str) -> str:
        """Generate a simple fallback answer when AI API is unavailable"""
        try:
            # Simple keyword matching fallback
            question_lower = question.lower()
            context_lower = context.lower()
            
            # Find sentences in context that contain question keywords
            question_words = set(question_lower.split())
            context_sentences = context.split('.')
            
            relevant_sentences = []
            for sentence in context_sentences[:10]:  # Check first 10 sentences
                sentence_words = set(sentence.lower().split())
                if len(question_words.intersection(sentence_words)) >= 2:
                    relevant_sentences.append(sentence.strip())
            
            if relevant_sentences:
                answer = "Based on your documents: " + " ".join(relevant_sentences[:2])
                return answer[:500] + "..." if len(answer) > 500 else answer
            else:
                return f"I found information related to '{question}' in your documents, but the AI service is currently unavailable. Please try again later or check your internet connection."
                
        except Exception:
            return "The AI service is currently unavailable. Please check your internet connection and try again later."
    
    def _generate_simple_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate simple hash-based embeddings (placeholder for proper embeddings)"""
        embeddings = []
        
        for text in texts:
            # Create a simple embedding based on text characteristics
            text_lower = text.lower()
            
            # Use various text features to create embedding
            embedding = np.zeros(self.embedding_dim)
            
            # Character frequency features
            for i, char in enumerate("abcdefghijklmnopqrstuvwxyz"):
                if i < self.embedding_dim:
                    embedding[i] = text_lower.count(char) / max(len(text), 1)
            
            # Word length features
            words = text_lower.split()
            if len(words) > 0:
                avg_word_len = sum(len(word) for word in words) / len(words)
                if len(embedding) > 26:
                    embedding[26] = avg_word_len / 10.0  # Normalize
                
                # Number of words
                if len(embedding) > 27:
                    embedding[27] = min(len(words) / 100.0, 1.0)  # Normalize
            
            # Hash-based features for remaining dimensions
            text_hash = hashlib.md5(text.encode()).hexdigest()
            for i in range(28, min(self.embedding_dim, 28 + 32)):
                if i - 28 < len(text_hash):
                    embedding[i] = int(text_hash[i - 28], 16) / 15.0
            
            embeddings.append(embedding)
        
        return np.array(embeddings, dtype='float32')
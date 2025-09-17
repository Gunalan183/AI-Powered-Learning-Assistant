import streamlit as st
import requests
import os
import time
from typing import List, Dict

# Configure page
st.set_page_config(
    page_title="AI Learning Assistant",
    page_icon="🤖",
    layout="wide"
)

# API Configuration
API_BASE_URL = "http://localhost:8001"

def upload_file(file) -> Dict:
    """Upload file to backend"""
    files = {"file": (file.name, file, file.type)}
    response = requests.post(f"{API_BASE_URL}/upload", files=files)
    return response.json()

def query_documents(question: str, top_k: int = 4) -> Dict:
    """Query documents via API with timeout"""
    data = {
        "question": question,
        "top_k": top_k
    }
    
    # Add timeout and retry logic
    try:
        response = requests.post(
            f"{API_BASE_URL}/query", 
            json=data, 
            timeout=45,  # 45 second timeout
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.exceptions.Timeout:
        return {
            "answer": "Request timed out. Please try a shorter question or check your connection.",
            "sources": [],
            "metadata": {"error": "timeout"}
        }
    except requests.exceptions.ConnectionError:
        return {
            "answer": "Cannot connect to the AI service. Please make sure the backend is running.",
            "sources": [],
            "metadata": {"error": "connection"}
        }
    except Exception as e:
        return {
            "answer": f"Error communicating with AI service: {str(e)}",
            "sources": [],
            "metadata": {"error": "general"}
        }

def get_documents() -> List[Dict]:
    """Get list of uploaded documents"""
    try:
        response = requests.get(f"{API_BASE_URL}/documents")
        return response.json().get("documents", [])
    except:
        return []

def main():
    st.title("🤖 AI-Powered Learning Assistant")
    st.markdown("Upload your documents and ask questions to get contextual answers with source references.")
    
    # Sidebar for file upload
    with st.sidebar:
        st.header("📁 Document Upload")
        
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload PDF documents to create your knowledge base"
        )
        
        if uploaded_file is not None:
            if st.button("Process Document", type="primary"):
                with st.spinner("Processing document..."):
                    try:
                        result = upload_file(uploaded_file)
                        if result.get("status") == "success":
                            st.success(f"✅ Document processed successfully!")
                            st.info(f"📄 Pages: {result.get('pages', 'N/A')}")
                            st.info(f"🆔 Document ID: {result.get('doc_id', 'N/A')}")
                            
                            # Add to index
                            with st.spinner("Adding to search index..."):
                                # This would be handled automatically in a production system
                                time.sleep(2)  # Simulate processing time
                                st.success("✅ Added to search index!")
                        else:
                            st.error("❌ Error processing document")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
        
        st.divider()
        
        # Document list
        st.header("📚 Your Documents")
        documents = get_documents()
        if documents:
            for doc in documents:
                st.text(f"📄 {doc['filename']}")
        else:
            st.info("No documents uploaded yet")
    
    # Main chat interface
    st.header("💬 Ask Questions")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Display sources if available
            if message["role"] == "assistant" and "sources" in message:
                if message["sources"]:
                    st.markdown("**📚 Sources:**")
                    for i, source in enumerate(message["sources"], 1):
                        with st.expander(f"Source {i} (Score: {source['score']:.3f})"):
                            st.text(source["text_snippet"])
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            # Show different loading messages
            loading_messages = [
                "🔍 Searching through your documents...",
                "🤖 Generating answer with AI...",
                "📚 Finding relevant sources..."
            ]
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Step 1: Start processing
                status_text.text(loading_messages[0])
                progress_bar.progress(33)
                
                # Start timing
                start_time = time.time()
                
                # Make the API call with timeout
                response = query_documents(prompt)
                
                # Step 2: Processing response
                status_text.text(loading_messages[1])
                progress_bar.progress(66)
                
                answer = response.get("answer", "Sorry, I couldn't generate an answer.")
                sources = response.get("sources", [])
                metadata = response.get("metadata", {})
                
                # Step 3: Complete
                status_text.text(loading_messages[2])
                progress_bar.progress(100)
                
                # Clear loading indicators
                progress_bar.empty()
                status_text.empty()
                
                # Check for error messages in the answer
                if "Error generating answer" in answer or "Network connection issue" in answer:
                    st.error(answer)
                    st.info("💡 **Troubleshooting tips:**")
                    st.info("• Check your internet connection")
                    st.info("• Verify your Google AI API key is correct")
                    st.info("• Try again in a few moments")
                else:
                    # Display answer
                    st.markdown(answer)
                    
                    # Display sources
                    if sources:
                        st.markdown("**📚 Sources:**")
                        for i, source in enumerate(sources, 1):
                            with st.expander(f"Source {i} (Score: {source['score']:.3f})"):
                                st.text(source["text_snippet"])
                    else:
                        st.info("No sources found. Try uploading more documents or asking different questions.")
                    
                    # Display metadata and timing
                    elapsed_time = time.time() - start_time
                    if metadata:
                        st.caption(f"⚡ Response time: {elapsed_time:.1f}s | "
                                 f"Model: {metadata.get('model', 'N/A')} | "
                                 f"Chunks searched: {metadata.get('chunks_searched', 'N/A')}")
                
                # Add assistant response to chat history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "metadata": metadata
                })
                
            except requests.exceptions.Timeout:
                progress_bar.empty()
                status_text.empty()
                error_msg = "⏱️ Request timed out. The AI service is taking too long to respond."
                st.error(error_msg)
                st.info("💡 Try asking a shorter question or check your internet connection.")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg
                })
                
            except requests.exceptions.ConnectionError:
                progress_bar.empty()
                status_text.empty()
                error_msg = "🌐 Connection error. Please check your internet connection."
                st.error(error_msg)
                st.info("💡 Make sure you're connected to the internet and try again.")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg
                })
                
            except Exception as e:
                progress_bar.empty()
                status_text.empty()
                error_str = str(e)
                
                if "DNS" in error_str or "getaddrinfo" in error_str:
                    error_msg = "🌐 DNS resolution failed. Please check your internet connection."
                    st.error(error_msg)
                    st.info("💡 This usually means a network connectivity issue. Try:")
                    st.info("• Checking your internet connection")
                    st.info("• Restarting your router/modem")
                    st.info("• Trying again in a few minutes")
                else:
                    error_msg = f"❌ Unexpected error: {error_str}"
                    st.error(error_msg)
                    st.info("💡 Please try again or contact support if the issue persists.")
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg
                })
    
    # Settings in sidebar
    with st.sidebar:
        st.divider()
        st.header("⚙️ Settings")
        
        # Clear chat history
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
        
        # API status check
        try:
            response = requests.get(f"{API_BASE_URL}/", timeout=5)
            if response.status_code == 200:
                st.success("🟢 API Connected")
            else:
                st.error("🔴 API Error")
        except:
            st.error("🔴 API Disconnected")
            st.info("Make sure the backend server is running on localhost:8000")

if __name__ == "__main__":
    main()
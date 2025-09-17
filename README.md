# AI-Powered Learning Assistant

An AI-based learning assistant where students can upload notes or PDFs and ask contextual questions. The assistant generates accurate answers with source references using RAG (Retrieval-Augmented Generation).

## 🎯 Features

- **Document Upload**: Upload PDF files through a user-friendly interface
- **Text Processing**: Extract and chunk text from PDFs for efficient search
- **Vector Search**: FAISS-powered similarity search for relevant content retrieval
- **RAG Pipeline**: LlamaIndex orchestration with Google Gemini API
- **Source References**: Each answer includes citations and source snippets
- **Chat Interface**: Streamlit-based conversational UI
- **Real-time Processing**: Fast document indexing and query responses

## 🛠 Tech Stack

- **Frontend**: Streamlit
- **Backend**: FastAPI
- **Document Processing**: PyPDF2, pdfplumber
- **Embeddings**: SentenceTransformers (all-MiniLM-L6-v2)
- **Vector Store**: FAISS
- **RAG Orchestration**: LlamaIndex
- **LLM**: Google Gemini API
- **Database**: Supabase (planned)

## 🚀 Quick Start

### Prerequisites

1. Python 3.8+
2. Google Gemini API key

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd ai-learning-assistant
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. Create necessary directories:
```bash
mkdir uploads vector_store
```

### Running the Application

1. Start the backend server:
```bash
cd backend
python main.py
```

2. In a new terminal, start the frontend:
```bash
cd frontend
streamlit run streamlit_app.py
```

3. Open your browser and go to `http://localhost:8501`

## 📁 Project Structure

```
ai-learning-assistant/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── document_processor.py # PDF processing and chunking
│   └── rag_pipeline.py      # RAG implementation with FAISS
├── frontend/
│   └── streamlit_app.py     # Streamlit UI
├── uploads/                 # Uploaded documents
├── vector_store/           # FAISS index and metadata
├── requirements.txt        # Python dependencies
├── config.py              # Configuration settings
├── .env.example          # Environment variables template
└── README.md
```

## 🔧 Configuration

Edit the `.env` file with your settings:

- `GOOGLE_API_KEY`: Your Google Gemini API key
- `SUPABASE_URL`: Supabase project URL (optional)
- `SUPABASE_KEY`: Supabase anon key (optional)
- `UPLOAD_DIR`: Directory for uploaded files
- `VECTOR_STORE_DIR`: Directory for FAISS index

## 📖 Usage

1. **Upload Documents**: Use the sidebar to upload PDF files
2. **Process Documents**: Click "Process Document" to extract text and create embeddings
3. **Ask Questions**: Type questions in the chat interface
4. **View Sources**: Expand source references to see relevant document snippets
5. **Chat History**: Previous conversations are maintained during the session

## 🔮 Next Steps

- [ ] Integrate Supabase for user authentication and data persistence
- [ ] Add support for more document formats (DOCX, TXT, PPTX)
- [ ] Implement document viewer with highlighting
- [ ] Add user session management
- [ ] Deploy to cloud platforms
- [ ] Add advanced RAG techniques (re-ranking, query expansion)
- [ ] Implement streaming responses

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License.
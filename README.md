# 🧠 Personal Knowledge RAG System

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.31.0-FF6B6B.svg)](https://streamlit.io)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.4.22-4CAF50.svg)](https://www.trychroma.com/)
[![OpenAI](https://img.shields.io/badge/OpenAI-1.12.0-00A67E.svg)](https://openai.com)

A powerful **Retrieval-Augmented Generation (RAG)** system that transforms your documents into an intelligent, conversational knowledge base. Built with Python, featuring advanced source citations, conversation memory, and support for multiple file formats.

## ✨ Features

- 📄 **Multi-Format Document Support**: Text files, PDFs, and more
- 🔍 **Intelligent Search**: Vector-based similarity search with relevance scoring
- 💬 **Conversation Memory**: Persistent chat history with context awareness
- 🎯 **Smart Citations**: Inline source references with highlighted excerpts
- 🌐 **Web Interface**: Beautiful Streamlit UI with real-time interactions
- 📊 **Analytics Dashboard**: Track your knowledge base growth and usage
- 🔧 **Extensible Architecture**: Modular design for easy customization

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd py_rag_learning
   ```

2. **Set up virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key:
   # OPENAI_API_KEY=your-api-key-here
   ```

5. **Run the application**
   ```bash
   streamlit run interface.py
   ```

6. **Open your browser** to `http://localhost:8501`

## 🎯 Core Capabilities

### Document Ingestion
- **Text Files**: `.txt`, `.md`, `.py`, `.js`, `.html`, `.css`, `.json`
- **PDF Documents**: Full text extraction with metadata preservation
- **Smart Chunking**: Configurable text splitting with overlap for context
- **Metadata Tracking**: File source, timestamps, and custom annotations

### Intelligent Search
- **Vector Embeddings**: OpenAI's `text-embedding-3-small` model
- **Similarity Matching**: ChromaDB-powered vector search
- **Relevance Scoring**: Color-coded results (🟢 High, 🟡 Medium, 🔴 Low)
- **Query Highlighting**: Bold highlighting of search terms in results

### Conversation System
- **Persistent Memory**: JSON-based conversation storage
- **Context Awareness**: References previous messages for coherent responses
- **Auto-Titling**: Conversations named from first user question
- **Session Management**: Switch between multiple conversation threads

### Source Citations
- **Inline References**: `[1]`, `[2]` citations in AI responses
- **Full Source Display**: Complete document chunks with metadata
- **Copy Functionality**: Easy extraction of source material
- **Citation Tracking**: Persistent source links across conversations

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Documents     │    │   ChromaDB      │    │  OpenAI API     │
│  (Text/PDF)     │───▶│  Vector Store   │◀──▶│  Embeddings     │
└─────────────────┘    └─────────────────┘    │  & Chat         │
                                              └─────────────────┘
         │                        │                      │
         ▼                        ▼                      ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Ingestion     │    │   Search        │    │  Conversation   │
│    Module       │    │   Module        │    │    Memory       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                        │                      │
         └────────────────────────┼──────────────────────┘
                                  ▼
                      ┌─────────────────┐
                      │   Streamlit     │
                      │   Interface     │
                      └─────────────────┘
```

### Core Components

- **`ingestion.py`**: Document processing and vector storage
- **`search.py`**: RAG retrieval and response generation
- **`conversation_memory.py`**: Persistent conversation management
- **`interface.py`**: Streamlit web application

## 📖 Usage Examples

### Document Ingestion
```python
from ingestion import DocumentIngestion

# Initialize ingestion system
ingestion = DocumentIngestion()

# Ingest a PDF file
chunks = ingestion.ingest_file("path/to/document.pdf")
print(f"Processed {chunks} chunks")

# Ingest text with metadata
chunks = ingestion.ingest_text(
    text="Your content here",
    source="manual_input",
    metadata={"category": "notes", "date": "2024-01-01"}
)
```

### Search and Query
```python
from search import RAGSearch

# Initialize search system
search = RAGSearch()

# Perform RAG query with conversation context
result = search.rag_query(
    query="What is Python used for?",
    n_results=5,
    include_sources=True
)

print(result['answer'])  # AI response with citations
print(result['sources'])  # Source documents used
```

### Conversation Management
```python
from conversation_memory import ConversationMemory

# Initialize conversation system
memory = ConversationMemory()

# Create new conversation
conv = memory.create_conversation("Python Discussion")
conv.add_message("user", "What is Python?")
conv.add_message("assistant", "Python is a programming language...")

# Save conversation
memory.save_conversation(conv)
```

## 🛠️ Configuration

### Environment Variables
```bash
# Required
OPENAI_API_KEY=your-openai-api-key

# Optional
EMBEDDING_MODEL=text-embedding-3-small
CHAT_MODEL=gpt-3.5-turbo
CHROMA_DB_PATH=./chroma_db
```

### System Constants
```python
CHUNK_SIZE = 1000          # Characters per chunk
CHUNK_OVERLAP = 200        # Overlap between chunks
MAX_RESULTS = 5           # Default search results
TEMPERATURE = 0.7         # AI response randomness
```

## 🗺️ Development Roadmap

### Phase 1: Enhanced File Support 🚀
- [ ] **Microsoft Word** documents (.docx)
- [ ] **CSV files** with structured data handling
- [ ] **Web page scraping** from URLs
- [ ] **Advanced chunking** by paragraphs and sections
- [ ] **Image text extraction** (OCR capabilities)

### Phase 2: Production Architecture 🏗️
- [ ] **React/TypeScript Frontend**
  - Real-time chat interface
  - Document upload with progress tracking
  - Advanced results visualization
  - User authentication system
- [ ] **FastAPI Backend**
  - RESTful API endpoints
  - WebSocket for real-time updates
  - User management and permissions
  - Scalable deployment architecture

### Phase 3: Mobile Application 📱
- [ ] **Cross-platform mobile app**
  - 📱 Document upload via camera + file picker
  - 💬 Native chat interface
  - 🔍 Advanced search capabilities
  - 📚 Offline reading mode
  - 🔔 Push notifications for processing updates

## 🧪 Testing

### Run Individual Modules
```bash
# Test document ingestion
python ingestion.py

# Test search functionality
python search.py

# Test conversation memory
python conversation_memory.py

# Generate sample PDF
python create_sample_pdf.py
```

### Test the Full System
1. Start the application: `streamlit run interface.py`
2. Upload a document in the "Ingest" tab
3. Ask questions in the "Search" tab
4. Verify conversation persistence

## 🐛 Troubleshooting

### Common Issues

**OpenAI API Error**
```bash
# Ensure API key is set correctly
echo $OPENAI_API_KEY
```

**httpx Compatibility**
```bash
# Install specific version for OpenAI compatibility
pip install httpx==0.24.1
```

**ChromaDB Settings Error**
```python
# Use simple initialization (Settings deprecated)
client = chromadb.PersistentClient(path="./chroma_db")
```

**PDF Processing Issues**
```bash
# Ensure correct PyPDF2 version
pip install PyPDF2==3.0.1
```

## 📁 Project Structure

```
py_rag_learning/
├── 📄 README.md              # This file
├── 📄 requirements.txt       # Python dependencies
├── 📄 .env.example          # Environment template
├── 📄 CLAUDE.md             # Development guidelines
├── 🐍 interface.py          # Streamlit web interface
├── 🐍 ingestion.py          # Document processing
├── 🐍 search.py             # RAG search & retrieval
├── 🐍 conversation_memory.py # Chat persistence
├── 🐍 create_sample_pdf.py  # Test document generator
├── 📄 sample_knowledge.txt   # Example content
├── 📁 chroma_db/            # Vector database
├── 📁 conversations/        # Chat history (JSON)
└── 📁 venv/                 # Virtual environment
```

## 🤝 Contributing

We welcome contributions! Please see our [contribution guidelines](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📋 Tech Stack

- **Backend**: Python 3.9+
- **Vector Database**: ChromaDB 0.4.22
- **AI/ML**: OpenAI GPT-3.5/4, text-embedding-3-small
- **Web Framework**: Streamlit 1.31.0
- **Document Processing**: PyPDF2 3.0.1
- **Storage**: JSON files, SQLite (ChromaDB)
- **Environment**: python-dotenv, httpx

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [OpenAI](https://openai.com) for powerful language models
- [ChromaDB](https://www.trychroma.com/) for vector storage
- [Streamlit](https://streamlit.io) for rapid UI development
- [LangChain](https://langchain.com) for RAG patterns and inspiration

## 🔗 Links

- [Documentation](docs/)
- [API Reference](docs/api.md)
- [Deployment Guide](docs/deployment.md)
- [Issue Tracker](https://github.com/your-username/py_rag_learning/issues)

---

<div align="center">
  <p>Built with ❤️ for the AI community</p>
  <p>⭐ Star this repo if you find it useful!</p>
</div>
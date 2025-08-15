# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Personal Knowledge RAG (Retrieval-Augmented Generation) System built with Python. It combines document ingestion, vector search, and AI-powered responses with conversation memory.

## Setup and Installation

1. **Create and activate virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   
   **Important**: Use `httpx==0.24.1` to avoid compatibility issues with OpenAI library.

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

## Running the Application

**Main interface (Streamlit)**:
```bash
streamlit run interface.py
```

**Test individual modules**:
```bash
python ingestion.py  # Test document ingestion
python search.py     # Test search functionality
python conversation_memory.py  # Test conversation storage
```

**Generate sample PDF for testing**:
```bash
pip install reportlab  # If you want proper PDF generation
python create_sample_pdf.py
```

## Architecture

### Core Modules

1. **ingestion.py** - Document processing and vector storage
   - `DocumentIngestion` class handles text/PDF ingestion
   - Uses ChromaDB for vector storage
   - Chunks documents with configurable overlap
   - PDF support via PyPDF2

2. **search.py** - RAG retrieval and response generation
   - `RAGSearch` class performs similarity search
   - Integrates conversation history for context-aware responses
   - Uses OpenAI embeddings and chat completions

3. **conversation_memory.py** - Persistent conversation storage
   - File-based JSON storage in `./conversations/`
   - `Conversation` and `Message` dataclasses
   - Auto-generates titles from first user message

4. **interface.py** - Streamlit web UI
   - Tabbed interface: Ingestion, Search, Analytics, Learn
   - Sidebar conversation management
   - Session state for current conversation

### Data Flow

1. **Document Ingestion**: Text/PDF → Chunking → Embeddings → ChromaDB
2. **Query Processing**: Question → Vector Search → Context Creation → LLM Response
3. **Conversation Memory**: Messages → JSON Files → Context for Future Queries

### Storage Locations

- **Vector Database**: `./chroma_db/`
- **Conversations**: `./conversations/` (JSON files)
- **Temporary Files**: Created and cleaned up during file uploads

## Key Configuration

### Constants (in modules)
- `CHUNK_SIZE = 1000` - Characters per chunk
- `CHUNK_OVERLAP = 200` - Overlap between chunks
- `COLLECTION_NAME = "personal_knowledge"` - ChromaDB collection
- `EMBEDDING_MODEL = "text-embedding-3-small"` - OpenAI embedding model
- `CHAT_MODEL = "gpt-3.5-turbo"` - Can be upgraded to gpt-4
- `MAX_RESULTS = 5` - Default number of search results

### ChromaDB Initialization
- Use `chromadb.PersistentClient(path=persist_directory)` without Settings
- No proxies parameter (removed in newer versions)

## Common Issues and Solutions

### httpx/OpenAI Compatibility
If you get `TypeError: __init__() got an unexpected keyword argument 'proxies'`:
```bash
pip install httpx==0.24.1
```

### ChromaDB Settings Error
Don't use `from chromadb.config import Settings` - it's deprecated.
Use simple initialization: `chromadb.PersistentClient(path=...)`

### PDF Processing
Ensure PyPDF2 is installed (not pypdf):
```bash
pip install PyPDF2==3.0.1
```

## Testing Approach

The codebase includes extensive inline documentation and print statements for debugging. Each module can be run standalone for testing:

- Run modules directly to test basic functionality
- Use the Streamlit interface for integration testing
- Check `./conversations/` for persistent storage verification
- Monitor console output for detailed operation logs

## Conversation Memory Features

- Conversations persist as JSON files
- Each conversation has a unique UUID
- Auto-titling from first user message
- Context window of last 5 messages for responses
- Sidebar UI for conversation management
- Delete individual or all conversations

## Development Notes

- All modules include detailed Python learning comments
- Type hints used throughout for clarity
- Dataclasses used for structured data (Message, Conversation)
- Context managers for file operations
- Session state management in Streamlit UI
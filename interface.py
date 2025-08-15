#!/usr/bin/env python3
"""
Streamlit Web Interface for RAG System
=======================================
This module provides a user-friendly web interface for the RAG system.

Python Concepts Covered:
- Streamlit components and layout
- Session state management
- File upload handling  
- Caching and performance optimization
- Error handling with user feedback
- Tabs and columns for UI organization
"""

# Standard library imports
import os
import sys
from pathlib import Path
from datetime import datetime
import time  # For showing processing time
import json  # For exporting/importing data

# Third-party imports
import streamlit as st
from dotenv import load_dotenv

# Import our custom modules
# This shows how to import from local modules
from ingestion import DocumentIngestion
from search import RAGSearch
from conversation_memory import ConversationMemory, Conversation

# Load environment variables
load_dotenv()

# Page configuration - must be first Streamlit command
st.set_page_config(
    page_title="Personal Knowledge RAG System",
    page_icon="🧠",
    layout="wide",  # Use the full width of the screen
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
# Python multiline strings preserve formatting
st.markdown("""
<style>
    /* Custom CSS for better appearance */
    .stAlert {
        margin-top: 1rem;
    }
    .source-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    h1 {
        color: #1f77b4;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_systems():
    """
    Initialize ingestion, search, and conversation memory systems with caching.
    
    Python Concepts:
    - @st.cache_resource decorator caches expensive operations
    - Function returns multiple values as tuple
    - Try/except for error handling
    
    Returns:
        Tuple of (ingestion_system, search_system, memory_system) or (None, None, None) on error
    """
    try:
        print("🚀 Initializing systems...")
        ingestion = DocumentIngestion()
        search = RAGSearch()
        memory = ConversationMemory()
        return ingestion, search, memory
    except Exception as e:
        st.error(f"Failed to initialize systems: {str(e)}")
        return None, None, None


def display_source(source: dict, index: int, query: str = ""):
    """
    Display a source document with enhanced formatting and highlighting.
    
    Python Concepts:
    - Function parameters with type hints
    - Dictionary access with get() for safety
    - F-strings for formatting
    - Color-coded UI elements
    - Content highlighting
    
    Args:
        source: Source dictionary with content and metadata
        index: Display index number
        query: Original query for highlighting (optional)
    """
    # Get context info if available (from enhanced sources)
    context_info = source.get('context_info', {})
    relevance_score = source.get('relevance_score', 0)
    citation = source.get('citation', f"[{index}] {source['metadata'].get('source', 'Unknown')}")
    
    # Color-code based on relevance
    if relevance_score >= 0.8:
        score_color = "🟢"  # Green for high relevance
    elif relevance_score >= 0.6:
        score_color = "🟡"  # Yellow for medium relevance
    else:
        score_color = "🔴"  # Red for low relevance
    
    # Create expandable section with relevance indicator
    with st.expander(f"{score_color} {citation} ({relevance_score:.1%} relevance)"):
        # Header with key info
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Relevance", f"{relevance_score:.1%}")
        
        with col2:
            if context_info:
                chunk_info = f"{context_info.get('chunk_index', 'N/A')}/{context_info.get('total_chunks', 'N/A')}"
                st.metric("Chunk", chunk_info)
            else:
                st.metric("Chunk", source['metadata'].get('chunk_index', 'N/A'))
        
        with col3:
            file_type = context_info.get('file_type', source['metadata'].get('file_type', 'Unknown'))
            if context_info.get('is_pdf', False):
                st.metric("Type", f"📄 {file_type}")
            else:
                st.metric("Type", f"📝 {file_type}")
        
        # Source information
        if context_info:
            st.caption(f"**File:** {context_info.get('filename', 'N/A')}")
            st.caption(f"**Length:** {context_info.get('document_length', len(source.get('content', '')))} characters")
        
        # Display content with highlighting
        if 'highlighted_content' in source and source['highlighted_content']:
            st.subheader("📋 Content (with query highlights)")
            # Use markdown to render highlighted content
            st.markdown(source['highlighted_content'])
        else:
            st.subheader("📋 Content")
            # Fallback to regular text
            content = source.get('content', 'No content available')
            st.text(content)
        
        # Copy button for content
        if st.button(f"📋 Copy Source {index}", key=f"copy_source_{index}"):
            st.code(source.get('content', ''), language=None)
            st.success("Content displayed above for copying!")
        
        # Divider
        st.divider()
        
        # Additional metadata in collapsed section
        with st.expander("🔍 View Metadata"):
            metadata = source.get('metadata', {})
            for key, value in metadata.items():
                st.write(f"**{key.replace('_', ' ').title()}:** {value}")


def main():
    """
    Main application function using Streamlit.
    
    Python Concepts:
    - Session state for maintaining data across reruns
    - Context managers (with statements) for UI components
    - Event handling with button callbacks
    - File I/O with uploaded files
    """
    
    # Application header
    st.title("🧠 Personal Knowledge RAG System")
    st.markdown("*A learning project for understanding Python and RAG concepts*")
    
    # Initialize systems
    ingestion_system, search_system, memory_system = initialize_systems()
    
    if not ingestion_system or not search_system or not memory_system:
        st.error("⚠️ System initialization failed. Please check your .env file for OPENAI_API_KEY")
        st.stop()  # Stop execution if systems aren't ready
    
    # Initialize session state for current conversation
    if 'current_conversation' not in st.session_state:
        st.session_state.current_conversation = None
    if 'conversation_list' not in st.session_state:
        st.session_state.conversation_list = memory_system.list_conversations()
    
    # Sidebar for configuration and information
    with st.sidebar:
        st.header("💬 Conversations")
        
        # New conversation button
        if st.button("➕ New Conversation", use_container_width=True):
            conv = memory_system.create_conversation()
            st.session_state.current_conversation = conv
            st.session_state.conversation_list = memory_system.list_conversations()
            st.rerun()
        
        # List existing conversations
        st.subheader("Recent Conversations")
        conversations = memory_system.list_conversations()
        
        if conversations:
            for conv_info in conversations[:10]:  # Show last 10
                # Create a button for each conversation
                conv_title = conv_info['title'][:30] + ("..." if len(conv_info['title']) > 30 else "")
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    if st.button(f"📝 {conv_title}", key=f"conv_{conv_info['id']}", use_container_width=True):
                        # Load this conversation
                        conv = memory_system.load_conversation(conv_info['id'])
                        st.session_state.current_conversation = conv
                        st.rerun()
                
                with col2:
                    if st.button("🗑️", key=f"del_{conv_info['id']}"): 
                        memory_system.delete_conversation(conv_info['id'])
                        if st.session_state.current_conversation and st.session_state.current_conversation.id == conv_info['id']:
                            st.session_state.current_conversation = None
                        st.session_state.conversation_list = memory_system.list_conversations()
                        st.rerun()
                
                # Show metadata
                st.caption(f"💬 {conv_info['message_count']} messages")
                st.caption(f"🕐 {conv_info['updated_at'][:10]}")
                st.divider()
        else:
            st.info("No conversations yet. Start a new one!")
        
        # Clear all conversations button
        if st.button("🗑️ Clear All Conversations", use_container_width=True):
            memory_system.clear_all_conversations()
            st.session_state.current_conversation = None
            st.session_state.conversation_list = []
            st.rerun()
        
        st.divider()
        
        st.header("⚙️ Configuration")
        
        # Display system status
        st.success("✅ Systems Ready")
        
        # Show collection statistics
        try:
            stats = ingestion_system.get_collection_stats()
            st.metric("Documents in Database", stats['total_documents'])
            st.caption(f"Using: {stats['embedding_model']}")
        except:
            st.warning("No documents in database yet")
        
        # Settings section
        st.subheader("🔧 Settings")
        
        # Number of results to retrieve - slider returns an integer
        n_results = st.slider(
            "Number of results to retrieve",
            min_value=1,
            max_value=10,
            value=5,
            help="More results provide more context but may be less focused"
        )
        
        # Temperature for response generation
        temperature = st.slider(
            "Response Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="Higher values make responses more creative, lower more focused"
        )
        
        # Show sources toggle
        show_sources = st.checkbox(
            "Show source documents",
            value=True,
            help="Display the documents used to generate the response"
        )
        
        # Python learning tip
        st.subheader("💡 Python Learning Tip")
        tips = [
            "Streamlit apps rerun from top to bottom on each interaction",
            "Session state persists data between reruns",
            "@st.cache decorators prevent expensive recomputation",
            "Columns and expanders help organize UI layout",
            "File uploaders return BytesIO objects that act like files"
        ]
        # Use session state to track tip index
        if 'tip_index' not in st.session_state:
            st.session_state.tip_index = 0
        
        st.info(tips[st.session_state.tip_index % len(tips)])
        if st.button("Next Tip"):
            st.session_state.tip_index += 1
    
    # Main content area with tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Ingest", "🔍 Search", "📊 Analytics", "📚 Learn"])
    
    # Tab 1: Document Ingestion
    with tab1:
        st.header("Document Ingestion")
        st.markdown("Add documents to your knowledge base")
        
        # Two columns for different input methods
        col1, col2 = st.columns(2)
        
        # Text input column
        with col1:
            st.subheader("📄 Text Input")
            
            # Text area for manual input
            text_input = st.text_area(
                "Enter text to ingest:",
                height=200,
                placeholder="Paste or type your text here..."
            )
            
            # Source name for the text
            source_name = st.text_input(
                "Source name:",
                placeholder="e.g., 'meeting_notes_2024'"
            )
            
            # Metadata as JSON (advanced feature)
            with st.expander("Advanced: Add Metadata (JSON)"):
                metadata_input = st.text_area(
                    "Metadata (JSON format):",
                    value='{"category": "general", "date": "2024"}',
                    height=100
                )
            
            # Ingest button with loading state
            if st.button("🚀 Ingest Text", type="primary", disabled=not text_input):
                with st.spinner("Processing text..."):
                    try:
                        # Parse metadata if provided
                        metadata = {}
                        if metadata_input:
                            metadata = json.loads(metadata_input)
                        
                        # Perform ingestion
                        start_time = time.time()
                        chunks = ingestion_system.ingest_text(
                            text=text_input,
                            source=source_name or "manual_input",
                            metadata=metadata
                        )
                        elapsed = time.time() - start_time
                        
                        st.success(f"✅ Successfully ingested {chunks} chunks in {elapsed:.2f}s")
                        st.balloons()  # Fun celebration animation
                        
                        # Clear the form
                        st.rerun()
                        
                    except json.JSONDecodeError:
                        st.error("❌ Invalid JSON in metadata field")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
        
        # File upload column
        with col2:
            st.subheader("📁 File Upload")
            
            # File uploader component - now includes PDF support
            uploaded_file = st.file_uploader(
                "Choose a text or PDF file",
                type=['txt', 'md', 'py', 'js', 'html', 'css', 'json', 'pdf'],
                help="Upload a text file or PDF to add to your knowledge base"
            )
            
            if uploaded_file:
                # Display file information
                st.write(f"**File:** {uploaded_file.name}")
                st.write(f"**Size:** {uploaded_file.size:,} bytes")
                st.write(f"**Type:** {uploaded_file.type}")
                
                # Preview file content (only for text files)
                if uploaded_file.type != "application/pdf":
                    with st.expander("Preview file content"):
                        try:
                            content = uploaded_file.read().decode('utf-8')
                            st.text(content[:1000] + "..." if len(content) > 1000 else content)
                            uploaded_file.seek(0)  # Reset file pointer
                        except:
                            st.warning("Cannot preview this file type")
                            uploaded_file.seek(0)
                else:
                    st.info("📄 PDF file detected - preview not available")
                
                # Ingest file button
                if st.button("📥 Ingest File", type="primary"):
                    with st.spinner("Processing file..."):
                        try:
                            # Save uploaded file temporarily
                            temp_path = Path(f"temp_{uploaded_file.name}")
                            uploaded_file.seek(0)  # Reset file pointer before reading
                            temp_path.write_bytes(uploaded_file.read())
                            
                            # Ingest the file
                            start_time = time.time()
                            chunks = ingestion_system.ingest_file(str(temp_path))
                            elapsed = time.time() - start_time
                            
                            # Clean up temp file
                            temp_path.unlink()
                            
                            st.success(f"✅ Successfully ingested {chunks} chunks in {elapsed:.2f}s")
                            st.balloons()
                            
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
                            # Clean up temp file if it exists
                            if temp_path.exists():
                                temp_path.unlink()
    
    # Tab 2: Search Interface
    with tab2:
        st.header("Search Knowledge Base")
        
        # Show current conversation info
        if st.session_state.current_conversation:
            st.info(f"💬 Conversation: {st.session_state.current_conversation.title}")
        else:
            # Create a new conversation if none exists
            if st.button("Start New Conversation", type="primary"):
                conv = memory_system.create_conversation()
                st.session_state.current_conversation = conv
                st.rerun()
            st.warning("No active conversation. Start a new one to begin!")
            st.stop()
        
        # Query input with form to handle enter key
        with st.form(key='search_form'):
            query = st.text_input(
                "Ask a question:",
                placeholder="e.g., What is Python used for?"
            )
            search_button = st.form_submit_button("🔍 Search", type="primary", use_container_width=True)
        
        # Handle search
        if search_button and query:
            with st.spinner("Searching and generating response..."):
                try:
                    # Get conversation context (last 5 messages)
                    conv_history = None
                    if st.session_state.current_conversation.message_count > 0:
                        conv_history = st.session_state.current_conversation.get_context(max_messages=5)
                    
                    # Perform RAG query with conversation history
                    start_time = time.time()
                    result = search_system.rag_query(
                        query=query,
                        n_results=n_results,
                        include_sources=show_sources,
                        conversation_history=conv_history
                    )
                    elapsed = time.time() - start_time
                    
                    # Add to conversation memory
                    st.session_state.current_conversation.add_message("user", query)
                    
                    # Prepare metadata with full source information
                    assistant_metadata = {
                        "sources_count": len(result.get('sources', [])),
                        "elapsed": elapsed,
                        "sources": result.get('sources', []),  # Store full source data
                        "query": query  # Store original query for highlighting
                    }
                    
                    st.session_state.current_conversation.add_message(
                        "assistant", 
                        result['answer'],
                        metadata=assistant_metadata
                    )
                    
                    # Save conversation
                    memory_system.save_conversation(st.session_state.current_conversation)
                    
                    # Refresh conversation list
                    st.session_state.conversation_list = memory_system.list_conversations()
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        # Display conversation history
        if st.session_state.current_conversation and st.session_state.current_conversation.messages:
            st.subheader("Conversation History")
            
            # Display messages in chronological order (oldest first for natural reading)
            for msg in st.session_state.current_conversation.messages:
                if msg.role == "user":
                    with st.chat_message("user"):
                        st.write(msg.content)
                        st.caption(f"⏰ {msg.timestamp[:19]}")
                else:  # assistant
                    with st.chat_message("assistant"):
                        st.write(msg.content)
                        if msg.metadata:
                            col1, col2 = st.columns(2)
                            with col1:
                                st.caption(f"⏰ {msg.timestamp[:19]}")
                            with col2:
                                if 'sources_count' in msg.metadata:
                                    st.caption(f"📚 {msg.metadata['sources_count']} sources")
                                elif 'sources' in msg.metadata:
                                    st.caption(f"📚 {len(msg.metadata['sources'])} sources")
                                if 'elapsed' in msg.metadata:
                                    st.caption(f"⚡ {msg.metadata['elapsed']:.2f}s")
                        
                        # Show sources if they exist in message metadata
                        if show_sources and msg.metadata and 'sources' in msg.metadata and msg.metadata['sources']:
                            sources = msg.metadata['sources']
                            query_used = msg.metadata.get('query', '')
                            with st.expander(f"View Sources ({len(sources)})"):
                                for j, source in enumerate(sources, 1):
                                    display_source(source, j, query_used)
    
    # Tab 3: Analytics
    with tab3:
        st.header("Knowledge Base Analytics")
        
        try:
            # Get all sources
            sources = search_system.get_all_sources()
            
            # Display metrics in columns
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Sources", len(sources))
            
            with col2:
                stats = ingestion_system.get_collection_stats()
                st.metric("Total Chunks", stats['total_documents'])
            
            with col3:
                st.metric("Chunk Size", f"{stats['chunk_size']} chars")
            
            # List all sources
            st.subheader("📂 Available Sources")
            if sources:
                for source in sources:
                    st.write(f"• {source}")
            else:
                st.info("No sources ingested yet")
            
            # Export/Import functionality
            st.subheader("💾 Data Management")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📤 Export Chat History"):
                    if st.session_state.chat_history:
                        # Convert chat history to JSON
                        export_data = json.dumps(st.session_state.chat_history, indent=2)
                        st.download_button(
                            label="Download JSON",
                            data=export_data,
                            file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                    else:
                        st.info("No chat history to export")
            
            with col2:
                st.info("Database is automatically persisted to disk")
                
        except Exception as e:
            st.error(f"Error loading analytics: {str(e)}")
    
    # Tab 4: Learning Resources
    with tab4:
        st.header("📚 Python & RAG Learning Resources")
        
        st.markdown("""
        ### 🐍 Python Concepts in This Project
        
        This RAG system demonstrates many Python concepts:
        
        **Core Python Features:**
        - **Classes and OOP:** Used for organizing code into reusable components
        - **Type Hints:** Makes code more readable and helps IDEs provide better support
        - **Decorators:** Like `@dataclass` and `@st.cache_resource` for enhanced functionality
        - **Context Managers:** The `with` statement for resource management
        - **List Comprehensions:** Concise way to create and transform lists
        - **Exception Handling:** Try/except blocks for graceful error handling
        
        **Advanced Patterns:**
        - **Dataclasses:** Modern way to create classes with less boilerplate
        - **Generator Functions:** Memory-efficient iteration (shown in comments)
        - **F-strings:** Modern string formatting for readability
        - **Path handling:** Using pathlib for cross-platform file operations
        
        **Libraries Used:**
        - **Streamlit:** Rapid web app development with Python
        - **ChromaDB:** Vector database for similarity search
        - **OpenAI:** API integration for embeddings and chat
        - **python-dotenv:** Environment variable management
        
        ### 🎯 RAG System Concepts
        
        **What is RAG?**
        RAG (Retrieval-Augmented Generation) combines:
        1. **Retrieval:** Finding relevant documents using vector similarity
        2. **Augmentation:** Adding retrieved context to prompts
        3. **Generation:** Using LLMs to generate informed responses
        
        **Key Components:**
        - **Embeddings:** Converting text to numerical vectors
        - **Vector Database:** Storing and searching embeddings efficiently
        - **Chunking:** Breaking documents into manageable pieces
        - **Similarity Search:** Finding relevant chunks for queries
        
        ### 🚀 Next Steps
        
        To extend this project, consider:
        - Add PDF support using PyPDF2
        - Implement conversation memory
        - Add authentication for multi-user support
        - Create API endpoints with FastAPI
        - Add more sophisticated chunking strategies
        - Implement hybrid search (keyword + semantic)
        
        ### 📖 Recommended Learning Resources
        
        - [Python Official Tutorial](https://docs.python.org/3/tutorial/)
        - [Streamlit Documentation](https://docs.streamlit.io/)
        - [LangChain Conceptual Guide](https://python.langchain.com/docs/get_started/introduction)
        - [OpenAI Cookbook](https://cookbook.openai.com/)
        """)


# Python idiom: Entry point for script execution
if __name__ == "__main__":
    """
    Application entry point.
    
    Python Concepts:
    - if __name__ == "__main__" pattern ensures code only runs when script is executed directly
    - Not when imported as a module
    """
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        st.error("⚠️ Please set OPENAI_API_KEY in your .env file")
        st.code("""
# Create a .env file with:
OPENAI_API_KEY=your-api-key-here
        """)
        st.stop()
    
    # Run the main application
    main()
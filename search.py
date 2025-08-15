print("🔄 Loading search.py module...")
#!/usr/bin/env python3
"""
Search and Retrieval Module for RAG System
===========================================
This module handles searching the vector database and generating AI responses.

Python Concepts Covered:
- Dataclasses for structured data
- Generator functions and yield
- Async/await patterns (shown but not used for simplicity)
- String formatting and templates
- Advanced list operations
- Sorting with key functions
"""

# Standard library imports
import os
import re  # For text highlighting
from dataclasses import dataclass, field  # Modern way to create classes with less boilerplate
from typing import List, Dict, Optional, Any
from datetime import datetime  # For timestamps

# Third-party imports
import chromadb
import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration constants
COLLECTION_NAME = "personal_knowledge"
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-3.5-turbo"  # Can be upgraded to gpt-4
MAX_RESULTS = 5  # Maximum number of chunks to retrieve
TEMPERATURE = 0.7  # Controls randomness in AI responses (0=deterministic, 1=creative)


@dataclass
class SearchResult:
    """
    Dataclass for search results.
    
    Python Dataclass Concepts:
    - @dataclass decorator automatically generates __init__, __repr__, __eq__
    - field() allows default values and metadata
    - Type hints are used for all attributes
    - Frozen=True would make instances immutable
    """
    document: str
    metadata: Dict[str, Any]
    distance: float  # Similarity score (lower is better)
    relevance_score: float = field(init=False)  # Calculated after initialization
    
    def __post_init__(self):
        """
        Called after __init__ to perform additional setup.
        Converts distance to a 0-1 relevance score.
        """
        # Convert distance to relevance (0-1 scale, higher is better)
        # This is a simple linear transformation
        self.relevance_score = max(0, 1 - self.distance)
    
    def __str__(self) -> str:
        """
        String representation for printing.
        
        Python Concepts:
        - Magic methods (__str__, __repr__) customize object behavior
        - String formatting with alignment and truncation
        """
        preview = self.document[:100].replace('\n', ' ')
        return f"[Score: {self.relevance_score:.2f}] {preview}..."
    
    def get_citation(self, index: int) -> str:
        """
        Generate a formatted citation for this source.
        
        Args:
            index: The citation number (1-based)
            
        Returns:
            Formatted citation string
        """
        source_name = self.metadata.get('source', 'Unknown')
        chunk_idx = self.metadata.get('chunk_index', 'N/A')
        return f"[{index}] {source_name}, chunk {chunk_idx}"
    
    def highlight_query_terms(self, query: str, max_length: int = 500) -> str:
        """
        Highlight query terms in the document text.
        
        Python Concepts:
        - Regular expressions for text processing
        - String replacement with highlighting markers
        - Text truncation with context preservation
        
        Args:
            query: The search query to highlight
            max_length: Maximum length of highlighted text
            
        Returns:
            Document text with highlighted query terms
        """
        # Split query into individual terms
        query_terms = [term.strip().lower() for term in query.split() if len(term.strip()) > 2]
        
        highlighted_text = self.document
        
        # Highlight each query term (case-insensitive)
        for term in query_terms:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(term) + r'\b'
            highlighted_text = re.sub(
                pattern, 
                f"**{term.upper()}**", 
                highlighted_text, 
                flags=re.IGNORECASE
            )
        
        # Truncate if too long, preserving context around highlighted terms
        if len(highlighted_text) > max_length:
            # Find first highlighted term
            highlight_pos = highlighted_text.find('**')
            if highlight_pos != -1:
                # Center the text around the first highlight
                start = max(0, highlight_pos - max_length // 2)
                end = start + max_length
                highlighted_text = highlighted_text[start:end]
                
                # Add ellipsis if truncated
                if start > 0:
                    highlighted_text = "..." + highlighted_text
                if end < len(self.document):
                    highlighted_text = highlighted_text + "..."
        
        return highlighted_text
    
    def get_relevance_color(self) -> str:
        """
        Get color code based on relevance score for UI display.
        
        Returns:
            Color name for styling (green/yellow/red)
        """
        if self.relevance_score >= 0.8:
            return "green"
        elif self.relevance_score >= 0.6:
            return "orange"
        else:
            return "red"
    
    def get_full_context_info(self) -> Dict[str, Any]:
        """
        Get comprehensive context information for display.
        
        Returns:
            Dictionary with all context info for UI display
        """
        return {
            "source_name": self.metadata.get('source', 'Unknown'),
            "filename": self.metadata.get('filename', 'N/A'),
            "chunk_index": self.metadata.get('chunk_index', 'N/A'),
            "total_chunks": self.metadata.get('total_chunks', 'N/A'),
            "file_type": self.metadata.get('file_type', 'Unknown'),
            "is_pdf": self.metadata.get('is_pdf', False),
            "relevance_score": self.relevance_score,
            "relevance_color": self.get_relevance_color(),
            "document_length": len(self.document)
        }


class RAGSearch:
    """
    Class for performing RAG (Retrieval-Augmented Generation) searches.
    
    This combines vector search with LLM generation for intelligent responses.
    """
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize the search system.
        
        Args:
            persist_directory: Location of the ChromaDB database
        """
        print(f"🔍 Initializing RAG Search System...")
        
        # Initialize OpenAI
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("Please set OPENAI_API_KEY in your .env file")
        
        self.openai_client = openai.OpenAI(api_key=api_key)
        print("✅ OpenAI client ready")
        
        # Connect to existing ChromaDB
        try:
            # Using the latest ChromaDB API without deprecated Settings
            self.chroma_client = chromadb.PersistentClient(
                path=persist_directory
                )
            self.collection = self.chroma_client.get_collection(name=COLLECTION_NAME)
            print(f"✅ Connected to collection '{COLLECTION_NAME}'")
            print(f"   Documents in collection: {self.collection.count()}")
        except Exception:
            print(f"❌ Error: Could not find collection. Run ingestion.py first!")
            raise
    
    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for query text.
        
        Python Concepts:
        - Method reuse (same as in ingestion)
        - Error handling with try/except
        """
        try:
            response = self.openai_client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"❌ Error generating embedding: {e}")
            raise
    
    def search_similar(self, query: str, n_results: int = MAX_RESULTS) -> List[SearchResult]:
        """
        Search for similar documents using vector similarity.
        
        Python Concepts:
        - List comprehensions with complex objects
        - Zip function for parallel iteration
        - Sorting with lambda functions
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of SearchResult objects
        """
        print(f"\n🔎 Searching for: '{query}'")
        print(f"📊 Retrieving top {n_results} results...")
        
        # Generate embedding for the query
        query_embedding = self.get_embedding(query)
        
        # Search the collection
        # ChromaDB returns a dictionary with parallel lists
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        
        # Convert results to SearchResult objects
        # zip() combines parallel lists element by element
        search_results = []
        for doc, meta, dist in zip(
            results['documents'][0],  # Documents are nested in a list
            results['metadatas'][0],
            results['distances'][0]
        ):
            result = SearchResult(
                document=doc,
                metadata=meta,
                distance=dist
            )
            search_results.append(result)
            
        # Sort by relevance score (highest first)
        # Lambda function extracts the sort key from each object
        search_results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        print(f"✅ Found {len(search_results)} relevant chunks")
        for i, result in enumerate(search_results, 1):
            print(f"   {i}. Score: {result.relevance_score:.2f} | "
                  f"Source: {result.metadata.get('source', 'unknown')}")
        
        return search_results
    
    def create_context(self, search_results: List[SearchResult]) -> str:
        """
        Create context string from search results for LLM.
        
        Python Concepts:
        - String joining with separators
        - Enumerate with custom start value
        - String templates and formatting
        
        Args:
            search_results: List of search results
            
        Returns:
            Formatted context string
        """
        # Build context from search results
        context_parts = []
        
        for i, result in enumerate(search_results, 1):
            # Format each result with metadata
            source = result.metadata.get('source', 'unknown')
            chunk_info = f"Chunk {result.metadata.get('chunk_index', '?')}"
            
            # Use triple quotes for multi-line string formatting
            context_part = f"""
--- Document {i} (Source: {source}, {chunk_info}) ---
{result.document}
---
"""
            context_parts.append(context_part)
        
        # Join all parts with newlines
        return '\n'.join(context_parts)
    
    def generate_response(self, query: str, context: str, 
                         conversation_history: Optional[str] = None,
                         system_prompt: Optional[str] = None,
                         search_results: Optional[List[SearchResult]] = None) -> str:
        """
        Generate AI response using context, query, and conversation history.
        
        Python Concepts:
        - Optional parameters with None default
        - Multi-line strings with proper formatting
        - API response handling
        - Conditional prompt building
        - Post-processing for citation injection
        
        Args:
            query: User's question
            context: Retrieved context from vector DB
            conversation_history: Optional previous conversation context
            system_prompt: Optional custom system prompt
            search_results: Optional search results for citation mapping
            
        Returns:
            AI-generated response with inline citations
        """
        print(f"\n🤖 Generating AI response...")
        
        # Default system prompt if none provided
        if system_prompt is None:
            system_prompt = """You are a helpful AI assistant with access to a personal knowledge base.
Use the provided context to answer questions accurately. If the context doesn't contain 
relevant information, say so honestly.

IMPORTANT: When referencing information from the context, use inline citations with square brackets:
- Use [1] for the first document, [2] for the second document, etc.
- Place citations immediately after the relevant information
- Example: "Python is an interpreted language [1] that supports multiple paradigms [2]."

When conversation history is provided, maintain consistency with previous responses and 
reference earlier discussions when relevant."""
        
        # Build the user prompt with optional conversation history
        prompt_parts = []
        
        # Add conversation history if provided
        if conversation_history:
            prompt_parts.append(f"Previous conversation:\n{conversation_history}\n")
        
        # Add source mapping for citations
        source_mapping = ""
        if search_results:
            source_mapping = "\n\nSource References:\n"
            for i, result in enumerate(search_results, 1):
                source_name = result.metadata.get('source', 'Unknown')
                chunk_idx = result.metadata.get('chunk_index', 'N/A')
                source_mapping += f"[{i}] {source_name} (chunk {chunk_idx})\n"
        
        # Add the main query and context
        prompt_parts.append(f"""Current question: {query}

Context from knowledge base:
{context}{source_mapping}

Please provide a clear and concise answer using inline citations [1], [2], etc. when referencing specific sources.
If this relates to our previous discussion, feel free to reference it.""")
        
        user_prompt = "\n".join(prompt_parts)
        
        try:
            # Make API call to OpenAI
            response = self.openai_client.chat.completions.create(
                model=CHAT_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=TEMPERATURE,
                max_tokens=500
            )
            
            # Extract the response text
            answer = response.choices[0].message.content
            print("✅ Response generated successfully")
            return answer
            
        except Exception as e:
            print(f"❌ Error generating response: {e}")
            return f"Sorry, I encountered an error while generating a response: {str(e)}"
    
    def rag_query(self, query: str, n_results: int = MAX_RESULTS,
                  include_sources: bool = True,
                  conversation_history: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform a complete RAG query: search + generate with conversation context.
        
        Python Concepts:
        - Method composition (calling other methods)
        - Dictionary creation with conditional keys
        - Comprehensive return values
        - Optional parameters for extended functionality
        
        Args:
            query: User's question
            n_results: Number of documents to retrieve
            include_sources: Whether to include source documents in response
            conversation_history: Optional conversation history for context
            
        Returns:
            Dictionary with answer and metadata
        """
        print(f"\n{'='*50}")
        print(f"🚀 RAG Query: '{query}'")
        if conversation_history:
            print(f"💬 Using conversation history")
        print(f"{'='*50}")
        
        # Step 1: Search for relevant documents
        search_results = self.search_similar(query, n_results)
        
        if not search_results:
            return {
                "query": query,
                "answer": "No relevant documents found in the knowledge base.",
                "sources": [],
                "timestamp": datetime.now().isoformat()
            }
        
        # Step 2: Create context from search results
        context = self.create_context(search_results)
        
        # Step 3: Generate response with conversation history and citations
        answer = self.generate_response(query, context, conversation_history, None, search_results)
        
        # Step 4: Prepare response dictionary
        response = {
            "query": query,
            "answer": answer,
            "timestamp": datetime.now().isoformat(),  # ISO format timestamp
            "model": CHAT_MODEL,
            "num_sources": len(search_results)
        }
        
        # Conditionally add sources if requested
        if include_sources:
            # Extract source information using list comprehension
            response["sources"] = [
                {
                    "content": result.document,  # Full content for better citations
                    "highlighted_content": result.highlight_query_terms(query),
                    "metadata": result.metadata,
                    "relevance_score": result.relevance_score,
                    "citation": result.get_citation(i + 1),
                    "context_info": result.get_full_context_info()
                }
                for i, result in enumerate(search_results)
            ]
        
        return response
    
    def get_all_sources(self) -> List[str]:
        """
        Get a list of all unique sources in the collection.
        
        Python Concepts:
        - Set comprehension for unique values
        - Getting all data from collection
        - Type conversion (set to list)
        
        Returns:
            List of unique source names
        """
        # Get all documents with metadata
        all_docs = self.collection.get()
        
        # Extract unique sources using set comprehension
        # Sets automatically remove duplicates
        unique_sources = {
            meta.get('source', 'unknown') 
            for meta in all_docs['metadatas']
        }
        
        # Convert set to sorted list
        return sorted(list(unique_sources))


# Testing and example usage
if __name__ == "__main__":
    """
    Demonstration of the search functionality.
    
    Python Concepts:
    - Interactive testing
    - Pretty printing with formatting
    - Error handling in main execution
    """
    
    print("=" * 60)
    print("RAG System - Search and Retrieval Module")
    print("=" * 60)
    
    try:
        # Initialize search system
        search = RAGSearch()
        
        # Example queries to test
        test_queries = [
            "What is Python?",
            "Tell me about Python's features",
            "What programming paradigms does Python support?"
        ]
        
        print(f"\n📝 Running test queries...")
        
        for query in test_queries:
            # Perform RAG query
            result = search.rag_query(query, n_results=3)
            
            # Display results with formatting
            print(f"\n{'='*60}")
            print(f"❓ Query: {query}")
            print(f"{'='*60}")
            print(f"\n💡 Answer:\n{result['answer']}")
            print(f"\n📚 Used {result['num_sources']} sources")
            print(f"⏰ Timestamp: {result['timestamp']}")
            
            # Show source snippets if available
            if 'sources' in result:
                print(f"\n📖 Source excerpts:")
                for i, source in enumerate(result['sources'], 1):
                    print(f"\n   {i}. {source['metadata'].get('source', 'unknown')}")
                    print(f"      Relevance: {source['relevance_score']:.2f}")
                    print(f"      Preview: {source['content'][:100]}...")
        
        # Show all available sources
        print(f"\n\n📂 All available sources in knowledge base:")
        sources = search.get_all_sources()
        for source in sources:
            print(f"   • {source}")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print(f"💡 Make sure to run ingestion.py first to populate the database!")
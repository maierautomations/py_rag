#!/usr/bin/env python3
"""
Document Ingestion Module for RAG System
=========================================
This module handles loading documents, chunking them, and storing them in a vector database.

Python Concepts Covered:
- Type hints and annotations
- Context managers (with statement)
- List comprehensions
- Exception handling
- Classes and methods
- Decorators (@property)
- String manipulation
"""

# Python imports are organized in groups:
# 1. Standard library imports
import os # Read environment variables
import sys
from pathlib import Path  # Modern path handling in Python 3.4+
from typing import List, Dict, Optional, Any  # Type hints for better code clarity

# 2. Third-party imports
import chromadb
import openai
from dotenv import load_dotenv
import PyPDF2  # PDF processing library

# Load environment variables from .env file
# This is a common pattern for managing secrets in Python applications
load_dotenv()

# Constants in Python are written in UPPERCASE by convention
# They're not truly constant (Python doesn't have true constants), but this signals intent
CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap between chunks to maintain context
COLLECTION_NAME = "personal_knowledge"
EMBEDDING_MODEL = "text-embedding-3-small"  # OpenAI's embedding model


class DocumentIngestion:
    """
    A class to handle document ingestion and vector storage.
    
    Python Class Concepts:
    - __init__ is the constructor method, called when creating an instance
    - self refers to the instance being created/used
    - Instance variables (self.variable) are unique to each instance
    """
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize the DocumentIngestion system.
        
        Args:
            persist_directory: Where to store the ChromaDB database
            
        Python Concepts:
        - Default parameter values (persist_directory="./chroma_db")
        - Type hints help IDEs and developers understand expected types
        """
        print(f"🚀 Initializing Document Ingestion System...")
        print(f"📁 Database will be stored at: {persist_directory}")
        
        # Initialize OpenAI client
        # The 'or' operator returns the first truthy value
        api_key = os.getenv("OPENAI_API_KEY") or ""
        if not api_key:
            raise ValueError("Please set OPENAI_API_KEY in your .env file")
        
        self.openai_client = openai.OpenAI(api_key=api_key)
        print("✅ OpenAI client initialized")
        
        # Initialize ChromaDB with persistence
        # This creates a client that saves data to disk
        # Using the latest ChromaDB API without deprecated Settings
        self.chroma_client = chromadb.PersistentClient(
            path=persist_directory
        )
        print(f"✅ ChromaDB client initialized at {persist_directory}")
        
        # Get or create a collection (like a table in a database)
        # Collections store documents with their embeddings
        self.collection = self.chroma_client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "Personal knowledge base for RAG system"}
        )
        print(f"✅ Collection '{COLLECTION_NAME}' ready")
        
    def chunk_text(self, text: str, chunk_size: int = CHUNK_SIZE, 
                   overlap: int = CHUNK_OVERLAP) -> List[str]:
        """
        Split text into overlapping chunks for better context preservation.
        
        Python Concepts:
        - List slicing with [start:end] notation
        - range() function with step parameter
        - List comprehensions for efficient list creation
        
        Args:
            text: The text to chunk
            chunk_size: Maximum characters per chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of text chunks
        """
        print(f"\n📝 Chunking text (length: {len(text)} characters)")
        
        # List comprehension: A concise way to create lists
        # This is more Pythonic than using a for loop with append()
        chunks = [
            text[i:i + chunk_size]  # Slice notation: extract substring
            for i in range(0, len(text), chunk_size - overlap)  # Step through text
        ]
        
        # Filter out empty chunks using filter() with a lambda
        # Lambda functions are small anonymous functions
        chunks = list(filter(lambda x: x.strip(), chunks))
        
        print(f"✅ Created {len(chunks)} chunks")
        for i, chunk in enumerate(chunks[:3], 1):  # enumerate adds index, starting at 1
            preview = chunk[:50].replace('\n', ' ')  # Show first 50 chars
            print(f"   Chunk {i}: {preview}...")
            
        return chunks
    
    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text using OpenAI API.
        
        Python Concepts:
        - API calls with error handling
        - Accessing nested object attributes
        - Type conversion and data extraction
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        try:
            # API call with error handling
            response = self.openai_client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=text
            )
            # Access nested data structure
            embedding = response.data[0].embedding
            return embedding
            
        except Exception as e:
            # Exception handling with informative error messages
            print(f"❌ Error generating embedding: {e}")
            raise
    
    def ingest_text(self, text: str, source: str = "manual_input", 
                    metadata: Optional[Dict[str, Any]] = None) -> int:
        """
        Ingest text into the vector database.
        
        Python Concepts:
        - Optional type hints (Optional[Type] means Type or None)
        - Dictionary operations (update, get)
        - Batch processing with enumerate
        - f-strings for formatting
        
        Args:
            text: Text content to ingest
            source: Source identifier for the text
            metadata: Additional metadata to store
            
        Returns:
            Number of chunks ingested
        """
        print(f"\n📥 Ingesting text from source: {source}")
        
        # Chunk the text
        chunks = self.chunk_text(text)
        
        # Prepare data for batch insertion
        # Using list comprehensions to create parallel lists
        ids = [f"{source}_{i}" for i in range(len(chunks))]
        
        # Dictionary comprehension combined with update pattern
        metadatas = []
        for i, chunk in enumerate(chunks):
            # Start with base metadata
            chunk_metadata = {
                "source": source,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "chunk_size": len(chunk)
            }
            # Update with additional metadata if provided
            if metadata:
                chunk_metadata.update(metadata)
            metadatas.append(chunk_metadata)
        
        print(f"🔄 Generating embeddings for {len(chunks)} chunks...")
        
        # Generate embeddings for all chunks
        # This demonstrates list building with a loop
        embeddings = []
        for i, chunk in enumerate(chunks, 1):
            print(f"   Processing chunk {i}/{len(chunks)}...")
            embedding = self.get_embedding(chunk)
            embeddings.append(embedding)
        
        # Add to ChromaDB collection
        print(f"💾 Storing in vector database...")
        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )
        
        print(f"✅ Successfully ingested {len(chunks)} chunks")
        return len(chunks)
    
    def read_pdf(self, file_path: str) -> str:
        """
        Read text content from a PDF file.
        
        Python Concepts:
        - File I/O with binary mode ('rb')
        - Working with external libraries (PyPDF2)
        - String concatenation in loops
        - Error handling for PDF operations
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Extracted text from the PDF
        """
        print(f"📖 Reading PDF file: {file_path}")
        
        text_content = []
        
        # Open PDF in binary read mode
        # PDFs are binary files, not text files
        with open(file_path, 'rb') as pdf_file:
            # Create a PDF reader object
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Get number of pages
            num_pages = len(pdf_reader.pages)
            print(f"   Pages: {num_pages}")
            
            # Extract text from each page
            for page_num in range(num_pages):
                # Get a page object
                page = pdf_reader.pages[page_num]
                
                # Extract text from the page
                text = page.extract_text()
                
                # Add to our text collection
                if text.strip():  # Only add non-empty pages
                    text_content.append(text)
                    print(f"   ✓ Extracted page {page_num + 1}/{num_pages}")
        
        # Join all pages with double newlines for separation
        full_text = "\n\n".join(text_content)
        
        print(f"✅ Extracted {len(full_text)} characters from PDF")
        return full_text
    
    def ingest_file(self, file_path: str) -> int:
        """
        Ingest a file into the vector database (supports text and PDF files).
        
        Python Concepts:
        - Path handling with pathlib
        - Pattern matching for file types
        - Context managers (with statement) for file handling
        - File I/O operations
        - Exception handling for file operations
        
        Args:
            file_path: Path to the file to ingest
            
        Returns:
            Number of chunks ingested
        """
        # Convert string to Path object for better path handling
        path = Path(file_path)
        
        # Check if file exists using Path methods
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        print(f"\n📄 Processing file: {path.name}")
        print(f"   Type: {path.suffix}")
        print(f"   Size: {path.stat().st_size:,} bytes")  # :, adds thousand separators
        
        # Determine file type and read content accordingly
        # Using lowercase for case-insensitive comparison
        if path.suffix.lower() == '.pdf':
            # Handle PDF files
            print("   Format: PDF document")
            content = self.read_pdf(str(path))
        else:
            # Handle text files (txt, md, py, js, etc.)
            print("   Format: Text file")
            try:
                # Context manager ensures file is properly closed
                # 'with' statement is Python's way of handling resources
                with open(path, 'r', encoding='utf-8') as file:
                    content = file.read()
                print(f"✅ Read {len(content)} characters")
            except UnicodeDecodeError:
                # Handle binary files that can't be read as text
                raise ValueError(f"Cannot read file '{path.name}'. "
                               f"Only text files and PDFs are supported.")
        
        # Create metadata from file information
        metadata = {
            "filename": path.name,
            "file_type": path.suffix,
            "file_size": path.stat().st_size,
            "absolute_path": str(path.absolute()),
            "is_pdf": path.suffix.lower() == '.pdf'
        }
        
        # Ingest with file-specific metadata
        return self.ingest_text(
            text=content,
            source=f"file_{path.stem}",  # stem is filename without extension
            metadata=metadata
        )
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the current collection.
        
        Python Concepts:
        - Dictionary creation and return
        - Method chaining
        - Property access
        
        Returns:
            Dictionary with collection statistics
        """
        count = self.collection.count()
        
        # Return a dictionary with statistics
        stats = {
            "collection_name": COLLECTION_NAME,
            "total_documents": count,
            "embedding_model": EMBEDDING_MODEL,
            "chunk_size": CHUNK_SIZE,
            "chunk_overlap": CHUNK_OVERLAP
        }
        
        print(f"\n📊 Collection Statistics:")
        for key, value in stats.items():  # Iterate over dictionary items
            # String manipulation: replace underscores and capitalize
            display_key = key.replace('_', ' ').title()
            print(f"   {display_key}: {value}")
        
        return stats


# Python idiom: This ensures code only runs when script is executed directly
# Not when imported as a module
if __name__ == "__main__":
    """
    Example usage and testing of the ingestion system.
    
    Python Concepts:
    - if __name__ == "__main__" pattern
    - String literals and formatting
    - Function calls and object creation
    """
    
    print("=" * 50)
    print("RAG System - Document Ingestion Module")
    print("=" * 50)
    
    # Create an instance of the ingestion system
    ingestion = DocumentIngestion()
    
    # Example 1: Ingest some sample text
    sample_text = """
    Python is a high-level, interpreted programming language known for its 
    simplicity and readability. It supports multiple programming paradigms, 
    including procedural, object-oriented, and functional programming.
    
    Key features of Python include:
    - Dynamic typing and automatic memory management
    - Comprehensive standard library
    - Support for multiple programming paradigms
    - Extensive ecosystem of third-party packages
    
    Python is widely used in web development, data science, artificial 
    intelligence, scientific computing, and automation.
    """
    
    # Ingest the sample text
    chunks_ingested = ingestion.ingest_text(
        text=sample_text,
        source="python_intro",
        metadata={"category": "programming", "topic": "python"}
    )
    
    # Get and display statistics
    stats = ingestion.get_collection_stats()
    
    print(f"\n✨ Ingestion complete! {chunks_ingested} chunks added to the database.")
    print(f"💡 You can now search this content using the search.py module!")
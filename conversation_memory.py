#!/usr/bin/env python3
"""
Conversation Memory Module for RAG System
=========================================
This module handles persistent storage and retrieval of conversation history.

Python Concepts Covered:
- UUID generation for unique IDs
- JSON serialization/deserialization
- File-based persistent storage
- Datetime handling
- Class methods vs instance methods
- Property decorators
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Any
from uuid import uuid4
from dataclasses import dataclass, field, asdict
import shutil


@dataclass
class Message:
    """
    Represents a single message in a conversation.
    
    Python Concepts:
    - Dataclass with default factory for mutable defaults
    - UUID generation for unique identifiers
    - ISO format datetime strings for JSON serialization
    """
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Create Message instance from dictionary."""
        return cls(**data)


@dataclass
class Conversation:
    """
    Represents a conversation thread with multiple messages.
    
    Python Concepts:
    - Mutable default arguments handled with default_factory
    - Property decorators for computed attributes
    - Class methods for alternative constructors
    """
    id: str = field(default_factory=lambda: str(uuid4()))
    title: str = "New Conversation"
    messages: List[Message] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None) -> None:
        """
        Add a message to the conversation.
        
        Args:
            role: 'user' or 'assistant'
            content: Message content
            metadata: Optional metadata for the message
        """
        message = Message(role=role, content=content, metadata=metadata or {})
        self.messages.append(message)
        self.updated_at = datetime.now().isoformat()
        
        # Auto-generate title from first user message if still default
        if self.title == "New Conversation" and role == "user" and len(self.messages) <= 2:
            # Use first 50 characters of the first question as title
            self.title = content[:50] + ("..." if len(content) > 50 else "")
    
    @property
    def message_count(self) -> int:
        """Get the total number of messages in the conversation."""
        return len(self.messages)
    
    @property
    def last_message(self) -> Optional[Message]:
        """Get the last message in the conversation."""
        return self.messages[-1] if self.messages else None
    
    def get_context(self, max_messages: int = 10) -> str:
        """
        Get conversation context as a formatted string.
        
        Args:
            max_messages: Maximum number of recent messages to include
            
        Returns:
            Formatted conversation history
        """
        # Get the most recent messages
        recent_messages = self.messages[-max_messages:] if max_messages else self.messages
        
        # Format as conversation
        context_parts = []
        for msg in recent_messages:
            role_label = "User" if msg.role == "user" else "Assistant"
            context_parts.append(f"{role_label}: {msg.content}")
        
        return "\n\n".join(context_parts)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert conversation to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "title": self.title,
            "messages": [msg.to_dict() for msg in self.messages],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Conversation':
        """Create Conversation instance from dictionary."""
        messages = [Message.from_dict(msg) for msg in data.get("messages", [])]
        return cls(
            id=data["id"],
            title=data["title"],
            messages=messages,
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            metadata=data.get("metadata", {})
        )


class ConversationMemory:
    """
    Manages persistent storage of conversations.
    
    Python Concepts:
    - File-based JSON storage
    - Path handling with pathlib
    - Exception handling for I/O operations
    - Dictionary comprehensions
    - Context managers for file operations
    """
    
    def __init__(self, storage_dir: str = "./conversations"):
        """
        Initialize the conversation memory system.
        
        Args:
            storage_dir: Directory to store conversation files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        print(f"💾 Conversation storage initialized at: {self.storage_dir}")
        
        # Cache for loaded conversations
        self._conversations_cache: Dict[str, Conversation] = {}
        
        # Load existing conversations
        self._load_all_conversations()
    
    def _get_conversation_path(self, conversation_id: str) -> Path:
        """Get the file path for a conversation."""
        return self.storage_dir / f"{conversation_id}.json"
    
    def _load_all_conversations(self) -> None:
        """Load all existing conversations into cache."""
        json_files = self.storage_dir.glob("*.json")
        for file_path in json_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    conv = Conversation.from_dict(data)
                    self._conversations_cache[conv.id] = conv
            except Exception as e:
                print(f"⚠️  Error loading conversation {file_path.name}: {e}")
        
        print(f"📚 Loaded {len(self._conversations_cache)} existing conversations")
    
    def save_conversation(self, conversation: Conversation) -> None:
        """
        Save a conversation to persistent storage.
        
        Python Concepts:
        - JSON serialization with indent for readability
        - Atomic file writes
        - Exception handling
        """
        file_path = self._get_conversation_path(conversation.id)
        
        try:
            # Save to JSON file
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(conversation.to_dict(), f, indent=2, ensure_ascii=False)
            
            # Update cache
            self._conversations_cache[conversation.id] = conversation
            
        except Exception as e:
            print(f"❌ Error saving conversation {conversation.id}: {e}")
            raise
    
    def load_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """
        Load a conversation from storage.
        
        Args:
            conversation_id: ID of the conversation to load
            
        Returns:
            Conversation object or None if not found
        """
        # Check cache first
        if conversation_id in self._conversations_cache:
            return self._conversations_cache[conversation_id]
        
        # Try loading from file
        file_path = self._get_conversation_path(conversation_id)
        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    conv = Conversation.from_dict(data)
                    self._conversations_cache[conv.id] = conv
                    return conv
            except Exception as e:
                print(f"❌ Error loading conversation {conversation_id}: {e}")
        
        return None
    
    def create_conversation(self, title: Optional[str] = None) -> Conversation:
        """
        Create a new conversation.
        
        Args:
            title: Optional title for the conversation
            
        Returns:
            New Conversation object
        """
        conv = Conversation(title=title or "New Conversation")
        self.save_conversation(conv)
        print(f"✨ Created new conversation: {conv.id}")
        return conv
    
    def delete_conversation(self, conversation_id: str) -> bool:
        """
        Delete a conversation from storage.
        
        Args:
            conversation_id: ID of the conversation to delete
            
        Returns:
            True if deleted, False if not found
        """
        file_path = self._get_conversation_path(conversation_id)
        
        if file_path.exists():
            try:
                file_path.unlink()
                # Remove from cache
                self._conversations_cache.pop(conversation_id, None)
                print(f"🗑️  Deleted conversation: {conversation_id}")
                return True
            except Exception as e:
                print(f"❌ Error deleting conversation {conversation_id}: {e}")
                return False
        
        return False
    
    def list_conversations(self, sort_by_recent: bool = True) -> List[Dict[str, Any]]:
        """
        List all conversations with basic info.
        
        Args:
            sort_by_recent: Sort by most recent first
            
        Returns:
            List of conversation summaries
        """
        conversations = []
        
        for conv in self._conversations_cache.values():
            conversations.append({
                "id": conv.id,
                "title": conv.title,
                "message_count": conv.message_count,
                "created_at": conv.created_at,
                "updated_at": conv.updated_at,
                "last_message": conv.last_message.content[:100] if conv.last_message else None
            })
        
        # Sort by updated_at if requested
        if sort_by_recent:
            conversations.sort(key=lambda x: x["updated_at"], reverse=True)
        
        return conversations
    
    def clear_all_conversations(self) -> int:
        """
        Delete all conversations.
        
        Returns:
            Number of conversations deleted
        """
        count = 0
        for conv_id in list(self._conversations_cache.keys()):
            if self.delete_conversation(conv_id):
                count += 1
        
        print(f"🧹 Cleared {count} conversations")
        return count
    
    def export_all_conversations(self, export_path: str = "conversations_export.json") -> None:
        """
        Export all conversations to a single JSON file.
        
        Args:
            export_path: Path for the export file
        """
        all_conversations = [
            conv.to_dict() for conv in self._conversations_cache.values()
        ]
        
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(all_conversations, f, indent=2, ensure_ascii=False)
        
        print(f"📤 Exported {len(all_conversations)} conversations to {export_path}")
    
    def import_conversations(self, import_path: str) -> int:
        """
        Import conversations from a JSON file.
        
        Args:
            import_path: Path to the import file
            
        Returns:
            Number of conversations imported
        """
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            count = 0
            for conv_data in data:
                conv = Conversation.from_dict(conv_data)
                self.save_conversation(conv)
                count += 1
            
            print(f"📥 Imported {count} conversations from {import_path}")
            return count
            
        except Exception as e:
            print(f"❌ Error importing conversations: {e}")
            return 0


# Example usage and testing
if __name__ == "__main__":
    print("=" * 50)
    print("Conversation Memory System - Testing")
    print("=" * 50)
    
    # Create memory system
    memory = ConversationMemory()
    
    # Create a new conversation
    conv = memory.create_conversation("Python Help Session")
    
    # Add some messages
    conv.add_message("user", "What is a Python decorator?")
    conv.add_message("assistant", "A decorator is a design pattern in Python that allows you to modify or enhance functions and classes...")
    conv.add_message("user", "Can you show me an example?")
    conv.add_message("assistant", "Sure! Here's a simple decorator example:\n```python\ndef my_decorator(func):\n    def wrapper():\n        print('Before')\n        func()\n        print('After')\n    return wrapper\n```")
    
    # Save the conversation
    memory.save_conversation(conv)
    
    # List all conversations
    print("\n📋 All Conversations:")
    for conv_info in memory.list_conversations():
        print(f"  - {conv_info['title']} ({conv_info['message_count']} messages)")
    
    # Get conversation context
    print(f"\n📝 Conversation Context:\n{conv.get_context()}")
    
    print("\n✅ Conversation memory system is working!")
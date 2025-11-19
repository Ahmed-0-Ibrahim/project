"""
Conversation Memory Management
Responsible Developer: Yousef Mohamed
Week 1-2: Design conversation flows and dialogue management
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
from collections import deque
import json

class ConversationMemory:
    """
    Manages conversation history and context for multi-turn dialogues
    """
    
    def __init__(self, max_history: int = 10, timeout: int = 3600):
        """
        Initialize conversation memory
        
        Args:
            max_history: Maximum number of conversation turns to keep
            timeout: Conversation timeout in seconds
        """
        self.max_history = max_history
        self.timeout = timeout
        self.conversations: Dict[str, deque] = {}
        self.conversation_metadata: Dict[str, Dict] = {}
    
    def add_message(self, conversation_id: str, role: str, content: str, metadata: Optional[Dict] = None):
        """
        Add a message to conversation history
        
        Args:
            conversation_id: Unique identifier for the conversation
            role: Message role (user, assistant, system)
            content: Message content
            metadata: Optional metadata (timestamp, language, etc.)
        """
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = deque(maxlen=self.max_history)
            self.conversation_metadata[conversation_id] = {
                "created_at": datetime.now(),
                "last_activity": datetime.now(),
                "language": metadata.get("language", "ar") if metadata else "ar"
            }
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.conversations[conversation_id].append(message)
        self.conversation_metadata[conversation_id]["last_activity"] = datetime.now()
    
    def get_history(self, conversation_id: str) -> List[Dict]:
        """
        Get conversation history
        
        Args:
            conversation_id: Unique identifier for the conversation
            
        Returns:
            List of conversation messages
        """
        if conversation_id not in self.conversations:
            return []
        
        # Check if conversation has timed out
        if self._is_expired(conversation_id):
            self.clear_conversation(conversation_id)
            return []
        
        return list(self.conversations[conversation_id])
    
    def get_context(self, conversation_id: str, max_turns: Optional[int] = None) -> str:
        """
        Get formatted conversation context
        
        Args:
            conversation_id: Unique identifier for the conversation
            max_turns: Maximum number of turns to include (None for all)
            
        Returns:
            Formatted context string
        """
        history = self.get_history(conversation_id)
        
        if max_turns:
            history = history[-max_turns:]
        
        context_parts = []
        for msg in history:
            role = msg["role"].upper()
            content = msg["content"]
            context_parts.append(f"{role}: {content}")
        
        return "\n".join(context_parts)
    
    def clear_conversation(self, conversation_id: str):
        """Clear conversation history"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
        if conversation_id in self.conversation_metadata:
            del self.conversation_metadata[conversation_id]
    
    def _is_expired(self, conversation_id: str) -> bool:
        """Check if conversation has expired"""
        if conversation_id not in self.conversation_metadata:
            return False
        
        last_activity = self.conversation_metadata[conversation_id]["last_activity"]
        timeout_delta = timedelta(seconds=self.timeout)
        
        return datetime.now() - last_activity > timeout_delta
    
    def get_metadata(self, conversation_id: str) -> Optional[Dict]:
        """Get conversation metadata"""
        return self.conversation_metadata.get(conversation_id)
    
    def update_metadata(self, conversation_id: str, **kwargs):
        """Update conversation metadata"""
        if conversation_id in self.conversation_metadata:
            self.conversation_metadata[conversation_id].update(kwargs)


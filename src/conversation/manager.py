"""
Conversation Flow Manager
Responsible Developer: Yousef Mohamed
Week 1-2: Design conversation flows and dialogue management
"""

from typing import Dict, Optional, List
from enum import Enum

from .memory import ConversationMemory
from src.config import settings

class ConversationState(Enum):
    """Conversation states for flow management"""
    INITIAL = "initial"
    GREETING = "greeting"
    QUESTION = "question"
    GUIDANCE = "guidance"
    RECOMMENDATION = "recommendation"
    CLOSING = "closing"

class ConversationManager:
    """
    Manages conversation flows, context switching, and multi-turn dialogues
    """
    
    def __init__(self):
        """Initialize conversation manager"""
        self.memory = ConversationMemory(
            max_history=settings.MAX_CONVERSATION_HISTORY,
            timeout=settings.CONVERSATION_TIMEOUT
        )
        self.conversation_states: Dict[str, ConversationState] = {}
    
    def start_conversation(self, conversation_id: str, language: str = "ar") -> Dict:
        """
        Start a new conversation
        
        Args:
            conversation_id: Unique identifier for the conversation
            language: Conversation language (ar/en)
            
        Returns:
            Initial response dictionary
        """
        self.conversation_states[conversation_id] = ConversationState.INITIAL
        
        greeting = self._get_greeting(language)
        
        self.memory.add_message(
            conversation_id,
            "system",
            f"Conversation started in {language}",
            {"language": language, "state": ConversationState.INITIAL.value}
        )
        
        self.memory.add_message(
            conversation_id,
            "assistant",
            greeting,
            {"language": language}
        )
        
        return {
            "conversation_id": conversation_id,
            "response": greeting,
            "state": ConversationState.INITIAL.value,
            "language": language
        }
    
    def process_message(self, conversation_id: str, user_message: str, language: str = "ar") -> Dict:
        """
        Process user message and manage conversation flow
        
        Args:
            conversation_id: Unique identifier for the conversation
            user_message: User's message
            language: Message language
            
        Returns:
            Response dictionary with assistant message and updated state
        """
        # Add user message to memory
        self.memory.add_message(
            conversation_id,
            "user",
            user_message,
            {"language": language}
        )
        
        # Update conversation state based on message
        current_state = self.conversation_states.get(conversation_id, ConversationState.INITIAL)
        new_state = self._determine_state(user_message, current_state, language)
        self.conversation_states[conversation_id] = new_state
        
        # Get conversation context
        context = self.memory.get_context(conversation_id)
        
        # Update metadata
        self.memory.update_metadata(conversation_id, language=language, state=new_state.value)
        
        return {
            "conversation_id": conversation_id,
            "user_message": user_message,
            "context": context,
            "state": new_state.value,
            "language": language,
            "history": self.memory.get_history(conversation_id)
        }
    
    def end_conversation(self, conversation_id: str, language: str = "ar") -> Dict:
        """
        End a conversation gracefully
        
        Args:
            conversation_id: Unique identifier for the conversation
            language: Conversation language
            
        Returns:
            Closing response dictionary
        """
        closing_message = self._get_closing(language)
        
        self.memory.add_message(
            conversation_id,
            "assistant",
            closing_message,
            {"language": language, "state": ConversationState.CLOSING.value}
        )
        
        self.conversation_states[conversation_id] = ConversationState.CLOSING
        
        return {
            "conversation_id": conversation_id,
            "response": closing_message,
            "state": ConversationState.CLOSING.value
        }
    
    def get_conversation_state(self, conversation_id: str) -> Optional[str]:
        """Get current conversation state"""
        state = self.conversation_states.get(conversation_id)
        return state.value if state else None
    
    def switch_context(self, conversation_id: str, new_topic: str, language: str = "ar"):
        """
        Handle context switching in conversation
        
        Args:
            conversation_id: Unique identifier for the conversation
            new_topic: New topic to switch to
            language: Conversation language
        """
        transition_message = self._get_transition_message(new_topic, language)
        
        self.memory.add_message(
            conversation_id,
            "system",
            f"Context switched to: {new_topic}",
            {"language": language, "topic": new_topic}
        )
        
        self.memory.add_message(
            conversation_id,
            "assistant",
            transition_message,
            {"language": language}
        )
    
    def _determine_state(self, message: str, current_state: ConversationState, language: str) -> ConversationState:
        """
        Determine conversation state based on message content
        
        Args:
            message: User message
            current_state: Current conversation state
            language: Message language
            
        Returns:
            New conversation state
        """
        message_lower = message.lower()
        
        # Greeting detection
        greetings_ar = ["مرحبا", "السلام", "اهلا", "هلا"]
        greetings_en = ["hello", "hi", "hey", "greetings"]
        
        if any(g in message_lower for g in greetings_ar + greetings_en):
            return ConversationState.GREETING
        
        # Question detection
        question_words_ar = ["كيف", "ماذا", "ما", "لماذا", "متى", "أين"]
        question_words_en = ["how", "what", "why", "when", "where", "who"]
        
        if any(q in message_lower for q in question_words_ar + question_words_en) or "?" in message:
            return ConversationState.QUESTION
        
        # Guidance request detection
        guidance_keywords_ar = ["نصيحة", "إرشاد", "مساعدة", "مشورة"]
        guidance_keywords_en = ["advice", "guidance", "help", "suggestion"]
        
        if any(k in message_lower for k in guidance_keywords_ar + guidance_keywords_en):
            return ConversationState.GUIDANCE
        
        # Recommendation request detection
        recommendation_keywords_ar = ["اقترح", "أنصح", "توصية"]
        recommendation_keywords_en = ["recommend", "suggest", "recommendation"]
        
        if any(k in message_lower for k in recommendation_keywords_ar + recommendation_keywords_en):
            return ConversationState.RECOMMENDATION
        
        # Default to question if current state is initial
        if current_state == ConversationState.INITIAL:
            return ConversationState.QUESTION
        
        return current_state
    
    def _get_greeting(self, language: str) -> str:
        """Get greeting message based on language"""
        greetings = {
            "ar": "مرحباً! أنا منصة التوجيه التعليمي والمهني المدعومة بالذكاء الاصطناعي. كيف يمكنني مساعدتك في رحلتك التعليمية والمهنية اليوم؟",
            "en": "Hello! I'm your AI-powered Education and Career Guidance Platform. How can I help you with your educational and career journey today?"
        }
        return greetings.get(language, greetings["ar"])
    
    def _get_closing(self, language: str) -> str:
        """Get closing message based on language"""
        closings = {
            "ar": "شكراً لك! أتمنى أن أكون قد ساعدتك. إذا كان لديك أي أسئلة أخرى، أنا هنا دائماً.",
            "en": "Thank you! I hope I was able to help. If you have any other questions, I'm always here."
        }
        return closings.get(language, closings["ar"])
    
    def _get_transition_message(self, topic: str, language: str) -> str:
        """Get transition message when switching topics"""
        transitions = {
            "ar": f"دعنا نتحدث عن {topic}. كيف يمكنني مساعدتك في هذا الموضوع؟",
            "en": f"Let's talk about {topic}. How can I help you with this topic?"
        }
        return transitions.get(language, transitions["ar"])


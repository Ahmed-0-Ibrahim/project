"""
Language Detection
Responsible Developer: Hania Lotfy
Week 5-6: Language detection
"""

from typing import Dict, Optional, List
import re

class LanguageDetector:
    """
    Detects language of input text
    Supports Arabic and English
    """
    
    def __init__(self):
        """Initialize language detector"""
        self.arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
        self.english_pattern = re.compile(r'[a-zA-Z]')
    
    def detect(self, text: str) -> str:
        """
        Detect language of text
        
        Args:
            text: Input text
            
        Returns:
            Language code ('ar' for Arabic, 'en' for English)
        """
        if not text or not text.strip():
            return "ar"  # Default to Arabic
        
        # Count Arabic and English characters
        arabic_chars = len(self.arabic_pattern.findall(text))
        english_chars = len(self.english_pattern.findall(text))
        
        # Determine language based on character count
        if arabic_chars > english_chars:
            return "ar"
        elif english_chars > 0:
            return "en"
        else:
            # If no clear pattern, check for common Arabic words
            arabic_words = ["ال", "في", "من", "إلى", "على", "أن", "هذا", "هذه"]
            text_lower = text.lower()
            arabic_word_count = sum(1 for word in arabic_words if word in text_lower)
            
            if arabic_word_count > 0:
                return "ar"
            
            return "ar"  # Default to Arabic
    
    def detect_batch(self, texts: List[str]) -> List[str]:
        """
        Detect language for multiple texts
        
        Args:
            texts: List of input texts
            
        Returns:
            List of language codes
        """
        return [self.detect(text) for text in texts]
    
    def is_arabic(self, text: str) -> bool:
        """Check if text is Arabic"""
        return self.detect(text) == "ar"
    
    def is_english(self, text: str) -> bool:
        """Check if text is English"""
        return self.detect(text) == "en"


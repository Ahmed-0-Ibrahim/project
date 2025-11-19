"""
Response Validation and Filtering
Responsible Developer: Yousef Mohamed
Week 3-4: Implement response filtering and validation
"""

from typing import Dict, List, Optional
import re

class ResponseValidator:
    """
    Validates and filters LLM responses for quality and safety
    """
    
    def __init__(self):
        """Initialize response validator"""
        self.min_length = 10
        self.max_length = 2000
        self.blocked_patterns = [
            r"<script.*?>.*?</script>",  # XSS prevention
            r"javascript:",  # JavaScript injection
            r"on\w+\s*=",  # Event handlers
        ]
    
    def validate(self, response: str, context: Optional[Dict] = None) -> Dict[str, any]:
        """
        Validate response quality and safety
        
        Args:
            response: Response text to validate
            context: Optional context dictionary
            
        Returns:
            Validation result dictionary with 'valid' flag and 'issues' list
        """
        issues = []
        
        # Length validation
        if len(response) < self.min_length:
            issues.append(f"Response too short (minimum {self.min_length} characters)")
        
        if len(response) > self.max_length:
            issues.append(f"Response too long (maximum {self.max_length} characters)")
        
        # Security validation
        for pattern in self.blocked_patterns:
            if re.search(pattern, response, re.IGNORECASE | re.DOTALL):
                issues.append(f"Potentially unsafe content detected: {pattern}")
        
        # Content quality checks
        if self._is_empty_or_whitespace(response):
            issues.append("Response is empty or contains only whitespace")
        
        if self._is_repetitive(response):
            issues.append("Response appears to be repetitive")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "response": response
        }
    
    def filter(self, response: str) -> str:
        """
        Filter and clean response
        
        Args:
            response: Response text to filter
            
        Returns:
            Filtered response
        """
        # Remove potentially dangerous content
        filtered = response
        for pattern in self.blocked_patterns:
            filtered = re.sub(pattern, "", filtered, flags=re.IGNORECASE | re.DOTALL)
        
        # Trim whitespace
        filtered = filtered.strip()
        
        return filtered
    
    def _is_empty_or_whitespace(self, text: str) -> bool:
        """Check if text is empty or only whitespace"""
        return not text or text.strip() == ""
    
    def _is_repetitive(self, text: str, threshold: float = 0.5) -> bool:
        """
        Check if text is repetitive
        
        Args:
            text: Text to check
            threshold: Repetition threshold (0-1)
            
        Returns:
            True if text appears repetitive
        """
        words = text.lower().split()
        if len(words) < 10:
            return False
        
        # Check for repeated phrases
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        max_freq = max(word_freq.values()) if word_freq else 0
        repetition_ratio = max_freq / len(words) if words else 0
        
        return repetition_ratio > threshold


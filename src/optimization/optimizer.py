"""
Response Optimization
Responsible Developer: Yousef Mohamed
Week 3-4: Fine-tune response quality and relevance
"""

from typing import Dict, List, Optional
import random

from .validator import ResponseValidator

class ResponseOptimizer:
    """
    Optimizes LLM responses for quality, relevance, and user satisfaction
    """
    
    def __init__(self):
        """Initialize response optimizer"""
        self.validator = ResponseValidator()
        self.optimization_strategies = []
    
    def optimize(self, response: str, context: Optional[Dict] = None) -> Dict:
        """
        Optimize response quality and relevance
        
        Args:
            response: Original response
            context: Optional context (conversation history, user preferences, etc.)
            
        Returns:
            Optimized response dictionary
        """
        # Validate response first
        validation_result = self.validator.validate(response, context)
        
        if not validation_result["valid"]:
            # Filter and clean if validation fails
            filtered_response = self.validator.filter(response)
            validation_result = self.validator.validate(filtered_response, context)
            response = filtered_response
        
        # Apply optimization strategies
        optimized_response = self._apply_optimizations(response, context)
        
        return {
            "original": response,
            "optimized": optimized_response,
            "validation": validation_result,
            "improvements": self._get_improvements(response, optimized_response)
        }
    
    def _apply_optimizations(self, response: str, context: Optional[Dict] = None) -> str:
        """
        Apply various optimization strategies
        
        Args:
            response: Response to optimize
            context: Optional context
            
        Returns:
            Optimized response
        """
        optimized = response
        
        # Remove redundant information
        optimized = self._remove_redundancy(optimized)
        
        # Improve clarity
        optimized = self._improve_clarity(optimized)
        
        # Add structure if needed
        if context and context.get("prefer_structured", False):
            optimized = self._add_structure(optimized)
        
        # Ensure appropriate tone
        if context:
            tone = context.get("tone", "professional")
            optimized = self._adjust_tone(optimized, tone)
        
        return optimized
    
    def _remove_redundancy(self, text: str) -> str:
        """Remove redundant phrases and information"""
        # Simple redundancy removal (can be enhanced with NLP)
        sentences = text.split('.')
        seen = set()
        unique_sentences = []
        
        for sentence in sentences:
            sentence_clean = sentence.strip().lower()
            if sentence_clean and sentence_clean not in seen:
                seen.add(sentence_clean)
                unique_sentences.append(sentence.strip())
        
        return '. '.join(unique_sentences)
    
    def _improve_clarity(self, text: str) -> str:
        """Improve text clarity"""
        # Remove excessive punctuation
        text = text.replace('...', '.')
        text = text.replace('!!', '!')
        text = text.replace('??', '?')
        
        # Ensure proper spacing
        text = ' '.join(text.split())
        
        return text
    
    def _add_structure(self, text: str) -> str:
        """Add structure to response (bullets, numbering, etc.)"""
        # Simple structure addition for lists
        lines = text.split('\n')
        structured_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('-') and not line.startswith('*'):
                # Check if it looks like a list item
                if len(line) < 100 and ':' in line:
                    structured_lines.append(f"- {line}")
                else:
                    structured_lines.append(line)
            else:
                structured_lines.append(line)
        
        return '\n'.join(structured_lines)
    
    def _adjust_tone(self, text: str, tone: str) -> str:
        """
        Adjust response tone
        
        Args:
            text: Text to adjust
            tone: Desired tone (professional, friendly, formal, casual)
            
        Returns:
            Text with adjusted tone
        """
        # Tone adjustment is typically done at generation time
        # This is a placeholder for post-processing adjustments
        return text
    
    def _get_improvements(self, original: str, optimized: str) -> List[str]:
        """Get list of improvements made"""
        improvements = []
        
        if len(optimized) < len(original):
            improvements.append("Reduced redundancy")
        
        if optimized != original:
            improvements.append("Enhanced clarity")
        
        return improvements
    
    def ab_test(self, responses: List[str], context: Optional[Dict] = None) -> Dict:
        """
        A/B test different response strategies
        
        Args:
            responses: List of different response variants
            context: Optional context
            
        Returns:
            A/B test results with recommended response
        """
        optimized_responses = []
        
        for response in responses:
            result = self.optimize(response, context)
            optimized_responses.append({
                "response": result["optimized"],
                "validation": result["validation"],
                "score": self._calculate_score(result)
            })
        
        # Sort by score
        optimized_responses.sort(key=lambda x: x["score"], reverse=True)
        
        return {
            "variants": optimized_responses,
            "recommended": optimized_responses[0]["response"] if optimized_responses else None,
            "scores": {i: r["score"] for i, r in enumerate(optimized_responses)}
        }
    
    def _calculate_score(self, optimization_result: Dict) -> float:
        """
        Calculate quality score for response
        
        Args:
            optimization_result: Result from optimize method
            
        Returns:
            Quality score (0-1)
        """
        score = 1.0
        
        # Deduct points for validation issues
        validation = optimization_result["validation"]
        if not validation["valid"]:
            score -= len(validation["issues"]) * 0.1
        
        # Bonus for improvements
        if optimization_result["improvements"]:
            score += len(optimization_result["improvements"]) * 0.05
        
        return max(0.0, min(1.0, score))


"""
Evaluation Metrics Implementation
Responsible Developer: Hania Lotfy
Week 3-4: Measure response quality (BLEU, ROUGE, BERTScore)
"""

from typing import List, Dict, Optional
import re
from collections import Counter

try:
    from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
    from nltk.tokenize import word_tokenize
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False
    print("Warning: NLTK not available. Some metrics will be limited.")

try:
    from bert_score import score as bert_score
    BERTSCORE_AVAILABLE = True
except ImportError:
    BERTSCORE_AVAILABLE = False
    print("Warning: BERTScore not available. Install with: pip install bert-score")

class EvaluationMetrics:
    """
    Implements various evaluation metrics for LLM responses
    """
    
    def __init__(self):
        """Initialize evaluation metrics"""
        self.smoothing = SmoothingFunction().method1 if NLTK_AVAILABLE else None
    
    def calculate_bleu(self, reference: str, candidate: str) -> float:
        """
        Calculate BLEU score
        
        Args:
            reference: Reference text
            candidate: Generated text
            
        Returns:
            BLEU score (0-1)
        """
        if not NLTK_AVAILABLE:
            return self._simple_bleu(reference, candidate)
        
        try:
            reference_tokens = word_tokenize(reference.lower())
            candidate_tokens = word_tokenize(candidate.lower())
            
            # BLEU score calculation
            score = sentence_bleu(
                [reference_tokens],
                candidate_tokens,
                smoothing_function=self.smoothing
            )
            
            return score
        except Exception as e:
            print(f"Error calculating BLEU: {e}")
            return 0.0
    
    def calculate_rouge(self, reference: str, candidate: str, rouge_type: str = "rouge-l") -> Dict[str, float]:
        """
        Calculate ROUGE score
        
        Args:
            reference: Reference text
            candidate: Generated text
            rouge_type: Type of ROUGE (rouge-1, rouge-2, rouge-l)
            
        Returns:
            Dictionary with precision, recall, and f1 scores
        """
        reference_words = self._tokenize(reference)
        candidate_words = self._tokenize(candidate)
        
        if rouge_type == "rouge-1":
            return self._rouge_n(reference_words, candidate_words, n=1)
        elif rouge_type == "rouge-2":
            return self._rouge_n(reference_words, candidate_words, n=2)
        elif rouge_type == "rouge-l":
            return self._rouge_l(reference, candidate)
        else:
            raise ValueError(f"Unknown ROUGE type: {rouge_type}")
    
    def calculate_bertscore(self, references: List[str], candidates: List[str]) -> Dict[str, float]:
        """
        Calculate BERTScore
        
        Args:
            references: List of reference texts
            candidates: List of candidate texts
            
        Returns:
            Dictionary with precision, recall, and f1 scores
        """
        if not BERTSCORE_AVAILABLE:
            return {
                "precision": 0.0,
                "recall": 0.0,
                "f1": 0.0,
                "note": "BERTScore not available"
            }
        
        try:
            P, R, F1 = bert_score(candidates, references, lang='en', verbose=False)
            
            return {
                "precision": float(P.mean()),
                "recall": float(R.mean()),
                "f1": float(F1.mean())
            }
        except Exception as e:
            print(f"Error calculating BERTScore: {e}")
            return {
                "precision": 0.0,
                "recall": 0.0,
                "f1": 0.0,
                "error": str(e)
            }
    
    def calculate_all_metrics(self, reference: str, candidate: str) -> Dict[str, any]:
        """
        Calculate all available metrics
        
        Args:
            reference: Reference text
            candidate: Generated text
            
        Returns:
            Dictionary with all metric scores
        """
        results = {
            "bleu": self.calculate_bleu(reference, candidate),
            "rouge_1": self.calculate_rouge(reference, candidate, "rouge-1"),
            "rouge_2": self.calculate_rouge(reference, candidate, "rouge-2"),
            "rouge_l": self.calculate_rouge(reference, candidate, "rouge-l")
        }
        
        # Add BERTScore if available
        try:
            bert_results = self.calculate_bertscore([reference], [candidate])
            results["bertscore"] = bert_results
        except Exception:
            pass
        
        return results
    
    def _simple_bleu(self, reference: str, candidate: str) -> float:
        """Simple BLEU implementation without NLTK"""
        ref_words = self._tokenize(reference)
        cand_words = self._tokenize(candidate)
        
        if not ref_words or not cand_words:
            return 0.0
        
        # Calculate n-gram precision
        ref_ngrams = Counter(self._get_ngrams(ref_words, 1))
        cand_ngrams = Counter(self._get_ngrams(cand_words, 1))
        
        matches = sum((ref_ngrams & cand_ngrams).values())
        total = sum(cand_ngrams.values())
        
        return matches / total if total > 0 else 0.0
    
    def _rouge_n(self, reference: List[str], candidate: List[str], n: int = 1) -> Dict[str, float]:
        """Calculate ROUGE-N score"""
        ref_ngrams = self._get_ngrams(reference, n)
        cand_ngrams = self._get_ngrams(candidate, n)
        
        if not ref_ngrams or not cand_ngrams:
            return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
        
        ref_counter = Counter(ref_ngrams)
        cand_counter = Counter(cand_ngrams)
        
        matches = sum((ref_counter & cand_counter).values())
        precision = matches / len(cand_ngrams) if cand_ngrams else 0.0
        recall = matches / len(ref_ngrams) if ref_ngrams else 0.0
        
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        
        return {
            "precision": precision,
            "recall": recall,
            "f1": f1
        }
    
    def _rouge_l(self, reference: str, candidate: str) -> Dict[str, float]:
        """Calculate ROUGE-L (Longest Common Subsequence) score"""
        ref_words = self._tokenize(reference)
        cand_words = self._tokenize(candidate)
        
        lcs_length = self._lcs_length(ref_words, cand_words)
        
        if not ref_words or not cand_words:
            return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
        
        precision = lcs_length / len(cand_words) if cand_words else 0.0
        recall = lcs_length / len(ref_words) if ref_words else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        
        return {
            "precision": precision,
            "recall": recall,
            "f1": f1
        }
    
    def _lcs_length(self, seq1: List[str], seq2: List[str]) -> int:
        """Calculate Longest Common Subsequence length"""
        m, n = len(seq1), len(seq2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i-1] == seq2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        return dp[m][n]
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        # Simple tokenization
        words = re.findall(r'\b\w+\b', text.lower())
        return words
    
    def _get_ngrams(self, tokens: List[str], n: int) -> List[tuple]:
        """Get n-grams from tokens"""
        if n == 1:
            return tokens
        return [tuple(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


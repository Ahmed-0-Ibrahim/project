"""
Model Evaluator
Responsible Developer: Hania Lotfy
Week 3-4: A/B testing for prompts and user satisfaction analysis
"""

from typing import List, Dict, Optional
from datetime import datetime

from .metrics import EvaluationMetrics

class ModelEvaluator:
    """
    Evaluates model performance and conducts A/B testing
    """
    
    def __init__(self):
        """Initialize model evaluator"""
        self.metrics = EvaluationMetrics()
        self.test_results = []
    
    def evaluate_response(self, reference: str, candidate: str, 
                         context: Optional[Dict] = None) -> Dict:
        """
        Evaluate a single response
        
        Args:
            reference: Reference/expected response
            candidate: Generated response
            context: Optional context
            
        Returns:
            Evaluation results dictionary
        """
        all_metrics = self.metrics.calculate_all_metrics(reference, candidate)
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(all_metrics)
        
        return {
            "reference": reference,
            "candidate": candidate,
            "metrics": all_metrics,
            "overall_score": overall_score,
            "evaluated_at": datetime.now().isoformat(),
            "context": context or {}
        }
    
    def ab_test_prompts(self, prompts: List[str], test_cases: List[Dict]) -> Dict:
        """
        A/B test different prompt strategies
        
        Args:
            prompts: List of different prompts to test
            test_cases: List of test cases with queries and expected responses
            
        Returns:
            A/B test results
        """
        results = []
        
        for prompt_idx, prompt in enumerate(prompts):
            prompt_results = []
            
            for test_case in test_cases:
                # In real implementation, this would call the LLM with the prompt
                # For now, we'll simulate evaluation
                query = test_case.get("query", "")
                expected = test_case.get("expected_response", "")
                actual = test_case.get("actual_response", "")  # Would come from LLM
                
                if actual:
                    evaluation = self.evaluate_response(expected, actual)
                    prompt_results.append({
                        "test_case": test_case,
                        "evaluation": evaluation
                    })
            
            # Calculate aggregate metrics
            if prompt_results:
                avg_score = sum(r["evaluation"]["overall_score"] 
                              for r in prompt_results) / len(prompt_results)
                
                results.append({
                    "prompt_index": prompt_idx,
                    "prompt": prompt,
                    "test_results": prompt_results,
                    "average_score": avg_score,
                    "test_count": len(prompt_results)
                })
        
        # Sort by average score
        results.sort(key=lambda x: x["average_score"], reverse=True)
        
        return {
            "prompts_tested": len(prompts),
            "test_cases_count": len(test_cases),
            "results": results,
            "best_prompt_index": results[0]["prompt_index"] if results else None,
            "evaluated_at": datetime.now().isoformat()
        }
    
    def analyze_user_satisfaction(self, interactions: List[Dict]) -> Dict:
        """
        Analyze user satisfaction from interactions
        
        Args:
            interactions: List of interaction dictionaries with ratings/feedback
            
        Returns:
            Satisfaction analysis results
        """
        if not interactions:
            return {
                "total_interactions": 0,
                "average_rating": 0.0,
                "satisfaction_level": "no_data"
            }
        
        ratings = [i.get("rating", 0) for i in interactions if i.get("rating")]
        feedbacks = [i.get("feedback", "") for i in interactions if i.get("feedback")]
        
        avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
        
        # Categorize satisfaction
        if avg_rating >= 4.5:
            satisfaction_level = "very_high"
        elif avg_rating >= 4.0:
            satisfaction_level = "high"
        elif avg_rating >= 3.0:
            satisfaction_level = "medium"
        elif avg_rating >= 2.0:
            satisfaction_level = "low"
        else:
            satisfaction_level = "very_low"
        
        # Analyze feedback sentiment (simplified)
        positive_feedback = sum(1 for f in feedbacks if any(word in f.lower() 
                          for word in ["good", "great", "helpful", "excellent", "ممتاز", "رائع"]))
        negative_feedback = sum(1 for f in feedbacks if any(word in f.lower() 
                            for word in ["bad", "poor", "unhelpful", "terrible", "سيء", "ضعيف"]))
        
        return {
            "total_interactions": len(interactions),
            "rated_interactions": len(ratings),
            "average_rating": round(avg_rating, 2),
            "satisfaction_level": satisfaction_level,
            "positive_feedback_count": positive_feedback,
            "negative_feedback_count": negative_feedback,
            "feedback_ratio": positive_feedback / (positive_feedback + negative_feedback) 
                            if (positive_feedback + negative_feedback) > 0 else 0.0,
            "analyzed_at": datetime.now().isoformat()
        }
    
    def _calculate_overall_score(self, metrics: Dict) -> float:
        """
        Calculate overall quality score from various metrics
        
        Args:
            metrics: Dictionary of metric scores
            
        Returns:
            Overall score (0-1)
        """
        weights = {
            "bleu": 0.2,
            "rouge_1": {"f1": 0.2},
            "rouge_2": {"f1": 0.2},
            "rouge_l": {"f1": 0.2},
            "bertscore": {"f1": 0.2}
        }
        
        score = 0.0
        total_weight = 0.0
        
        # BLEU score
        if "bleu" in metrics:
            score += metrics["bleu"] * weights["bleu"]
            total_weight += weights["bleu"]
        
        # ROUGE scores
        for rouge_type in ["rouge_1", "rouge_2", "rouge_l"]:
            if rouge_type in metrics and "f1" in metrics[rouge_type]:
                score += metrics[rouge_type]["f1"] * weights[rouge_type]["f1"]
                total_weight += weights[rouge_type]["f1"]
        
        # BERTScore
        if "bertscore" in metrics and "f1" in metrics["bertscore"]:
            score += metrics["bertscore"]["f1"] * weights["bertscore"]["f1"]
            total_weight += weights["bertscore"]["f1"]
        
        return score / total_weight if total_weight > 0 else 0.0


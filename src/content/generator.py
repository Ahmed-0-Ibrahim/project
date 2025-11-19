"""
Content Generation Pipeline
Responsible Developer: Hania Lotfy
Week 1-2: Build content generation pipeline
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json

class ContentGenerator:
    """
    Generates personalized educational content including recommendations and study plans
    """
    
    def __init__(self):
        """Initialize content generator"""
        self.templates = self._load_templates()
    
    def generate_recommendation(self, user_profile: Dict, preferences: Optional[Dict] = None) -> Dict:
        """
        Generate personalized educational recommendations
        
        Args:
            user_profile: User profile with interests, level, goals, etc.
            preferences: Optional preferences dictionary
            
        Returns:
            Recommendation dictionary
        """
        interests = user_profile.get("interests", [])
        level = user_profile.get("level", "beginner")
        goals = user_profile.get("goals", [])
        
        recommendations = []
        
        # Generate course recommendations
        if interests:
            for interest in interests[:3]:  # Top 3 interests
                course_rec = self._generate_course_recommendation(interest, level)
                recommendations.append(course_rec)
        
        # Generate resource recommendations
        resource_recs = self._generate_resource_recommendations(goals, level)
        recommendations.extend(resource_recs)
        
        return {
            "user_id": user_profile.get("user_id"),
            "generated_at": datetime.now().isoformat(),
            "recommendations": recommendations,
            "total_count": len(recommendations)
        }
    
    def generate_study_plan(self, subject: str, duration_days: int, 
                           level: str = "beginner", hours_per_day: float = 2.0) -> Dict:
        """
        Generate personalized study plan
        
        Args:
            subject: Subject to study
            duration_days: Duration in days
            level: User level (beginner, intermediate, advanced)
            hours_per_day: Hours available per day
            
        Returns:
            Study plan dictionary
        """
        total_hours = duration_days * hours_per_day
        
        # Generate weekly structure
        weeks = []
        weeks_count = max(1, duration_days // 7)
        hours_per_week = total_hours / weeks_count
        
        for week_num in range(1, weeks_count + 1):
            week_plan = self._generate_week_plan(
                subject, week_num, hours_per_week, level
            )
            weeks.append(week_plan)
        
        return {
            "subject": subject,
            "duration_days": duration_days,
            "total_hours": total_hours,
            "level": level,
            "hours_per_day": hours_per_day,
            "weeks": weeks,
            "created_at": datetime.now().isoformat()
        }
    
    def generate_guidance_text(self, topic: str, language: str = "ar", 
                               context: Optional[Dict] = None) -> str:
        """
        Generate guidance text for a specific topic
        
        Args:
            topic: Topic to generate guidance for
            language: Language (ar/en)
            context: Optional context
            
        Returns:
            Guidance text
        """
        template_key = f"guidance_{language}"
        template = self.templates.get(template_key, self.templates.get("guidance_ar", ""))
        
        # Fill template with topic
        guidance = template.format(topic=topic)
        
        # Add context-specific information
        if context:
            if context.get("level"):
                guidance += f"\n\nLevel: {context['level']}"
            if context.get("prerequisites"):
                guidance += f"\n\nPrerequisites: {', '.join(context['prerequisites'])}"
        
        return guidance
    
    def _generate_course_recommendation(self, interest: str, level: str) -> Dict:
        """Generate course recommendation for an interest"""
        return {
            "type": "course",
            "interest": interest,
            "level": level,
            "title": f"{interest.title()} Course for {level.title()}",
            "description": f"A comprehensive course on {interest} designed for {level} learners.",
            "estimated_duration": "4-6 weeks",
            "resources": [
                f"{interest} Fundamentals",
                f"Advanced {interest} Concepts",
                f"{interest} Practical Applications"
            ]
        }
    
    def _generate_resource_recommendations(self, goals: List[str], level: str) -> List[Dict]:
        """Generate resource recommendations based on goals"""
        resources = []
        
        for goal in goals[:2]:  # Top 2 goals
            resources.append({
                "type": "resource",
                "goal": goal,
                "level": level,
                "title": f"Resources for {goal}",
                "description": f"Curated resources to help you achieve: {goal}",
                "resource_types": ["articles", "videos", "practice exercises"]
            })
        
        return resources
    
    def _generate_week_plan(self, subject: str, week_num: int, 
                           hours_per_week: float, level: str) -> Dict:
        """Generate plan for a specific week"""
        days_per_week = 5  # Assume 5 study days per week
        hours_per_day = hours_per_week / days_per_week
        
        days = []
        topics = self._get_weekly_topics(subject, week_num, level)
        
        for day_num in range(1, days_per_week + 1):
            topic = topics[(day_num - 1) % len(topics)] if topics else subject
            days.append({
                "day": day_num,
                "topic": topic,
                "hours": round(hours_per_day, 1),
                "activities": [
                    f"Review {topic} concepts",
                    f"Practice {topic} exercises",
                    f"Complete {topic} assignment"
                ]
            })
        
        return {
            "week": week_num,
            "hours": round(hours_per_week, 1),
            "days": days,
            "focus_topics": topics
        }
    
    def _get_weekly_topics(self, subject: str, week_num: int, level: str) -> List[str]:
        """Get topics for a specific week"""
        # Placeholder implementation
        base_topics = {
            "beginner": ["Introduction", "Basics", "Fundamentals", "Getting Started", "Core Concepts"],
            "intermediate": ["Advanced Concepts", "Best Practices", "Optimization", "Integration", "Real-world Applications"],
            "advanced": ["Expert Techniques", "Architecture", "Performance", "Scalability", "Advanced Patterns"]
        }
        
        topics = base_topics.get(level, base_topics["beginner"])
        return topics[:5]  # Return 5 topics
    
    def _load_templates(self) -> Dict[str, str]:
        """Load content templates"""
        return {
            "guidance_ar": """إرشادات حول {topic}:

1. ابدأ بالأساسيات وفهم المفاهيم الأساسية
2. مارس بانتظام لتعزيز التعلم
3. ابحث عن موارد إضافية لتعميق فهمك
4. لا تتردد في طلب المساعدة عند الحاجة""",
            
            "guidance_en": """Guidance on {topic}:

1. Start with the basics and understand fundamental concepts
2. Practice regularly to reinforce learning
3. Seek additional resources to deepen your understanding
4. Don't hesitate to ask for help when needed"""
        }


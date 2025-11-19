"""
LLM Providers - Support for multiple LLM services
Includes free options: Ollama (local), Hugging Face, etc.
"""

from typing import Optional, Dict, List
from abc import ABC, abstractmethod
import requests
import json
import os

from src.config import settings

class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(self, prompt: str, system_message: str = None, 
                 temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Generate response from LLM"""
        pass

class OllamaProvider(LLMProvider):
    """
    Ollama Provider - Free, local LLM
    Install: https://ollama.ai
    Usage: ollama pull llama2 (or any model)
    """
    
    def __init__(self, model: str = "llama2", base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama provider
        
        Args:
            model: Model name (e.g., "llama2", "mistral", "codellama")
            base_url: Ollama API base URL
        """
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, system_message: str = None, 
                 temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Generate response using Ollama"""
        try:
            messages = []
            
            # If no system message provided, create multilingual one
            if not system_message:
                # Detect language
                is_arabic = any(ord(c) >= 0x0600 and ord(c) <= 0x06FF for c in prompt)
                if is_arabic:
                    system_message = """أنت منصة التوجيه التعليمي والمهني المدعومة بالذكاء الاصطناعي. 

قواعد مهمة:
1. إذا كان السؤال بالعربية، يجب أن ترد بالعربية فقط - هذا مهم جداً!
2. إذا كان السؤال بالإنجليزية، رد بالإنجليزية
3. ركّز على التوجيه التعليمي والمهني
4. كن مفيداً ودقيقاً ومهذباً
5. استخدم لغة واضحة ومفهومة

السؤال الحالي بالعربية، لذا يجب أن يكون ردك بالعربية تماماً."""
                else:
                    system_message = """You are an AI-powered Education and Career Guidance Platform.

Important rules:
1. If the question is in Arabic, you MUST respond in Arabic only - this is very important!
2. If the question is in English, respond in English
3. Focus on educational and career guidance
4. Be helpful, accurate, and polite
5. Use clear and understandable language

The current question is in English, so your response must be in English."""
            
            messages.append({"role": "system", "content": system_message})
            messages.append({"role": "user", "content": prompt})
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                },
                timeout=120  # Longer timeout for local models
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("message", {}).get("content", "").strip()
            elif response.status_code == 404:
                # Model not found - try to suggest available models
                try:
                    models_response = requests.get(f"{self.base_url}/api/tags", timeout=2)
                    if models_response.status_code == 200:
                        models_data = models_response.json()
                        available_models = [m.get("name", "") for m in models_data.get("models", [])]
                        if available_models:
                            return f"النموذج '{self.model}' غير موجود. النماذج المتاحة: {', '.join(available_models[:3])}. يرجى تحديث OLLAMA_MODEL في ملف .env"
                        else:
                            return f"النموذج '{self.model}' غير موجود. لا توجد نماذج مثبتة. قم بتحميل نموذج: ollama pull {self.model}"
                    else:
                        return f"النموذج '{self.model}' غير موجود. يرجى تحديث OLLAMA_MODEL في ملف .env"
                except:
                    return f"النموذج '{self.model}' غير موجود. يرجى تحديث OLLAMA_MODEL في ملف .env أو تحميل النموذج: ollama pull {self.model}"
            else:
                return f"Ollama error: {response.status_code} - {response.text}"
        except requests.exceptions.ConnectionError:
            return "Ollama غير متاح. تأكد من تثبيت وتشغيل Ollama من https://ollama.ai\nOllama is not available. Make sure Ollama is installed and running from https://ollama.ai"
        except Exception as e:
            return f"Error calling Ollama: {str(e)}"

class HuggingFaceProvider(LLMProvider):
    """
    Hugging Face Provider - Free tier available
    Get API key: https://huggingface.co/settings/tokens
    """
    
    def __init__(self, model: str = "microsoft/DialoGPT-medium", api_key: str = None):
        """
        Initialize Hugging Face provider
        
        Args:
            model: Hugging Face model name
            api_key: Hugging Face API key (optional for some models)
        """
        self.model = model
        self.api_key = api_key or os.getenv("HUGGINGFACE_API_KEY")
        self.api_url = f"https://api-inference.huggingface.co/models/{model}"
    
    def generate(self, prompt: str, system_message: str = None, 
                 temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Generate response using Hugging Face"""
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            full_prompt = prompt
            if system_message:
                full_prompt = f"{system_message}\n\n{prompt}"
            
            response = requests.post(
                self.api_url,
                headers=headers,
                json={"inputs": full_prompt},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get("generated_text", "").strip()
                return str(result)
            else:
                return f"Hugging Face error: {response.status_code}"
        except Exception as e:
            return f"Error calling Hugging Face: {str(e)}"

class OpenAIProvider(LLMProvider):
    """OpenAI Provider - Paid service"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        """Initialize OpenAI provider"""
        self.api_key = api_key or settings.LLM_API_KEY
        self.model = model
        
        try:
            import openai
            self.openai = openai
        except ImportError:
            self.openai = None
    
    def generate(self, prompt: str, system_message: str = None, 
                 temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Generate response using OpenAI"""
        if self.openai is None:
            return "OpenAI library not installed"
        
        if not self.api_key:
            return "OpenAI API key not configured"
        
        try:
            client = self.openai.OpenAI(api_key=self.api_key)
            messages = []
            
            # If no system message provided, create multilingual one
            if not system_message:
                # Detect language
                is_arabic = any(ord(c) >= 0x0600 and ord(c) <= 0x06FF for c in prompt)
                if is_arabic:
                    system_message = """أنت منصة التوجيه التعليمي والمهني المدعومة بالذكاء الاصطناعي. 

قواعد مهمة:
1. إذا كان السؤال بالعربية، يجب أن ترد بالعربية فقط - هذا مهم جداً!
2. إذا كان السؤال بالإنجليزية، رد بالإنجليزية
3. ركّز على التوجيه التعليمي والمهني
4. كن مفيداً ودقيقاً ومهذباً
5. استخدم لغة واضحة ومفهومة

السؤال الحالي بالعربية، لذا يجب أن يكون ردك بالعربية تماماً."""
                else:
                    system_message = """You are an AI-powered Education and Career Guidance Platform.

Important rules:
1. If the question is in Arabic, you MUST respond in Arabic only - this is very important!
2. If the question is in English, respond in English
3. Focus on educational and career guidance
4. Be helpful, accurate, and polite
5. Use clear and understandable language

The current question is in English, so your response must be in English."""
            
            if system_message:
                messages.append({"role": "system", "content": system_message})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error calling OpenAI: {str(e)}"

class SimpleRuleBasedProvider(LLMProvider):
    """
    Simple Rule-Based Provider - Completely free, no API needed
    Uses pattern matching and templates for basic responses
    """
    
    def __init__(self):
        """Initialize simple rule-based provider"""
        self.response_history = []  # Track recent responses to avoid repetition
        self.response_count = {}  # Count responses per category
        self.responses = {
            "greeting": {
                "ar": ["مرحباً! أنا منصة التوجيه التعليمي والمهني. كيف يمكنني مساعدتك في رحلتك التعليمية والمهنية اليوم؟", "أهلاً وسهلاً! أنا منصة التوجيه التعليمي والمهني. كيف أساعدك؟", "مرحباً بك! أنا منصة التوجيه التعليمي والمهني. ما الذي تحتاج مساعدة فيه؟"],
                "en": ["Hello! I'm your AI-powered Education and Career Guidance Platform. How can I help you with your educational and career journey today?", "Hi there! I'm your Education and Career Guidance Platform. What can I do for you?", "Welcome! I'm your AI-powered Education and Career Guidance Platform. How may I assist you?"]
            },
            "programming": {
                "ar": [
                    "لتعلم البرمجة، أنصحك بالبدء بلغة Python لأنها سهلة التعلم ومتعددة الاستخدامات. يمكنك استخدام موارد مثل Codecademy أو freeCodeCamp أو Python.org.",
                    "البرمجة مهارة رائعة! ابدأ بـ Python ثم تعلم HTML/CSS و JavaScript للويب. استخدم مواقع مثل freeCodeCamp أو Codecademy.",
                    "لتعلم البرمجة: 1) اختر لغة مثل Python 2) ابدأ بدورة على Codecademy 3) مارس ببناء مشاريع صغيرة 4) انضم لمجتمعات المبرمجين."
                ],
                "en": [
                    "To learn programming, I recommend starting with Python as it's beginner-friendly. Use resources like Codecademy, freeCodeCamp, or Python.org.",
                    "Programming is a great skill! Start with Python, then learn HTML/CSS and JavaScript for web development. Try freeCodeCamp or Codecademy.",
                    "To learn programming: 1) Choose a language like Python 2) Start with Codecademy 3) Practice by building small projects 4) Join coding communities."
                ]
            },
            "study_plan": {
                "ar": [
                    "يمكنني مساعدتك في إنشاء خطة دراسية. ما الموضوع الذي تريد دراسته؟ كم ساعة في اليوم متاحة لديك؟",
                    "لإنشاء خطة دراسية فعالة: حدد هدفك، قسم المادة لأجزاء صغيرة، خصص وقتاً يومياً، راجع بانتظام.",
                    "خطة دراسية جيدة تحتاج: أهداف واضحة، جدول زمني واقعي، فترات راحة، ومراجعة دورية."
                ],
                "en": [
                    "I can help you create a study plan. What subject would you like to study? How many hours per day do you have available?",
                    "For an effective study plan: set clear goals, break material into small parts, allocate daily time, review regularly.",
                    "A good study plan needs: clear objectives, realistic schedule, breaks, and regular reviews."
                ]
            },
            "question": {
                "ar": [
                    "هذا سؤال جيد! للأسف أنا مساعد بسيط. للحصول على إجابة مفصلة، أنصحك بتثبيت Ollama (مجاني) أو استخدام OpenAI.",
                    "أفهم سؤالك. أنا حالياً أستخدم نظام بسيط. للحصول على ردود ذكية، يمكنك تثبيت Ollama من https://ollama.ai",
                    "شكراً لسؤالك! للردود الأفضل، يمكنك: 1) تثبيت Ollama (مجاني) 2) أو استخدام OpenAI API."
                ],
                "en": [
                    "That's a good question! Unfortunately, I'm a simple assistant. For detailed answers, I recommend installing Ollama (free) or using OpenAI.",
                    "I understand your question. I'm currently using a simple system. For smart responses, you can install Ollama from https://ollama.ai",
                    "Thanks for your question! For better responses, you can: 1) Install Ollama (free) 2) Or use OpenAI API."
                ]
            },
            "default": {
                "ar": [
                    "شكراً لسؤالك! أنا مساعد تعليمي بسيط. للحصول على ردود أكثر ذكاءً وتفصيلاً، يمكنك تثبيت Ollama (مجاني تماماً) من https://ollama.ai",
                    "أفهم أنك تريد مساعدة. حالياً أستخدم نظام بسيط. للردود الأفضل، أنصح بتثبيت Ollama أو استخدام OpenAI.",
                    "شكراً! أنا مساعد بسيط. للردود الذكية: 1) ثبّت Ollama (مجاني) 2) أو استخدم OpenAI API."
                ],
                "en": [
                    "Thank you for your question! I'm a simple educational assistant. For smarter, detailed responses, you can install Ollama (completely free) from https://ollama.ai",
                    "I understand you need help. I'm currently using a simple system. For better responses, I recommend installing Ollama or using OpenAI.",
                    "Thanks! I'm a simple assistant. For smart responses: 1) Install Ollama (free) 2) Or use OpenAI API."
                ]
            }
        }
    
    def generate(self, prompt: str, system_message: str = None, 
                 temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Generate simple rule-based response with better understanding"""
        import random
        
        prompt_lower = prompt.lower().strip()
        prompt_original = prompt.strip()
        
        # Detect language
        is_arabic = any(ord(c) >= 0x0600 and ord(c) <= 0x06FF for c in prompt)
        lang = "ar" if is_arabic else "en"
        
        # Remove common punctuation for better matching
        prompt_clean = prompt_lower.replace("?", "").replace("!", "").replace(".", "").replace("،", "").replace(",", "").strip()
        
        # Extract key words from prompt for personalized response
        words = prompt_clean.split()
        
        # Check if it's a greeting (HIGHEST PRIORITY - but be more specific!)
        # Only match if it's clearly a greeting, not a question about something else
        greeting_phrases_ar = ["صباح الخير", "مساء الخير", "صباح النور", "مساء النور"]
        greeting_phrases_en = ["good morning", "good afternoon", "good evening", "good night"]
        
        greeting_words_ar = ["مرحبا", "مرحباً", "أهلا", "أهلاً", "سلام", "السلام"]
        greeting_words_en = ["hello", "hi", "hey", "greetings"]
        
        is_greeting = False
        
        # Check for full greeting phrases first
        for phrase in greeting_phrases_ar + greeting_phrases_en:
            if phrase in prompt_clean:
                is_greeting = True
                break
        
        # If not a phrase, check for greeting words BUT only if:
        # 1. Message is very short (3 words or less)
        # 2. AND doesn't contain question words or other keywords
        if not is_greeting:
            has_greeting_word = any(word in prompt_clean for word in greeting_words_ar + greeting_words_en)
            has_question_word = any(word in prompt_clean for word in ["كيف", "ماذا", "ما", "لماذا", "how", "what", "why", "when", "where"])
            has_other_keywords = any(word in prompt_clean for word in ["برمجة", "تعلم", "programming", "learn", "study", "خطة", "plan"])
            
            # Only treat as greeting if it's short AND has greeting word AND no question/other keywords
            if has_greeting_word and len(words) <= 3 and not has_question_word and not has_other_keywords:
                is_greeting = True
        
        if is_greeting:
            category = "greeting"
            available_responses = self.responses[category][lang]
            # Avoid repeating the same response
            if len(self.response_history) > 0:
                available_responses = [r for r in available_responses if r not in self.response_history[-3:]]
            if not available_responses:
                available_responses = self.responses[category][lang]
            response = random.choice(available_responses)
            self.response_history.append(response)
            if len(self.response_history) > 10:
                self.response_history.pop(0)
            return response
        
        # Check for programming-related questions
        # Use more specific keywords to avoid false matches
        programming_keywords_ar = ["برمجة", "برمج", "كود", "كودينج", "برنامج", "مطور", "python", "java", "javascript", "html", "css", "c++", "c#"]
        programming_keywords_en = ["programming", "code", "coding", "developer", "python", "java", "javascript", "html", "css", "program", "software", "app"]
        
        # Check for programming - be more inclusive and accurate
        has_programming = False
        
        # Check the full prompt for programming context
        prompt_full = prompt_original.lower()
        
        # Direct programming keywords (highest priority)
        programming_direct = ["برمجة", "برمج", "كود", "كودينج", "programming", "code", "coding"]
        if any(keyword in prompt_clean for keyword in programming_direct):
            has_programming = True
        
        # "تعلم" + "البرمجة" or "برمجة" (common pattern: "كيف أتعلم البرمجة")
        if not has_programming:
            if "تعلم" in prompt_clean:
                if "البرمجة" in prompt_clean or "برمجة" in prompt_clean:
                    has_programming = True
                elif any(keyword in prompt_clean for keyword in ["python", "java", "javascript", "html", "css", "برنامج", "كود"]):
                    has_programming = True
        
        # Programming languages alone
        if not has_programming:
            if any(keyword in prompt_clean for keyword in ["python", "java", "javascript", "html", "css", "c++", "c#"]):
                has_programming = True
        
        if has_programming:
            category = "programming"
            available_responses = self.responses[category][lang]
            # Avoid repeating the same response
            if len(self.response_history) > 0:
                available_responses = [r for r in available_responses if r not in self.response_history[-3:]]
            if not available_responses:
                available_responses = self.responses[category][lang]
            base_response = random.choice(available_responses)
            # Add personalized touch
            if lang == "ar":
                response = f"بخصوص سؤالك عن البرمجة: {base_response}"
            else:
                response = f"Regarding your programming question: {base_response}"
            self.response_history.append(response)
            if len(self.response_history) > 10:
                self.response_history.pop(0)
            return response
        
        # Check for study plan questions
        # More specific - avoid matching "تعلم" alone (too generic)
        study_keywords_ar = ["خطة دراسية", "خطة", "توصيات تعليمية", "توصيات", "مذاكرة", "كورس", "دورة", "مادة", "موضوع", "تعليم"]
        study_keywords_en = ["study plan", "plan", "recommendations", "course", "curriculum", "schedule", "education", "subject", "topic"]
        
        # Check for study-related phrases (only if not programming)
        has_study = False
        if not has_programming:  # Don't match if it's about programming
            if any(phrase in prompt_clean for phrase in ["خطة دراسية", "توصيات تعليمية", "توصيات", "study plan", "recommendations"]):
                has_study = True
            elif any(keyword in prompt_clean for keyword in ["خطة", "كورس", "دورة", "مادة", "plan", "course", "curriculum"]):
                has_study = True
        
        if has_study:
            category = "study_plan"
            available_responses = self.responses[category][lang]
            # Avoid repeating the same response
            if len(self.response_history) > 0:
                available_responses = [r for r in available_responses if r not in self.response_history[-3:]]
            if not available_responses:
                available_responses = self.responses[category][lang]
            base_response = random.choice(available_responses)
            # Extract subject if mentioned (avoid system message text)
            prompt_for_display = prompt_original
            # Remove common system message phrases
            system_phrases = ["you are", "you're", "أنت", "أنت مساعد"]
            for phrase in system_phrases:
                if phrase.lower() in prompt_for_display.lower():
                    # Extract only user's actual question
                    parts = prompt_for_display.split(phrase)
                    if len(parts) > 1:
                        prompt_for_display = parts[-1].strip()
            
            if lang == "ar":
                # Use shorter preview for Arabic
                preview = prompt_for_display[:25] if len(prompt_for_display) > 25 else prompt_for_display
                response = f"بخصوص '{preview}'... {base_response}"
            else:
                preview = prompt_for_display[:30] if len(prompt_for_display) > 30 else prompt_for_display
                response = f"Regarding '{preview}'... {base_response}"
            self.response_history.append(response)
            if len(self.response_history) > 10:
                self.response_history.pop(0)
            return response
        
        # Check if it's a general question (only if not already categorized)
        # Don't check this if we already matched programming or study
        question_words_ar = ["كيف", "ماذا", "ما", "لماذا", "متى", "أين", "من", "هل", "أي"]
        question_words_en = ["how", "what", "why", "when", "where", "who", "which", "can", "should", "will", "do", "does"]
        
        is_question = False
        if not has_programming and not has_study:  # Only if not already categorized
            is_question = any(word in prompt_clean for word in question_words_ar + question_words_en) or "?" in prompt
        
        # Create personalized response based on prompt content
        if is_question:
            category = "question"
            available_responses = self.responses[category][lang]
            # Avoid repeating the same response
            if len(self.response_history) > 0:
                available_responses = [r for r in available_responses if r not in self.response_history[-3:]]
            if not available_responses:
                available_responses = self.responses[category][lang]
            base_response = random.choice(available_responses)
            # Add context from the question
            if lang == "ar":
                # Extract first few words of the question
                question_preview = " ".join(words[:5]) if len(words) > 5 else prompt_clean[:40]
                response = f"بخصوص سؤالك '{question_preview}...' {base_response}"
            else:
                question_preview = " ".join(words[:5]) if len(words) > 5 else prompt_clean[:40]
                response = f"Regarding your question '{question_preview}...' {base_response}"
            self.response_history.append(response)
            if len(self.response_history) > 10:
                self.response_history.pop(0)
            return response
        
        # Default response with personalized touch
        category = "default"
        available_responses = self.responses[category][lang]
        # Avoid repeating the same response
        if len(self.response_history) > 0:
            available_responses = [r for r in available_responses if r not in self.response_history[-3:]]
        if not available_responses:
            available_responses = self.responses[category][lang]
        base_response = random.choice(available_responses)
        
        if lang == "ar":
            # Try to extract topic from prompt
            if len(words) > 0:
                topic = words[0] if len(words[0]) > 3 else " ".join(words[:2])
                response = f"شكراً لسؤالك عن '{topic}'. {base_response}"
            else:
                response = base_response
        else:
            if len(words) > 0:
                topic = words[0] if len(words[0]) > 3 else " ".join(words[:2])
                response = f"Thanks for asking about '{topic}'. {base_response}"
            else:
                response = base_response
        
        self.response_history.append(response)
        if len(self.response_history) > 10:
            self.response_history.pop(0)
        return response

def get_llm_provider() -> LLMProvider:
    """
    Get the appropriate LLM provider based on configuration
    
    Priority:
    1. Ollama (if available and configured) - FREE & LOCAL
    2. OpenAI (if API key configured) - PAID
    3. Hugging Face (if configured) - FREE TIER
    4. Simple Rule-Based (fallback, always works) - FREE
    """
    llm_provider = settings.LLM_PROVIDER
    
    # Check for Ollama first (free, local, best option)
    if llm_provider == "ollama" or (not llm_provider and not settings.LLM_API_KEY):
        try:
            # Test if Ollama is available
            response = requests.get(f"{settings.OLLAMA_URL}/api/tags", timeout=2)
            if response.status_code == 200:
                # Check if the specified model exists, if not, use first available
                models_data = response.json()
                available_models = [m.get("name", "") for m in models_data.get("models", [])]
                
                model_to_use = settings.OLLAMA_MODEL
                if available_models:
                    # If specified model not found, use first available model
                    if model_to_use not in available_models:
                        model_to_use = available_models[0]
                        print(f"⚠️ النموذج '{settings.OLLAMA_MODEL}' غير موجود. استخدام '{model_to_use}' بدلاً منه")
                        print(f"💡 لتغيير النموذج، أضف OLLAMA_MODEL={model_to_use} في ملف .env")
                    else:
                        print(f"✅ Using Ollama with model: {model_to_use}")
                else:
                    print(f"⚠️ لا توجد نماذج مثبتة في Ollama")
                    print(f"💡 قم بتحميل نموذج: ollama pull {model_to_use}")
                    return OllamaProvider(model=model_to_use, base_url=settings.OLLAMA_URL)
                
                return OllamaProvider(model=model_to_use, base_url=settings.OLLAMA_URL)
        except:
            pass  # Ollama not available, continue to next option
    
    # Check for Hugging Face
    if llm_provider == "huggingface" or (llm_provider == "" and settings.HUGGINGFACE_API_KEY):
        print("✅ Using Hugging Face")
        return HuggingFaceProvider(model=settings.HUGGINGFACE_MODEL, api_key=settings.HUGGINGFACE_API_KEY)
    
    # Check for OpenAI
    if llm_provider == "openai" or (llm_provider == "" and settings.LLM_API_KEY):
        print("✅ Using OpenAI")
        return OpenAIProvider(api_key=settings.LLM_API_KEY, model=settings.LLM_MODEL)
    
    # Fallback to simple rule-based (always works, completely free)
    print("✅ Using Simple Rule-Based Provider (Free, no setup needed)")
    return SimpleRuleBasedProvider()


"""
Translation Integration
Responsible Developer: Hania Lotfy
Week 5-6: Translation integration
"""

from typing import Optional, Dict

try:
    from googletrans import Translator as GoogleTranslator
    GOOGLETRANS_AVAILABLE = True
except ImportError:
    GOOGLETRANS_AVAILABLE = False
    print("Warning: googletrans not available. Install with: pip install googletrans==4.0.0rc1")

class Translator:
    """
    Handles translation between Arabic and English
    """
    
    def __init__(self):
        """Initialize translator"""
        if GOOGLETRANS_AVAILABLE:
            try:
                self.translator = GoogleTranslator()
            except Exception as e:
                print(f"Warning: Could not initialize Google Translator: {e}")
                self.translator = None
        else:
            self.translator = None
    
    def translate(self, text: str, target_lang: str = "en", source_lang: Optional[str] = None) -> Dict:
        """
        Translate text to target language
        
        Args:
            text: Text to translate
            target_lang: Target language code ('ar' or 'en')
            source_lang: Source language code (optional, auto-detect if not provided)
            
        Returns:
            Dictionary with translated text and metadata
        """
        if not self.translator:
            return {
                "original": text,
                "translated": text,
                "source_lang": source_lang or "unknown",
                "target_lang": target_lang,
                "success": False,
                "error": "Translator not available"
            }
        
        try:
            # Convert language codes
            target_code = "ar" if target_lang == "ar" else "en"
            source_code = None
            if source_lang:
                source_code = "ar" if source_lang == "ar" else "en"
            
            result = self.translator.translate(
                text,
                dest=target_code,
                src=source_code
            )
            
            return {
                "original": text,
                "translated": result.text,
                "source_lang": result.src,
                "target_lang": target_code,
                "confidence": getattr(result, 'confidence', None),
                "success": True
            }
        except Exception as e:
            return {
                "original": text,
                "translated": text,
                "source_lang": source_lang or "unknown",
                "target_lang": target_lang,
                "success": False,
                "error": str(e)
            }
    
    def translate_to_arabic(self, text: str, source_lang: Optional[str] = None) -> str:
        """
        Translate text to Arabic
        
        Args:
            text: Text to translate
            source_lang: Source language (optional)
            
        Returns:
            Translated text in Arabic
        """
        result = self.translate(text, target_lang="ar", source_lang=source_lang)
        return result["translated"]
    
    def translate_to_english(self, text: str, source_lang: Optional[str] = None) -> str:
        """
        Translate text to English
        
        Args:
            text: Text to translate
            source_lang: Source language (optional)
            
        Returns:
            Translated text in English
        """
        result = self.translate(text, target_lang="en", source_lang=source_lang)
        return result["translated"]
    
    def translate_batch(self, texts: list, target_lang: str = "en", 
                       source_lang: Optional[str] = None) -> list:
        """
        Translate multiple texts
        
        Args:
            texts: List of texts to translate
            target_lang: Target language code
            source_lang: Source language code (optional)
            
        Returns:
            List of translated texts
        """
        return [self.translate(text, target_lang, source_lang)["translated"] 
                for text in texts]


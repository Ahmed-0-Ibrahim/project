"""
FastAPI Application
Responsible Developer: Yousef Mohamed
Week 5-6: API integration and deployment
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import uuid
import os
import logging

# Suppress Flask development server warning
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

from src.conversation.manager import ConversationManager
from src.rag.rag_engine import RAGEngine
from src.optimization.optimizer import ResponseOptimizer
from src.content.generator import ContentGenerator
from src.evaluation.evaluator import ModelEvaluator
from src.language.detector import LanguageDetector
from src.language.translator import Translator
from src.config import settings

def create_app():
    """Create and configure Flask application"""
    # Get the directory of this file
    template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
    static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
    
    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    CORS(app)
    
    # Initialize components
    conversation_manager = ConversationManager()
    rag_engine = RAGEngine()
    response_optimizer = ResponseOptimizer()
    content_generator = ContentGenerator()
    model_evaluator = ModelEvaluator()
    language_detector = LanguageDetector()
    translator = Translator()
    
    @app.route('/')
    def index():
        """Serve the chat interface"""
        return render_template('index.html')
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            "status": "healthy",
            "service": "AI-powered Education and Career Guidance Platform"
        })
    
    @app.route('/api/conversation/start', methods=['POST'])
    def start_conversation():
        """Start a new conversation"""
        try:
            data = request.get_json() or {}
            language = data.get('language', settings.DEFAULT_LANGUAGE)
            conversation_id = str(uuid.uuid4())
            
            result = conversation_manager.start_conversation(conversation_id, language)
            
            return jsonify({
                "success": True,
                "data": result
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/conversation/message', methods=['POST'])
    def send_message():
        """Send a message in a conversation"""
        try:
            data = request.get_json() or {}
            conversation_id = data.get('conversation_id')
            message = data.get('message')
            
            if not conversation_id or not message:
                return jsonify({
                    "success": False,
                    "error": "conversation_id and message are required"
                }), 400
            
            # Detect language
            language = language_detector.detect(message)
            
            # Process message
            process_result = conversation_manager.process_message(
                conversation_id, message, language
            )
            
            # Retrieve relevant context using RAG
            context = rag_engine.retrieve(message)
            
            # Generate response using RAG
            response = rag_engine.generate(
                query=message,
                context=context,
                conversation_history=process_result.get('history', [])
            )
            
            # Optimize response
            optimization_result = response_optimizer.optimize(
                response,
                context={"language": language, "state": process_result.get("state")}
            )
            
            optimized_response = optimization_result["optimized"]
            
            # Add response to conversation memory
            conversation_manager.memory.add_message(
                conversation_id,
                "assistant",
                optimized_response,
                {"language": language}
            )
            
            return jsonify({
                "success": True,
                "data": {
                    "conversation_id": conversation_id,
                    "response": optimized_response,
                    "language": language,
                    "state": process_result.get("state"),
                    "optimization": optimization_result
                }
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/content/recommendations', methods=['POST'])
    def get_recommendations():
        """Generate educational recommendations"""
        try:
            data = request.get_json() or {}
            user_profile = data.get('user_profile', {})
            preferences = data.get('preferences', {})
            
            recommendations = content_generator.generate_recommendation(
                user_profile, preferences
            )
            
            return jsonify({
                "success": True,
                "data": recommendations
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/content/study-plan', methods=['POST'])
    def generate_study_plan():
        """Generate study plan"""
        try:
            data = request.get_json() or {}
            subject = data.get('subject')
            duration_days = data.get('duration_days', 30)
            level = data.get('level', 'beginner')
            hours_per_day = data.get('hours_per_day', 2.0)
            
            if not subject:
                return jsonify({
                    "success": False,
                    "error": "subject is required"
                }), 400
            
            study_plan = content_generator.generate_study_plan(
                subject, duration_days, level, hours_per_day
            )
            
            return jsonify({
                "success": True,
                "data": study_plan
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/language/detect', methods=['POST'])
    def detect_language():
        """Detect language of text"""
        try:
            data = request.get_json() or {}
            text = data.get('text')
            
            if not text:
                return jsonify({
                    "success": False,
                    "error": "text is required"
                }), 400
            
            language = language_detector.detect(text)
            
            return jsonify({
                "success": True,
                "data": {
                    "text": text,
                    "language": language
                }
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/language/translate', methods=['POST'])
    def translate_text():
        """Translate text"""
        try:
            data = request.get_json() or {}
            text = data.get('text')
            target_lang = data.get('target_lang', 'en')
            source_lang = data.get('source_lang')
            
            if not text:
                return jsonify({
                    "success": False,
                    "error": "text is required"
                }), 400
            
            result = translator.translate(text, target_lang, source_lang)
            
            return jsonify({
                "success": True,
                "data": result
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    @app.route('/api/evaluation/evaluate', methods=['POST'])
    def evaluate_response():
        """Evaluate response quality"""
        try:
            data = request.get_json() or {}
            reference = data.get('reference')
            candidate = data.get('candidate')
            context = data.get('context', {})
            
            if not reference or not candidate:
                return jsonify({
                    "success": False,
                    "error": "reference and candidate are required"
                }), 400
            
            evaluation = model_evaluator.evaluate_response(reference, candidate, context)
            
            return jsonify({
                "success": True,
                "data": evaluation
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    return app


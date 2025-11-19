# AI-powered Education and Career Guidance Platform

منصة ذكية للتوجيه التعليمي والمهني مدعومة بالذكاء الاصطناعي

A comprehensive AI-powered platform for education and career guidance, built with Large Language Models (LLMs), featuring conversation management, RAG (Retrieval-Augmented Generation), response optimization, content generation, evaluation metrics, and multi-language support.

## Team Members

### LLM Team

1. **Yousef Mohamed** (LLM Developer)
   - Email: yousef240103017@sut.edu.eg
   - Major: Network & Cybersecurity
   - Responsibilities: Conversation Flow Management, Response Optimization, Integration & Deployment

2. **Rahma Mohamed** (Lead LLM Developer)
   - Email: rahma230105941@sut.edu.eg
   - Major: Computer Science
   - Responsibilities: Chatbot Development, Prompt Engineering, RAG Implementation

3. **Hania Lotfy** (LLM Developer)
   - Email: hania240101555@sut.edu.eg
   - Major: Computer Science
   - Responsibilities: Content Generation, Model Evaluation, Multi-language Support

## Features

### 1. Conversation Management (Yousef - Week 1-2)
- Multi-turn dialogue handling
- Conversation memory and history
- Context switching
- State management

### 2. RAG System (Rahma - Week 5-6)
- Retrieval-Augmented Generation
- Vector database integration (Pinecone/Weaviate)
- Semantic search

### 3. Response Optimization (Yousef - Week 3-4)
- Response filtering and validation
- Quality optimization
- A/B testing for prompts
- Safety checks

### 4. Content Generation (Hania - Week 1-2)
- Personalized educational recommendations
- Study plan generation
- Guidance text generation

### 5. Model Evaluation (Hania - Week 3-4)
- BLEU, ROUGE, BERTScore metrics
- A/B testing framework
- User satisfaction analysis

### 6. Multi-language Support (Hania - Week 5-6)
- Arabic and English support
- Language detection
- Translation integration

## Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd project
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Download NLTK data** (for evaluation metrics)
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

5. **Set environment variables**
Create a `.env` file:
```env
OPENAI_API_KEY=your_openai_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_ENVIRONMENT=your_pinecone_environment
PINECONE_INDEX_NAME=educational-kb
VECTOR_DB_TYPE=pinecone  # or weaviate
DEFAULT_LANGUAGE=ar
DEBUG=True
```

## Usage / الاستخدام

### Quick Start / البدء السريع

#### طريقة 1: واجهة GUI (الأسهل) / Method 1: GUI Interface (Easiest)
```bash
python main.py
# أو
python main.py --mode gui
```

#### طريقة 2: API Server فقط / Method 2: API Server Only
```bash
python main.py --mode api
```

The API will be available at `http://localhost:8000`

**📖 للدليل الكامل مع جميع التفاصيل والأمثلة، راجع [DOCUMENTATION.md](DOCUMENTATION.md)**

### API Endpoints

#### Health Check
```bash
GET /health
```

#### Start Conversation
```bash
POST /api/conversation/start
Content-Type: application/json

{
  "language": "ar"
}
```

#### Send Message
```bash
POST /api/conversation/message
Content-Type: application/json

{
  "conversation_id": "uuid",
  "message": "مرحباً، كيف يمكنني تعلم البرمجة؟"
}
```

#### Get Recommendations
```bash
POST /api/content/recommendations
Content-Type: application/json

{
  "user_profile": {
    "user_id": "user123",
    "interests": ["programming", "AI"],
    "level": "beginner",
    "goals": ["learn Python", "build projects"]
  }
}
```

#### Generate Study Plan
```bash
POST /api/content/study-plan
Content-Type: application/json

{
  "subject": "Python Programming",
  "duration_days": 30,
  "level": "beginner",
  "hours_per_day": 2.0
}
```

#### Detect Language
```bash
POST /api/language/detect
Content-Type: application/json

{
  "text": "مرحباً، كيف حالك؟"
}
```

#### Translate Text
```bash
POST /api/language/translate
Content-Type: application/json

{
  "text": "Hello, how are you?",
  "target_lang": "ar",
  "source_lang": "en"
}
```

#### Evaluate Response
```bash
POST /api/evaluation/evaluate
Content-Type: application/json

{
  "reference": "Reference answer",
  "candidate": "Generated answer",
  "context": {}
}
```

## Project Structure

```
project/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # Project documentation
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration settings
│   ├── api/
│   │   ├── __init__.py
│   │   └── app.py         # Flask API application
│   ├── conversation/
│   │   ├── __init__.py
│   │   ├── manager.py     # Conversation flow manager
│   │   └── memory.py      # Conversation memory
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── rag_engine.py  # RAG implementation
│   │   └── vector_store.py # Vector database integration
│   ├── optimization/
│   │   ├── __init__.py
│   │   ├── optimizer.py   # Response optimization
│   │   └── validator.py   # Response validation
│   ├── content/
│   │   ├── __init__.py
│   │   └── generator.py   # Content generation
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── evaluator.py   # Model evaluation
│   │   └── metrics.py     # Evaluation metrics
│   └── language/
│       ├── __init__.py
│       ├── detector.py    # Language detection
│       └── translator.py  # Translation
```

## Development Timeline

### Week 1-2
- ✅ Conversation flow design and dialogue management (Yousef)
- ✅ Content generation pipeline (Hania)
- ✅ Base model selection and preparation (Rahma)

### Week 3-4
- ✅ Response optimization strategies (Yousef)
- ✅ Evaluation metrics implementation (Hania)
- ✅ Fine-tuning on dataset (Rahma)

### Week 5-6
- ✅ RAG implementation (Rahma)
- ✅ Multi-language support (Hania)
- ✅ API integration and deployment (Yousef)

### Week 7-8
- Performance monitoring and optimization
- Testing and integration
- Improvements and refinements

## Configuration

Key configuration options in `src/config.py`:

- `LLM_MODEL`: LLM model to use (default: gpt-3.5-turbo)
- `VECTOR_DB_TYPE`: Vector database type (pinecone/weaviate)
- `MAX_CONVERSATION_HISTORY`: Maximum conversation turns to keep
- `DEFAULT_LANGUAGE`: Default language (ar/en)
- `ENABLE_EVALUATION`: Enable evaluation metrics

## Notes

- Ensure you have API keys for OpenAI, Pinecone/Weaviate before running
- Some features require additional setup (vector database, NLTK data)
- Translation feature uses Google Translate API (may require internet)
- Evaluation metrics may take time to compute for large datasets

## License

This project is developed for educational purposes.

## Contact

For questions or issues, please contact the team members via their emails listed above.


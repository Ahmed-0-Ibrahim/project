# 📚 دليل المستخدم - User Guide
# AI-powered Education and Career Guidance Platform
# منصة التوجيه التعليمي والمهني المدعومة بالذكاء الاصطناعي

---

## 📋 نظرة عامة / Overview

منصة ذكية للتوجيه التعليمي والمهني تدعم اللغة العربية والإنجليزية. تستخدم تقنيات الذكاء الاصطناعي لتقديم إجابات دقيقة ومفيدة.

An intelligent platform for educational and career guidance supporting Arabic and English languages. Uses AI technologies to provide accurate and helpful responses.

---

## ✨ المميزات الرئيسية / Key Features

### 🌐 دعم متعدد اللغات / Multilingual Support
- ✅ **العربية والإنجليزية** - Arabic and English
- ✅ **كشف تلقائي للغة** - Automatic language detection
- ✅ **ردود ذكية بنفس اللغة** - Smart responses in the same language

### 🤖 دعم عدة موديلات LLM / Multiple LLM Support
- ✅ **Ollama** (مجاني ومحلي) - Free & Local
- ✅ **OpenAI** (مدفوع) - Paid
- ✅ **Hugging Face** (مجاني) - Free tier
- ✅ **Simple Rule-Based** (احتياطي مجاني) - Free fallback

### 💬 واجهة مستخدم سهلة / Easy User Interface
- ✅ **واجهة GUI بتقنية Tkinter** - Tkinter GUI interface
- ✅ **واجهة ويب** - Web interface
- ✅ **API للاستخدام البرمجي** - API for programmatic use

### 🎯 ميزات متقدمة / Advanced Features
- ✅ **إدارة المحادثات** - Conversation management
- ✅ **RAG (Retrieval-Augmented Generation)** - RAG technology
- ✅ **تحسين الاستجابات** - Response optimization
- ✅ **توليد المحتوى** - Content generation
- ✅ **تقييم النماذج** - Model evaluation

---

## 🚀 طريقة التشغيل / How to Run

### المتطلبات / Requirements

1. **Python 3.8+** - Python 3.8 أو أحدث
2. **المكتبات المطلوبة** - Required libraries (سيتم تثبيتها تلقائياً)

### التثبيت / Installation

#### 1. تثبيت المكتبات / Install Libraries

```bash
# Windows
python -m pip install -r requirements.txt

# أو استخدام المسار الكامل
C:/Users/ONE/AppData/Local/Programs/Python/Python314/python.exe -m pip install -r requirements.txt
```

#### 2. إعداد Ollama (اختياري - للحصول على LLM مجاني) / Setup Ollama (Optional - for free LLM)

إذا كنت تريد استخدام Ollama (مجاني ومحلي):

1. **تحميل وتثبيت Ollama:**
   - اذهب إلى: https://ollama.ai
   - حمّل وثبّت Ollama

2. **تشغيل Ollama:**
   ```bash
   ollama serve
   ```

3. **تحميل موديل:**
   ```bash
   ollama pull gemma3:1b
   ```

4. **إعداد ملف `.env` (اختياري):**
   ```env
   LLM_PROVIDER=ollama
   OLLAMA_MODEL=gemma3:1b
   OLLAMA_URL=http://localhost:11434
   ```

#### 3. إعداد OpenAI (اختياري - مدفوع) / Setup OpenAI (Optional - Paid)

إذا كنت تريد استخدام OpenAI:

1. **الحصول على API Key:**
   - اذهب إلى: https://platform.openai.com
   - أنشئ حساب واحصل على API Key

2. **إعداد ملف `.env`:**
   ```env
   LLM_PROVIDER=openai
   OPENAI_API_KEY=your_api_key_here
   LLM_MODEL=gpt-3.5-turbo
   ```

---

## 🎮 طرق التشغيل / Running Methods

### الطريقة 1: واجهة GUI (الأسهل) / Method 1: GUI Interface (Easiest)

#### باستخدام ملف batch (Windows):
```bash
run_gui.bat
```

#### أو مباشرة:
```bash
python main.py
# أو
python main.py --mode gui
```

**ماذا سيحدث:**
- ✅ سيتم تشغيل API Server في الخلفية تلقائياً
- ✅ ستفتح نافذة GUI
- ✅ يمكنك البدء في المحادثة مباشرة

### الطريقة 2: API Server فقط / Method 2: API Server Only

#### باستخدام ملف batch (Windows):
```bash
run_api.bat
```

#### أو مباشرة:
```bash
python main.py --mode api
```

**ماذا سيحدث:**
- ✅ سيتم تشغيل API Server على `http://localhost:8000`
- ✅ يمكنك استخدام API endpoints
- ✅ يمكنك فتح الواجهة الويب من المتصفح: `http://localhost:8000`

### الطريقة 3: استخدام API مباشرة / Method 3: Direct API Usage

بعد تشغيل API Server، يمكنك استخدام الـ endpoints التالية:

#### 1. Health Check
```bash
GET http://localhost:8000/health
```

#### 2. بدء محادثة جديدة / Start New Conversation
```bash
POST http://localhost:8000/api/conversation/start
Content-Type: application/json

{
  "language": "ar"
}
```

#### 3. إرسال رسالة / Send Message
```bash
POST http://localhost:8000/api/conversation/message
Content-Type: application/json

{
  "conversation_id": "uuid-from-start",
  "message": "مرحباً، كيف يمكنني تعلم البرمجة؟"
}
```

#### 4. الحصول على توصيات / Get Recommendations
```bash
POST http://localhost:8000/api/content/recommendations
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

#### 5. إنشاء خطة دراسية / Generate Study Plan
```bash
POST http://localhost:8000/api/content/study-plan
Content-Type: application/json

{
  "subject": "Python Programming",
  "duration_days": 30,
  "level": "beginner",
  "hours_per_day": 2.0
}
```

---

## 🎯 استخدام الواجهة / Using the Interface

### واجهة GUI (Tkinter) / GUI Interface

1. **تشغيل التطبيق:**
   ```bash
   python main.py
   ```

2. **الاستخدام:**
   - ✅ اكتب رسالتك في حقل الإدخال
   - ✅ اضغط "إرسال" أو Enter
   - ✅ يمكنك تغيير اللغة من الأزرار في الأعلى
   - ✅ استخدم الأزرار السريعة للأسئلة الشائعة

### واجهة الويب / Web Interface

1. **تشغيل API Server:**
   ```bash
   python main.py --mode api
   ```

2. **فتح المتصفح:**
   - اذهب إلى: `http://localhost:8000`
   - ستجد واجهة ويب كاملة

---

## ⚙️ الإعدادات / Configuration

### ملف `.env` / `.env` File

يمكنك إنشاء ملف `.env` في مجلد المشروع لتخصيص الإعدادات:

```env
# API Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=False

# LLM Configuration
LLM_PROVIDER=ollama  # ollama, openai, huggingface, or empty for auto
LLM_MODEL=gpt-3.5-turbo
OPENAI_API_KEY=your_key_here
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=1000

# Ollama Configuration (Free, Local)
OLLAMA_MODEL=gemma3:1b
OLLAMA_URL=http://localhost:11434

# Hugging Face Configuration (Free tier)
HUGGINGFACE_API_KEY=your_key_here
HUGGINGFACE_MODEL=microsoft/DialoGPT-medium

# Vector Database (Optional)
VECTOR_DB_TYPE=pinecone  # pinecone or weaviate
PINECONE_API_KEY=your_key_here
PINECONE_ENVIRONMENT=your_env
PINECONE_INDEX_NAME=educational-kb

# Language
DEFAULT_LANGUAGE=ar
```

---

## 🔧 استكشاف الأخطاء / Troubleshooting

### المشكلة: لا يمكن الاتصال بالخادم / Problem: Cannot connect to server

**الحل:**
- ✅ تأكد من تشغيل API Server
- ✅ تحقق من أن البورت 8000 متاح
- ✅ جرب إعادة التشغيل

### المشكلة: Ollama لا يعمل / Problem: Ollama not working

**الحل:**
- ✅ تأكد من تشغيل `ollama serve`
- ✅ تحقق من وجود الموديل: `ollama list`
- ✅ إذا لم يكن موجوداً: `ollama pull gemma3:1b`

### المشكلة: OpenAI لا يعمل / Problem: OpenAI not working

**الحل:**
- ✅ تحقق من صحة API Key
- ✅ تأكد من وجود رصيد في الحساب
- ✅ تحقق من إعدادات `.env`

### المشكلة: الواجهة لا تفتح / Problem: GUI doesn't open

**الحل:**
- ✅ تأكد من تثبيت Tkinter: `python -m pip install tk`
- ✅ تحقق من وجود Python 3.8+
- ✅ جرب تشغيل API mode بدلاً من GUI

---

## 📁 هيكل المشروع / Project Structure

```
project/
├── main.py                 # نقطة البداية الرئيسية
├── requirements.txt        # المكتبات المطلوبة
├── .env                    # الإعدادات (اختياري)
├── src/
│   ├── api/               # API endpoints
│   │   ├── app.py         # Flask application
│   │   └── templates/     # واجهة الويب
│   ├── gui/               # واجهة GUI
│   │   └── chat_gui.py    # Tkinter GUI
│   ├── llm/               # موديلات LLM
│   │   └── providers.py   # Ollama, OpenAI, etc.
│   ├── rag/               # RAG Engine
│   │   ├── rag_engine.py  # محرك RAG
│   │   └── vector_store.py # Vector database
│   ├── conversation/      # إدارة المحادثات
│   ├── content/           # توليد المحتوى
│   ├── evaluation/        # تقييم النماذج
│   ├── language/          # كشف اللغة والترجمة
│   └── optimization/      # تحسين الاستجابات
└── README.md              # ملف README
```

---

## 🎓 أمثلة الاستخدام / Usage Examples

### مثال 1: سؤال بالعربية / Example 1: Question in Arabic

**المستخدم:**
```
كيف يمكنني تعلم البرمجة؟
```

**الرد:**
```
لتعلم البرمجة، أنصحك بالبدء بلغة Python لأنها سهلة التعلم...
```

### مثال 2: سؤال بالإنجليزية / Example 2: Question in English

**User:**
```
How can I learn programming?
```

**Response:**
```
To learn programming, I recommend starting with Python as it's beginner-friendly...
```

### مثال 3: طلب خطة دراسية / Example 3: Request Study Plan

**المستخدم:**
```
أنشئ لي خطة دراسية لتعلم Python
```

**الرد:**
```
خطة دراسية لتعلم Python:
الأسبوع 1-2: أساسيات Python
الأسبوع 3-4: هياكل البيانات
...
```

---

## 📞 الدعم / Support

إذا واجهت أي مشاكل أو لديك أسئلة:

1. ✅ راجع قسم "استكشاف الأخطاء" أعلاه
2. ✅ تحقق من ملفات السجلات (logs)
3. ✅ تأكد من تثبيت جميع المكتبات المطلوبة

---

## 📝 ملاحظات مهمة / Important Notes

1. **الخصوصية:** جميع المحادثات محلية ولا يتم إرسالها لخوادم خارجية (إلا إذا استخدمت OpenAI)
2. **الأداء:** Ollama يعمل محلياً وقد يكون أبطأ قليلاً من OpenAI
3. **التكلفة:** Ollama مجاني تماماً، OpenAI مدفوع
4. **اللغة:** النظام يدعم العربية والإنجليزية تلقائياً

---

## 🎉 ابدأ الآن! / Start Now!

```bash
# الطريقة الأسهل - واجهة GUI
python main.py

# أو استخدام ملف batch
run_gui.bat
```

**استمتع باستخدام المنصة! 🚀**

---

**تم التطوير بواسطة:** AI-powered Education and Career Guidance Platform Team  
**الإصدار:** 1.0  
**التاريخ:** 2024


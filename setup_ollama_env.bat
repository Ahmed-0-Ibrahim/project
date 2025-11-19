@echo off
echo ========================================
echo إعداد Ollama مع التطبيق
echo ========================================
echo.

REM Check if .env exists
if not exist .env (
    echo إنشاء ملف .env...
    (
        echo # LLM Configuration - Ollama
        echo LLM_PROVIDER=ollama
        echo OLLAMA_MODEL=gemma3:1b
        echo OLLAMA_URL=http://localhost:11434
        echo.
        echo # Application Configuration
        echo HOST=0.0.0.0
        echo PORT=8000
        echo DEBUG=True
        echo.
        echo # Language Configuration
        echo DEFAULT_LANGUAGE=ar
    ) > .env
    echo ✅ تم إنشاء ملف .env
) else (
    echo ملف .env موجود بالفعل
    echo.
    echo يرجى إضافة السطور التالية إلى ملف .env:
    echo LLM_PROVIDER=ollama
    echo OLLAMA_MODEL=gemma3:1b
    echo OLLAMA_URL=http://localhost:11434
)

echo.
echo ========================================
echo الإعدادات المطلوبة في ملف .env:
echo ========================================
echo LLM_PROVIDER=ollama
echo OLLAMA_MODEL=gemma3:1b
echo OLLAMA_URL=http://localhost:11434
echo.
echo ========================================
echo بعد إضافة هذه الإعدادات، أعد تشغيل التطبيق:
echo python main.py
echo ========================================
pause


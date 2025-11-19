@echo off
echo ========================================
echo Ollama Setup for Educational Chatbot
echo ========================================
echo.

echo Step 1: Checking if Ollama is installed...
where ollama >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Ollama not found in PATH.
    echo Please make sure Ollama is installed and added to PATH.
    echo Or restart your terminal after installing Ollama.
    echo.
    pause
    exit /b 1
)

echo Ollama found!
echo.

echo Step 2: Checking installed models...
ollama list
echo.

echo Step 3: Downloading llama2 model (if not already installed)...
echo This may take a few minutes...
ollama pull llama2
echo.

echo Step 4: Testing Ollama...
ollama run llama2 "Hello, test"
echo.

echo ========================================
echo Setup complete!
echo ========================================
echo.
echo Now update your .env file with:
echo LLM_PROVIDER=ollama
echo OLLAMA_MODEL=llama2
echo.
pause


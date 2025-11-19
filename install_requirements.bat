@echo off
echo Installing required packages...
C:/Users/ONE/AppData/Local/Programs/Python/Python314/python.exe -m pip install flask flask-cors python-dotenv requests numpy openai
echo.
echo Installation complete!
echo.
echo Note: For full features, you may also want to install:
echo   - sentence-transformers (for embeddings)
echo   - nltk (for evaluation metrics)
echo   - Other packages from requirements.txt
echo.
echo Don't forget to set your OPENAI_API_KEY in .env file!
pause


@echo off
echo ========================================
echo    Queriosity - HVAC Training Engine
echo ========================================
echo.

REM Check if venv exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
call venv\Scripts\activate

REM Install dependencies if needed
echo Checking dependencies...
pip install -r requirements.txt -q

REM Check for .env file
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please create .env file with your OPENAI_API_KEY
    echo.
    copy .env.example .env
    echo Created .env from template. Please edit it with your API key.
    pause
    exit /b 1
)

echo.
echo Starting Queriosity...
echo Open your browser to: http://localhost:8501
echo Press Ctrl+C to stop the server
echo.

streamlit run app.py

pause

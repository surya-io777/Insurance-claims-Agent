@echo off
REM Insurance Claims Frontend - Run Script (Windows)

echo 🛡️  Starting Insurance Claims Frontend...

REM Check if .env exists
if not exist .env (
    echo ⚠️  .env file not found. Creating from template...
    copy .env.example .env
    echo 📝 Please edit .env with your configuration
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Run the application
echo 🚀 Starting FastAPI server...
echo 📍 Access the application at: http://localhost:8000
echo 🔑 Use any Agent ID to login (demo mode)
echo.

python main.py

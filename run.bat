@echo off
cd /d "%~dp0"
echo 🚀 Starting PixelCipher for Windows...
if not exist "venv" (
    echo ⚠️  Creating Virtual Environment...
    python -m venv venv
    call venv\Scripts\activate
    echo ⬇️  Installing Dependencies...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)
echo 🔥 Running Server...
python app.py
pause

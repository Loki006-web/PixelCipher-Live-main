#!/bin/bash
cd "$(dirname "$0")"
echo "🚀 Starting PixelCipher for Linux..."
if [ ! -d "venv" ]; then
    echo "⚠️  Creating Virtual Environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "⬇️  Installing Dependencies..."
    pip install -r requirements.txt
else
    source venv/bin/activate
fi
echo "🔥 Running Server..."
python app.py

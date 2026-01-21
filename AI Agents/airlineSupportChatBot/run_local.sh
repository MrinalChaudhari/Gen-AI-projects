#!/bin/bash

# Quick script to run the API locally without Docker

echo "=========================================="
echo "Airline Support API - Local Run"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from env.example..."
    cp env.example .env
    echo ""
    echo "⚠️  Please edit .env and add your OPENAI_API_KEY"
    echo "   Then run this script again."
    exit 1
fi

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3.11 or higher"
    exit 1
fi

echo "📦 Installing/updating dependencies..."
pip3 install -r requirements.txt --quiet

echo ""
echo "🚀 Starting API..."
echo "📍 API will be available at: http://localhost:8000"
echo "📚 API Docs will be at: http://localhost:8000/docs"
echo "🏥 Health Check: http://localhost:8000/health"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python3 api.py


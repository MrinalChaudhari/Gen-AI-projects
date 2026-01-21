#!/bin/bash

# Production deployment script for Airline Customer Support API

set -e

echo "=========================================="
echo "Airline Support API - Deployment Script"
echo "=========================================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from env.example..."
    cp env.example .env
    echo "✅ Please edit .env and add your OPENAI_API_KEY"
    exit 1
fi

# Check if OPENAI_API_KEY is set
if ! grep -q "OPENAI_API_KEY=.*[^your_openai_api_key_here]" .env; then
    echo "⚠️  Please set OPENAI_API_KEY in .env file"
    exit 1
fi

echo "Select deployment method:"
echo "1) Docker Compose (Recommended)"
echo "2) Docker Build & Run"
echo "3) Local Python (Development)"
echo "4) Build Docker Image Only"
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        echo ""
        echo "🚀 Deploying with Docker Compose..."
        docker-compose up --build -d
        echo ""
        echo "✅ API is running!"
        echo "📍 API URL: http://localhost:8000"
        echo "📚 API Docs: http://localhost:8000/docs"
        echo ""
        echo "View logs: docker-compose logs -f"
        echo "Stop: docker-compose down"
        ;;
    2)
        echo ""
        echo "🐳 Building Docker image..."
        docker build -t airline-support-api .
        echo ""
        echo "🚀 Running container..."
        docker run -d \
            --name airline-support-api \
            -p 8000:8000 \
            --env-file .env \
            airline-support-api
        echo ""
        echo "✅ API is running!"
        echo "📍 API URL: http://localhost:8000"
        echo "📚 API Docs: http://localhost:8000/docs"
        echo ""
        echo "View logs: docker logs -f airline-support-api"
        echo "Stop: docker stop airline-support-api"
        ;;
    3)
        echo ""
        echo "🐍 Installing dependencies..."
        pip install -r requirements.txt
        echo ""
        echo "🚀 Starting API locally..."
        python api.py
        ;;
    4)
        echo ""
        echo "🐳 Building Docker image..."
        docker build -t airline-support-api .
        echo ""
        echo "✅ Image built: airline-support-api"
        echo "Run with: docker run -p 8000:8000 --env-file .env airline-support-api"
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac


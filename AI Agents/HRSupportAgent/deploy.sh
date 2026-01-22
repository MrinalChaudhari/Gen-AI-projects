#!/bin/bash

# HR Support Agent Deployment Script
# This script helps deploy the agent to various platforms

set -e

echo "=========================================="
echo "HR Support Agent - Deployment Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo "Please create a .env file with required variables:"
    echo "  - OPENAI_API_KEY"
    echo "  - UNIFIED_API_KEY"
    echo "  - UNIFIED_WORKSPACE_ID"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to deploy with Docker
deploy_docker() {
    echo -e "${GREEN}Deploying with Docker...${NC}"
    
    if ! command_exists docker; then
        echo -e "${RED}Error: Docker is not installed${NC}"
        exit 1
    fi
    
    echo "Building Docker image..."
    docker build -t hr-support-api .
    
    echo "Starting container..."
    docker run -d \
        --name hr-support-api \
        -p 8000:8000 \
        --env-file .env \
        --restart unless-stopped \
        hr-support-api
    
    echo -e "${GREEN}✓ Container started on port 8000${NC}"
    echo "View logs: docker logs -f hr-support-api"
}

# Function to deploy with Docker Compose
deploy_docker_compose() {
    echo -e "${GREEN}Deploying with Docker Compose...${NC}"
    
    if ! command_exists docker-compose; then
        echo -e "${RED}Error: Docker Compose is not installed${NC}"
        exit 1
    fi
    
    echo "Starting services..."
    docker-compose up -d
    
    echo -e "${GREEN}✓ Services started${NC}"
    echo "View logs: docker-compose logs -f"
}

# Function to deploy to Heroku
deploy_heroku() {
    echo -e "${GREEN}Deploying to Heroku...${NC}"
    
    if ! command_exists heroku; then
        echo -e "${RED}Error: Heroku CLI is not installed${NC}"
        echo "Install from: https://devcenter.heroku.com/articles/heroku-cli"
        exit 1
    fi
    
    # Check if already logged in
    if ! heroku auth:whoami &>/dev/null; then
        echo "Please login to Heroku:"
        heroku login
    fi
    
    # Create app if it doesn't exist
    if ! heroku apps:info hr-support-api &>/dev/null; then
        echo "Creating Heroku app..."
        heroku create hr-support-api
    fi
    
    # Set environment variables
    echo "Setting environment variables..."
    source .env
    heroku config:set OPENAI_API_KEY="$OPENAI_API_KEY"
    heroku config:set UNIFIED_API_KEY="$UNIFIED_API_KEY"
    heroku config:set UNIFIED_WORKSPACE_ID="$UNIFIED_WORKSPACE_ID"
    heroku config:set ENVIRONMENT=production
    
    # Deploy
    echo "Deploying..."
    git push heroku main
    
    echo -e "${GREEN}✓ Deployed to Heroku${NC}"
    echo "View logs: heroku logs --tail"
}

# Function to build for production
build_production() {
    echo -e "${GREEN}Building for production...${NC}"
    
    # Check Python version
    python_version=$(python3 --version 2>&1 | awk '{print $2}')
    echo "Python version: $python_version"
    
    # Install dependencies
    echo "Installing dependencies..."
    pip install -r requirements.txt
    
    # Run tests
    echo "Running tests..."
    if [ -f test_api_simple.py ]; then
        python test_api_simple.py || echo -e "${YELLOW}Warning: Tests failed${NC}"
    fi
    
    echo -e "${GREEN}✓ Build complete${NC}"
}

# Main menu
echo "Select deployment method:"
echo "1) Docker"
echo "2) Docker Compose"
echo "3) Heroku"
echo "4) Build for production (local)"
echo "5) Exit"
echo ""
read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        deploy_docker
        ;;
    2)
        deploy_docker_compose
        ;;
    3)
        deploy_heroku
        ;;
    4)
        build_production
        ;;
    5)
        echo "Exiting..."
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}Deployment complete!${NC}"
echo ""
echo "Next steps:"
echo "  - Test the API: curl http://localhost:8000/health"
echo "  - View API docs: http://localhost:8000/docs"
echo "  - Check logs for any errors"


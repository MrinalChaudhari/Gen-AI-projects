# Docker Setup Guide - Step by Step

## Step 1: Check if Docker is Installed

Run this command:
```bash
docker --version
```

### If Docker is NOT installed:
1. Download Docker Desktop for Mac: https://www.docker.com/products/docker-desktop/
2. Install the .dmg file
3. Follow the installation wizard
4. Go to Step 2

### If Docker IS installed:
Go to Step 2

## Step 2: Start Docker Desktop

1. **Open Docker Desktop:**
   - Press `Cmd + Space` (Spotlight search)
   - Type "Docker" and press Enter
   - OR find Docker Desktop in your Applications folder
   - Double-click to open

2. **Wait for Docker to Start:**
   - Look for the Docker whale icon in your menu bar (top right)
   - Wait until the icon stops animating (this can take 1-2 minutes)
   - The icon should be stable/not moving when Docker is ready

3. **Verify Docker is Running:**
   ```bash
   docker ps
   ```
   - If this works without errors → Docker is running ✅
   - If you get "Cannot connect to Docker daemon" → Docker is NOT running yet, wait longer

## Step 3: Set Up Environment Variables

```bash
cd /Users/mrinalchaudhari/projects/Gen-AI-projects/AI\ Agents/airlineSupportChatBot

# Create .env file from example
cp env.example .env

# Edit .env file and add your OpenAI API key
# You can use: nano .env or open it in any text editor
```

Edit the `.env` file and replace:
```
OPENAI_API_KEY=your_openai_api_key_here
```
with your actual OpenAI API key.

## Step 4: Build and Run with Docker Compose

```bash
# Make sure you're in the correct directory
cd /Users/mrinalchaudhari/projects/Gen-AI-projects/AI\ Agents/airlineSupportChatBot

# Build and start the containers
docker-compose up --build
```

This will:
- Build the Docker image
- Start the API service
- Show logs in the terminal

### To run in background (detached mode):
```bash
docker-compose up --build -d
```

## Step 5: Verify API is Running

Once Docker Compose starts successfully, test the API:

1. **Health Check:**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Open in Browser:**
   - API Docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

3. **Test Chat Endpoint:**
   ```bash
   curl -X POST http://localhost:8000/v1/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "Hello, I need help with my booking",
       "session_id": "test_session_123"
     }'
   ```

## Useful Docker Commands

### View Logs
```bash
# Follow logs in real-time
docker-compose logs -f

# View logs for specific service
docker-compose logs -f airline-support-api
```

### Stop the Service
```bash
# Stop containers
docker-compose down

# Stop and remove volumes (clean reset)
docker-compose down -v
```

### Restart the Service
```bash
docker-compose restart
```

### Check Status
```bash
# List running containers
docker-compose ps

# Check container logs
docker-compose logs airline-support-api
```

### Rebuild After Code Changes
```bash
# Rebuild without cache (if you changed code)
docker-compose up --build --force-recreate
```

## Troubleshooting

### Docker Desktop Won't Start
- Restart your Mac
- Check if you have enough disk space (Docker needs ~4GB)
- Make sure you have at least 4GB RAM available

### Port 8000 Already in Use
```bash
# Find what's using port 8000
lsof -i :8000

# Kill the process (replace PID)
kill -9 PID

# Or change port in docker-compose.yml
```

### Build Errors
```bash
# Clean build (no cache)
docker-compose build --no-cache

# Remove old images
docker system prune -a
```

### Container Keeps Restarting
```bash
# Check logs for errors
docker-compose logs airline-support-api

# Check if .env file has correct OPENAI_API_KEY
cat .env
```

## Quick Start Summary

```bash
# 1. Start Docker Desktop (from Applications)

# 2. Verify Docker is running
docker ps

# 3. Navigate to project directory
cd /Users/mrinalchaudhari/projects/Gen-AI-projects/AI\ Agents/airlineSupportChatBot

# 4. Set up environment
cp env.example .env
# Edit .env and add OPENAI_API_KEY

# 5. Build and run
docker-compose up --build

# 6. Test in another terminal
curl http://localhost:8000/health
```

## Production Deployment

For production, you would:
1. Push Docker image to a registry (Docker Hub, AWS ECR, etc.)
2. Deploy to cloud platform (AWS ECS, Google Cloud Run, Azure Container Instances)
3. Set up environment variables in the cloud platform
4. Configure load balancing and auto-scaling


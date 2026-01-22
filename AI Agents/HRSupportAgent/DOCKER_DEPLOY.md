# Docker Deployment Guide

## ✅ Docker Image Built Successfully!

Your Docker image `hr-support-api` has been built and is ready to deploy.

## Quick Start

### Option 1: Run with Environment Variables (Recommended)

**Using port 8001 (default if 8000 is busy):**
```bash
docker run -d \
  --name hr-support-api \
  -p 8001:8000 \
  -e OPENAI_API_KEY=your-openai-key \
  -e UNIFIED_API_KEY=your-unified-key \
  -e UNIFIED_WORKSPACE_ID=your-workspace-id \
  --restart unless-stopped \
  hr-support-api
```

**Or use any other port (e.g., 8080):**
```bash
docker run -d \
  --name hr-support-api \
  -p 8080:8000 \
  -e OPENAI_API_KEY=your-openai-key \
  -e UNIFIED_API_KEY=your-unified-key \
  -e UNIFIED_WORKSPACE_ID=your-workspace-id \
  --restart unless-stopped \
  hr-support-api
```

### Option 2: Run with .env File

1. **Create `.env` file:**
```bash
cat > .env << EOF
OPENAI_API_KEY=sk-your-openai-key
UNIFIED_API_KEY=your-unified-key
UNIFIED_WORKSPACE_ID=your-workspace-id
UNIFIED_API_BASE_URL=https://api.unified.to
ENVIRONMENT=production
PORT=8000
HOST=0.0.0.0
EOF
```

2. **Run container (using port 8001):**
```bash
docker run -d \
  --name hr-support-api \
  -p 8001:8000 \
  --env-file .env \
  --restart unless-stopped \
  hr-support-api
```

**Or specify a different port:**
```bash
docker run -d \
  --name hr-support-api \
  -p 8080:8000 \
  --env-file .env \
  --restart unless-stopped \
  hr-support-api
```

### Option 3: Use Docker Compose (Easiest)

```bash
# Make sure .env file exists (see Option 2)
docker-compose up -d
```

## Verify Deployment

### Check if container is running:
```bash
docker ps | grep hr-support-api
```

### Test the API:
```bash
# If using port 8001:
curl http://localhost:8001/health

# If using port 8080:
curl http://localhost:8080/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-XX...",
  "version": "v1",
  "environment": "production"
}
```

### View logs:
```bash
docker logs -f hr-support-api
```

### View API documentation:
Open in browser: 
- Port 8001: http://localhost:8001/docs
- Port 8080: http://localhost:8080/docs

## Container Management

### Stop container:
```bash
docker stop hr-support-api
```

### Start container:
```bash
docker start hr-support-api
```

### Remove container:
```bash
docker stop hr-support-api
docker rm hr-support-api
```

### View container stats:
```bash
docker stats hr-support-api
```

## Troubleshooting

### Container won't start
- Check environment variables are set correctly
- View logs: `docker logs hr-support-api`
- Verify API keys are valid

### Port already in use
- Default port is now 8001 (changed from 8000)
- Change port mapping: `-p 8080:8000` (use port 8080 instead)
- Or set `PORT=8080` in `.env` file for docker-compose
- Or stop the service using the port

### API returns errors
- Check logs: `docker logs -f hr-support-api`
- Verify all environment variables are set
- Test API keys are valid

## Next Steps

1. ✅ Container is running
2. ✅ Test health endpoint (use your chosen port, e.g., http://localhost:8001/health)
3. ✅ Access API docs (e.g., http://localhost:8001/docs)
4. ✅ Start using the API!

## Production Deployment

For production, consider:
- Using Docker Compose for easier management
- Setting up reverse proxy (nginx)
- Configuring SSL/TLS
- Setting up monitoring
- Using container orchestration (Kubernetes, Docker Swarm)

See [DEPLOYMENT.md](./DEPLOYMENT.md) for more details.


# HR Support Agent - Deployment Guide

Complete guide for deploying the HR Support Agent to various platforms.

## Table of Contents

1. [Docker Deployment](#docker-deployment)
2. [Cloud Platforms](#cloud-platforms)
   - [AWS](#aws)
   - [Google Cloud Platform](#google-cloud-platform)
   - [Azure](#azure)
   - [Heroku](#heroku)
   - [Railway](#railway)
   - [Render](#render)
3. [Environment Variables](#environment-variables)
4. [Production Checklist](#production-checklist)

## Docker Deployment

### Prerequisites

- Docker installed
- Docker Compose installed (optional)

### Quick Start

1. **Build the Docker image:**
```bash
docker build -t hr-support-api .
```

2. **Run the container:**
```bash
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your-openai-key \
  -e UNIFIED_API_KEY=your-unified-key \
  -e UNIFIED_WORKSPACE_ID=your-workspace-id \
  hr-support-api
```

### Using Docker Compose

1. **Create `.env` file:**
```bash
OPENAI_API_KEY=your-openai-key
UNIFIED_API_KEY=your-unified-key
UNIFIED_WORKSPACE_ID=your-workspace-id
UNIFIED_API_BASE_URL=https://api.unified.to
ENVIRONMENT=production
ALLOWED_ORIGINS=https://yourdomain.com
TRUSTED_HOSTS=yourdomain.com
```

2. **Start services:**
```bash
docker-compose up -d
```

3. **View logs:**
```bash
docker-compose logs -f
```

4. **Stop services:**
```bash
docker-compose down
```

## Cloud Platforms

### AWS

#### Option 1: AWS Elastic Beanstalk

1. **Install EB CLI:**
```bash
pip install awsebcli
```

2. **Initialize EB:**
```bash
eb init -p python-3.11 hr-support-api
eb create hr-support-api-env
```

3. **Set environment variables:**
```bash
eb setenv OPENAI_API_KEY=your-key \
          UNIFIED_API_KEY=your-key \
          UNIFIED_WORKSPACE_ID=your-id
```

4. **Deploy:**
```bash
eb deploy
```

#### Option 2: AWS Lambda (Serverless)

1. **Install Serverless Framework:**
```bash
npm install -g serverless
```

2. **Use the provided `serverless.yml`** (see below)

3. **Deploy:**
```bash
serverless deploy
```

#### Option 3: AWS ECS/Fargate

1. **Build and push to ECR:**
```bash
aws ecr create-repository --repository-name hr-support-api
docker build -t hr-support-api .
docker tag hr-support-api:latest <account-id>.dkr.ecr.<region>.amazonaws.com/hr-support-api:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/hr-support-api:latest
```

2. **Create ECS task definition** with environment variables
3. **Create ECS service** and deploy

### Google Cloud Platform

#### Option 1: Cloud Run

1. **Build and push to GCR:**
```bash
gcloud builds submit --tag gcr.io/PROJECT-ID/hr-support-api
```

2. **Deploy to Cloud Run:**
```bash
gcloud run deploy hr-support-api \
  --image gcr.io/PROJECT-ID/hr-support-api \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=your-key,UNIFIED_API_KEY=your-key,UNIFIED_WORKSPACE_ID=your-id \
  --allow-unauthenticated
```

#### Option 2: App Engine

1. **Create `app.yaml`:**
```yaml
runtime: python311
service: hr-support-api

env_variables:
  OPENAI_API_KEY: your-key
  UNIFIED_API_KEY: your-key
  UNIFIED_WORKSPACE_ID: your-id
  ENVIRONMENT: production

automatic_scaling:
  min_instances: 1
  max_instances: 10
```

2. **Deploy:**
```bash
gcloud app deploy
```

### Azure

#### Azure Container Instances

1. **Build and push to Azure Container Registry:**
```bash
az acr build --registry <registry-name> --image hr-support-api:latest .
```

2. **Deploy:**
```bash
az container create \
  --resource-group <resource-group> \
  --name hr-support-api \
  --image <registry-name>.azurecr.io/hr-support-api:latest \
  --dns-name-label hr-support-api \
  --ports 8000 \
  --environment-variables \
    OPENAI_API_KEY=your-key \
    UNIFIED_API_KEY=your-key \
    UNIFIED_WORKSPACE_ID=your-id
```

### Heroku

1. **Install Heroku CLI**

2. **Create `Procfile`:**
```
web: uvicorn api:app --host 0.0.0.0 --port $PORT
```

3. **Deploy:**
```bash
heroku create hr-support-api
heroku config:set OPENAI_API_KEY=your-key
heroku config:set UNIFIED_API_KEY=your-key
heroku config:set UNIFIED_WORKSPACE_ID=your-id
git push heroku main
```

### Railway

1. **Connect your GitHub repository** to Railway

2. **Set environment variables** in Railway dashboard:
   - `OPENAI_API_KEY`
   - `UNIFIED_API_KEY`
   - `UNIFIED_WORKSPACE_ID`

3. **Railway will auto-detect** and deploy

4. **Add `railway.json`** (optional):
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "Dockerfile"
  },
  "deploy": {
    "startCommand": "python -m uvicorn api:app --host 0.0.0.0 --port $PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

### Render

1. **Create new Web Service** on Render

2. **Connect your GitHub repository**

3. **Configure:**
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn api:app --host 0.0.0.0 --port $PORT`

4. **Set environment variables** in Render dashboard

5. **Deploy**

## Environment Variables

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | `sk-...` |
| `UNIFIED_API_KEY` | Unified.to API key | `your-api-key` |
| `UNIFIED_WORKSPACE_ID` | Unified.to workspace ID | `workspace-123` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `UNIFIED_API_BASE_URL` | Unified.to API base URL | `https://api.unified.to` |
| `ENVIRONMENT` | Environment mode | `production` |
| `PORT` | Server port | `8000` |
| `HOST` | Server host | `0.0.0.0` |
| `ALLOWED_ORIGINS` | CORS allowed origins | `*` |
| `TRUSTED_HOSTS` | Trusted hosts | `*` |

## Production Checklist

### Security

- [ ] Use environment variables for all secrets
- [ ] Never commit `.env` file to git
- [ ] Use HTTPS in production
- [ ] Set `ALLOWED_ORIGINS` to specific domains
- [ ] Set `TRUSTED_HOSTS` to your domain
- [ ] Enable rate limiting (consider adding middleware)
- [ ] Set up API authentication (API keys, OAuth, etc.)

### Monitoring

- [ ] Set up logging aggregation (CloudWatch, Datadog, etc.)
- [ ] Configure health check monitoring
- [ ] Set up error alerting
- [ ] Monitor API latency and errors
- [ ] Track usage metrics

### Performance

- [ ] Enable gzip compression
- [ ] Set up caching for frequent queries
- [ ] Configure auto-scaling
- [ ] Use CDN for static assets (if any)
- [ ] Optimize database queries (if using database)

### Reliability

- [ ] Set up health checks
- [ ] Configure auto-restart policies
- [ ] Set up backup procedures
- [ ] Test disaster recovery
- [ ] Monitor uptime

### Compliance

- [ ] Ensure GDPR/CCPA compliance
- [ ] Set up data retention policies
- [ ] Configure audit logging
- [ ] Review data privacy settings

## Health Checks

The API includes a health check endpoint:

```bash
curl https://your-domain.com/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-XX...",
  "version": "v1",
  "environment": "production"
}
```

## Monitoring Endpoints

- **Health:** `GET /health`
- **Metrics:** `GET /v1/metrics/{session_id}`
- **API Docs:** `GET /docs` (Swagger UI)
- **ReDoc:** `GET /redoc`

## Troubleshooting

### Container won't start

- Check environment variables are set
- Verify API keys are valid
- Check container logs: `docker logs hr-support-api`

### API returns 401

- Verify `OPENAI_API_KEY` is set correctly
- Check `UNIFIED_API_KEY` is valid
- Ensure workspace ID matches your account

### High latency

- Check OpenAI API status
- Monitor Unified.to API response times
- Consider caching frequent queries
- Review log files for errors

## Next Steps

1. Choose your deployment platform
2. Set up environment variables
3. Deploy using platform-specific instructions
4. Test the health endpoint
5. Monitor logs and metrics
6. Set up alerts

## Support

For deployment issues:
- Check platform-specific documentation
- Review logs in `hr_support.log`
- Test locally first with Docker
- Verify all environment variables are set


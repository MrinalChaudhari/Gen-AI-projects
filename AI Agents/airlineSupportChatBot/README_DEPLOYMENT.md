# Airline Customer Support Agent - Production Deployment Guide

## Overview

This is a production-ready conversational AI agent for airline customer support, deployed as a REST API using FastAPI.

## Important Notes (Current Behavior)

- **OpenAI is required**: The agent uses OpenAI for responses. You must set `OPENAI_API_KEY` or the service will return a 401 error.
- **Relative dates are supported via `datetime`**: Inputs like **"tomorrow"**, **"next day"**, **"in 3 days"**, and **"next Monday"** are converted in code to **YYYY-MM-DD** before flight search.
- **API Ninjas does not provide booking/search**: The API Ninjas Airlines API is an airline lookup API (`GET /v1/airlines`) and **does not support** passenger saving, flight search, or booking. In this repo, the booking/search workflow currently uses **mock implementations** so the full conversation flow can be demoed.

## Features

- ✅ REST API with FastAPI
- ✅ Docker containerization
- ✅ Health check endpoints
- ✅ Session management
- ✅ Logging and monitoring
- ✅ Error handling
- ✅ CORS support
- ✅ API documentation (Swagger/OpenAPI)

## Quick Start

### Local Development

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
# Create a .env file in this folder (same directory as api.py)
# Minimum required:
# OPENAI_API_KEY=sk-...
#
# Optional:
# FLIGHT_API_KEY=...               # only used for API Ninjas airline lookup helper
# FLIGHT_API_BASE_URL=https://api.api-ninjas.com
```

3. **Run the API:**
```bash
python api.py
```

The API will be available at `http://localhost:8000`

### Docker Deployment

1. **Build and run with Docker Compose:**
```bash
docker-compose up --build -d
```

2. **Or build and run Docker image (without compose):**
```bash
docker build -t airline-support-api .
docker run -p 8000:8000 --env-file .env airline-support-api
```

3. **View logs:**
```bash
docker-compose logs -f
```

## API Endpoints

### Health Check
```
GET /health
```
Returns API health status.

### Chat Endpoint
```
POST /v1/chat
```
Send customer messages and get AI agent responses.

**Request Body:**
```json
{
  "message": "What's the status of flight AA123?",
  "customer_id": "CUST001",
  "session_id": "session_123"  // Optional
}
```

**Response:**
```json
{
  "response": "Flight AA123 is on time...",
  "session_id": "session_123",
  "metrics": {...},
  "latency_ms": 1250.5,
  "escalation_triggered": false,
  "had_pii": false
}
```

### Metrics
```
GET /v1/metrics/{session_id}
```
Get metrics for a specific session.

### Session Management
```
POST /v1/session/{session_id}/reset  # Reset conversation
DELETE /v1/session/{session_id}      # Delete session
```

## API Documentation

Once the API is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `FLIGHT_API_KEY` | API Ninjas key (optional; airline lookup helper only) | - |
| `FLIGHT_API_BASE_URL` | API Ninjas base URL (optional) | `https://api.api-ninjas.com` |
| `ENVIRONMENT` | Environment (development/production) | production |
| `PORT` | API port | 8000 |
| `HOST` | API host | 0.0.0.0 |
| `ALLOWED_ORIGINS` | CORS allowed origins (comma-separated) | * |
| `TRUSTED_HOSTS` | Trusted hosts (comma-separated) | * |
| `LOG_LEVEL` | Logging level | INFO |

## Date Handling (Relative Dates)

The agent supports relative date phrases and converts them using `datetime` before flight search:

- **Supported examples**:
  - "tomorrow" / "next day"
  - "day after tomorrow"
  - "in 3 days"
  - "next Monday" (any weekday)

The conversion logic lives in `airlineCustomerService.py` (`parse_relative_date()`), and is applied inside the flight search tool function.

## Production Deployment

### AWS Lambda (Serverless)

1. Use `serverless` framework or AWS SAM
2. Package with dependencies
3. Configure API Gateway

### Kubernetes

1. Build Docker image
2. Push to container registry
3. Deploy using Kubernetes manifests

### Cloud Run / App Engine

1. Build Docker image
2. Deploy using cloud platform CLI

### Considerations for Production

1. **Database Integration**: Replace mock data with real database
2. **Session Storage**: Use Redis for distributed session management
3. **Rate Limiting**: Implement rate limiting middleware
4. **Authentication**: Add API key or OAuth authentication
5. **Monitoring**: Integrate with monitoring tools (Datadog, CloudWatch, etc.)
6. **Logging**: Centralized logging with ELK stack or Cloud Logging
7. **Caching**: Add caching for frequent queries
8. **Load Balancing**: Use load balancer for high availability
9. **Scaling**: Configure auto-scaling based on load

## Testing

### Manual Testing

```bash
# Health check
curl http://localhost:8000/health

# Send message
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the status of flight AA123?",
    "session_id": "test_session"
  }'
```

### Test Relative Dates

```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to book a flight from JFK to LAX next day",
    "session_id": "date_test"
  }'
```

### Python Client Example

```python
import requests

response = requests.post(
    "http://localhost:8000/v1/chat",
    json={
        "message": "I need help with my booking",
        "session_id": "my_session"
    }
)
print(response.json())
```

## Monitoring

- Logs are written to `airline_support.log` and/or `logs/` (depending on your run mode)
- Metrics available via `/v1/metrics/{session_id}` endpoint
- Health check endpoint for monitoring systems

## Security

- PII detection and masking
- CORS configuration
- Trusted hosts middleware
- Input validation
- Error handling without exposing sensitive information

## Troubleshooting

1. **API not starting / 401 from OpenAI**: Your `.env` likely still has a placeholder. Set a real `OPENAI_API_KEY=sk-...` and restart the container.
2. **CORS errors**: Configure ALLOWED_ORIGINS in .env
3. **High latency**: Consider caching or model optimization
4. **Session issues**: Check session management and cleanup

## License

See main project LICENSE file.


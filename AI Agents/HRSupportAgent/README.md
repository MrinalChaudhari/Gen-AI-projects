# HR Support AI Agent

A production-ready conversational AI agent for HR organizations that automates critical HR functions including employee support, open enrollment, onboarding, leave of absence, compensation queries, and more.

## Features

- ✅ **Employee Support & FAQs** - Answer HR questions and provide policy information
- ✅ **Time Off Management** - Check balances, submit leave requests
- ✅ **Benefits & Open Enrollment** - View benefits, enroll in plans
- ✅ **Onboarding** - Guide new employees through onboarding tasks
- ✅ **Compensation Queries** - Access pay information and payslips
- ✅ **Unified.to HRIS Integration** - Seamless integration with Unified.to API
- ✅ **REST API** - FastAPI-based production-ready API
- ✅ **Session Management** - Maintain conversation context
- ✅ **PII Detection** - Automatic detection and masking of sensitive information
- ✅ **Human Escalation** - Smart escalation to human HR agents when needed
- ✅ **Sentiment Analysis** - Detect employee frustration and prioritize accordingly

## Architecture

The agent uses:
- **OpenAI GPT-4o-mini** for conversational AI
- **Unified.to HRIS API** for HR data integration
- **FastAPI** for REST API endpoints
- **Pydantic** for data validation

## Quick Start

### Prerequisites

1. **OpenAI API Key** - Required for the AI agent
2. **Unified.to API Key** - Required for HRIS integration
   - Sign up at [https://app.unified.to](https://app.unified.to)
   - Get your API key from the dashboard
   - Get your Workspace ID

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
Create a `.env` file in this directory:
```bash
# Required
OPENAI_API_KEY=sk-...
UNIFIED_API_KEY=your_unified_api_key
UNIFIED_WORKSPACE_ID=your_workspace_id

# Optional
UNIFIED_API_BASE_URL=https://api.unified.to
ENVIRONMENT=development
PORT=8000
HOST=0.0.0.0
ALLOWED_ORIGINS=*
```

3. **Run the API:**
```bash
python api.py
```

The API will be available at `http://localhost:8000`

### Interactive Demo

Run the interactive demo:
```bash
python hrSupportAgent.py
```

## API Endpoints

### Health Check
```
GET /health
```

### Chat Endpoint
```
POST /v1/chat
```

**Request Body:**
```json
{
  "message": "What's my vacation balance?",
  "employee_id": "EMP001",
  "session_id": "session_123"
}
```

**Response:**
```json
{
  "response": "Your vacation balance is 15 days...",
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

### Session Management
```
POST /v1/session/{session_id}/reset  # Reset conversation
DELETE /v1/session/{session_id}      # Delete session
```

## API Documentation

Once the API is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Unified.to HRIS API Integration

The agent integrates with Unified.to HRIS API to access:

- **Employees** - Employee profiles, status, roles
- **Time Off** - Leave balances, time off requests
- **Benefits** - Available benefits, enrollments
- **Compensation** - Salary, bonuses, pay structure
- **Payslips** - Pay stub history and deductions
- **Groups/Locations** - Organizational structure

### Supported HRIS Platforms

Unified.to supports integration with:
- BambooHR
- Workday
- ADP
- Gusto
- Personio
- And many more...

See [Unified.to Documentation](https://docs.unified.to) for the full list.

## Finding Employee IDs and Emails

When using Unified.to API, you may not know the employee ID upfront. The agent provides several ways to find employees:

### Option 1: Search by Name
```python
from hrSupportAgent import search_employee_by_name

# Search for employees named "John"
result = search_employee_by_name("John", limit=10)
# Returns list of employees with their IDs and emails
```

### Option 2: Search by Email
```python
from hrSupportAgent import search_employee_by_email

# Find employee by email
result = search_employee_by_email("john.doe@example.com")
# Returns employee with their ID
```

### Option 3: List All Employees
```python
from hrSupportAgent import list_employees

# List all employees (with optional filters)
result = list_employees(limit=50, name="John")
# Returns list of employees with IDs, emails, and names
```

### Option 4: Use in Conversation
The agent automatically uses these search functions when needed:
- Employee: "What's my profile?" → Agent searches by name → Gets ID → Retrieves profile
- Employee: "Show me my vacation balance" → Agent finds employee → Gets balance

See `find_employee_example.py` for complete examples.

## Use Cases

### 1. Time Off Requests
```
Employee: "I need to take vacation from December 15th to December 20th"
Agent: Checks balance → Submits request → Confirms submission
```

### 2. Benefits Enrollment
```
Employee: "What health insurance plans are available?"
Agent: Fetches benefits → Shows options → Helps enroll
```

### 3. Onboarding
```
Employee: "What do I need to complete for onboarding?"
Agent: Shows onboarding tasks → Guides through each step
```

### 4. Compensation Queries
```
Employee: "What's my current salary?"
Agent: Fetches compensation data → Explains pay structure
```

### 5. Leave Balance
```
Employee: "How many vacation days do I have left?"
Agent: Checks time off balance → Provides current status
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `UNIFIED_API_KEY` | Unified.to API key (required) | - |
| `UNIFIED_WORKSPACE_ID` | Unified.to workspace ID (required) | - |
| `UNIFIED_API_BASE_URL` | Unified.to API base URL | `https://api.unified.to` |
| `ENVIRONMENT` | Environment (development/production) | production |
| `PORT` | API port | 8000 |
| `HOST` | API host | 0.0.0.0 |
| `ALLOWED_ORIGINS` | CORS allowed origins (comma-separated) | * |
| `TRUSTED_HOSTS` | Trusted hosts (comma-separated) | * |

## Security & Compliance

- **PII Detection** - Automatically detects and masks SSN, phone numbers, passport numbers
- **Role-Based Access** - Employees can only access their own data
- **Audit Logging** - All interactions are logged
- **Data Privacy** - Compliant with GDPR, CCPA requirements
- **Encryption** - All API communications use HTTPS

## Testing

### Manual Testing

```bash
# Health check
curl http://localhost:8000/health

# Send message
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is my vacation balance?",
    "employee_id": "EMP001",
    "session_id": "test_session"
  }'
```

### Python Client Example

```python
import requests

response = requests.post(
    "http://localhost:8000/v1/chat",
    json={
        "message": "I need help with benefits enrollment",
        "employee_id": "EMP001",
        "session_id": "my_session"
    }
)
print(response.json())
```

## Production Deployment

### Quick Deploy

**Fastest way - Docker Compose:**
```bash
docker-compose up -d
```

**Or use the deployment script:**
```bash
./deploy.sh
```

### Deployment Options

- **🐳 Docker** - See [DEPLOYMENT.md](./DEPLOYMENT.md#docker-deployment)
- **☁️ Cloud Platforms** - AWS, GCP, Azure, Heroku, Railway, Render
- **📦 Serverless** - AWS Lambda, Google Cloud Functions

### Full Deployment Guide

See [DEPLOYMENT.md](./DEPLOYMENT.md) for complete deployment instructions for all platforms.

### Production Considerations

1. **Database Integration** - Use Redis for session management
2. **Rate Limiting** - Implement rate limiting middleware
3. **Authentication** - Add API key or OAuth authentication
4. **Monitoring** - Integrate with monitoring tools (Datadog, CloudWatch)
5. **Logging** - Centralized logging with ELK stack
6. **Caching** - Add caching for frequent queries
7. **Load Balancing** - Use load balancer for high availability
8. **Scaling** - Configure auto-scaling based on load

## Troubleshooting

1. **API not starting / 401 from OpenAI**: Check your `.env` file has a valid `OPENAI_API_KEY`
2. **Unified.to API errors**: Verify `UNIFIED_API_KEY` and `UNIFIED_WORKSPACE_ID` are correct
3. **CORS errors**: Configure `ALLOWED_ORIGINS` in `.env`
4. **High latency**: Consider caching or model optimization
5. **Session issues**: Check session management and cleanup

## License

See main project LICENSE file.

## Support

For issues or questions:
- Check the [Unified.to Documentation](https://docs.unified.to)
- Review API logs in `hr_support.log`
- Check session metrics via `/v1/metrics/{session_id}` endpoint


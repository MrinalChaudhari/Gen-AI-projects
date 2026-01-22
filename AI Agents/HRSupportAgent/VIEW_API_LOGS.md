# Viewing API Input and Output

This guide shows you how to inspect the input and output of the HR Support API.

## Quick Start

### 1. Test API Endpoints (FastAPI)

Run the comprehensive test script to see all API request/response examples:

```bash
python test_api_input_output.py
```

This will show:
- Request method, URL, headers, and payload
- Response status code, headers, and body
- Detailed analysis of responses

### 2. Inspect Unified.to API Calls

See what's being sent to and received from Unified.to:

```bash
python inspect_api_calls.py
```

This shows:
- Actual HTTP requests to Unified.to API
- Request headers (with API key masked)
- Query parameters and payloads
- Response data from Unified.to

### 3. View Live API Logs

When running the API, check the log file:

```bash
# Terminal 1: Run the API
python api.py

# Terminal 2: Watch the logs
tail -f hr_support.log
```

Or view the logs directly:
```bash
cat hr_support.log
```

## Detailed Examples

### Example 1: Basic Chat Request

**Request:**
```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is my vacation balance?",
    "employee_id": "EMP001",
    "session_id": "test_123"
  }'
```

**Response:**
```json
{
  "response": "Your vacation balance is 15 days...",
  "session_id": "test_123",
  "metrics": {
    "messages_processed": 1,
    "tools_called": 2,
    "time_off_requests": 0
  },
  "latency_ms": 1250.5,
  "escalation_triggered": false,
  "had_pii": false
}
```

### Example 2: Using Python Requests

```python
import requests
import json

# Make request
response = requests.post(
    "http://localhost:8000/v1/chat",
    json={
        "message": "What's my employee profile?",
        "employee_id": "EMP001",
        "session_id": "my_session"
    }
)

# Print request details
print("Request:")
print(f"  URL: {response.request.url}")
print(f"  Method: {response.request.method}")
print(f"  Headers: {dict(response.request.headers)}")
print(f"  Body: {response.request.body}")

# Print response details
print("\nResponse:")
print(f"  Status: {response.status_code}")
print(f"  Headers: {dict(response.headers)}")
print(f"  Body: {json.dumps(response.json(), indent=2)}")
```

### Example 3: Using the Test Script

Run specific tests:

```bash
# Test health check
python test_api_input_output.py health

# Test chat endpoint
python test_api_input_output.py chat

# Test with employee ID
python test_api_input_output.py employee

# Test conversation flow
python test_api_input_output.py conversation

# Detailed tool output
python test_api_input_output.py detailed
```

## Understanding the Output

### Response Structure

Every chat response includes:

```json
{
  "response": "string",              // Agent's text response
  "session_id": "string",            // Session identifier
  "metrics": {                        // Session metrics
    "messages_processed": 0,
    "tools_called": 0,
    "pii_detected": 0,
    "escalations_flagged": 0,
    "time_off_requests": 0,
    "benefit_enrollments": 0,
    "onboarding_queries": 0,
    "compensation_queries": 0
  },
  "latency_ms": 0.0,                 // Response time in milliseconds
  "escalation_triggered": false,     // Whether human escalation was triggered
  "had_pii": false                   // Whether PII was detected
}
```

### Tool Results

When tools are called, you can see them in the logs:

```
Tools Called: 2
  - analyze_sentiment
  - get_time_off_balance
```

### Unified.to API Calls

The `inspect_api_calls.py` script shows:

1. **Request Details:**
   - HTTP method (GET, POST, etc.)
   - Full URL
   - Headers (API key masked)
   - Query parameters
   - Request payload (if POST)

2. **Response Details:**
   - HTTP status code
   - Response body (JSON)
   - Parsed data structure

## Debugging Tips

### 1. Check API is Running

```bash
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-XX...",
  "version": "v1",
  "environment": "development"
}
```

### 2. Check Logs for Errors

```bash
grep ERROR hr_support.log
```

### 3. Enable Verbose Logging

Set environment variable:
```bash
export LOG_LEVEL=DEBUG
python api.py
```

### 4. Test Individual Functions

```python
from hrSupportAgent import get_employee, list_employees

# Test list employees
result = list_employees(limit=5)
print(result)

# Test get employee
result = get_employee(employee_id="EMP001")
print(result)
```

## Common Issues

### Issue: "Connection refused"
- **Solution**: Make sure API is running (`python api.py`)

### Issue: "401 Unauthorized"
- **Solution**: Check your API keys in `.env` file

### Issue: "Employee not found"
- **Solution**: Use `list_employees()` to find valid employee IDs

### Issue: "No response"
- **Solution**: Check logs for errors, verify OpenAI API key is set

## Next Steps

1. Run `test_api_input_output.py` to see all examples
2. Run `inspect_api_calls.py` to see Unified.to API calls
3. Check `hr_support.log` for detailed request/response logs
4. Use the API documentation at `http://localhost:8000/docs` for interactive testing


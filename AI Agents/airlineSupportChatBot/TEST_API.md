# Testing the Deployed API - localhost:8000

## Quick Start - Test Your API

### Step 1: Verify Deployment is Running

```bash
# Check if Docker container is running
docker ps

# Check logs
docker-compose logs -f

# Or if using docker run
docker logs -f airline-support-api
```

### Step 2: Health Check

```bash
# Test health endpoint
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","service":"airline-support-api","version":"1.0.0"}
```

### Step 3: Test Chat Endpoint

#### Option A: Using cURL (Terminal)

```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, I need help booking a flight",
    "session_id": "test_session_123"
  }'
```

#### Option B: Using Browser (Interactive API Docs)

1. Open browser and go to: **http://localhost:8000/docs**
2. Click on **`POST /v1/chat`**
3. Click **"Try it out"**
4. Enter your message in the request body:
```json
{
  "message": "Hello, I need help booking a flight",
  "session_id": "test_session_123"
}
```
5. Click **"Execute"**
6. See the response below

#### Option C: Using Python Script

```python
import requests
import json

url = "http://localhost:8000/v1/chat"
headers = {"Content-Type": "application/json"}
data = {
    "message": "Hello, I need help booking a flight from JFK to LAX",
    "session_id": "test_session_123"
}

response = requests.post(url, headers=headers, json=data)
print(json.dumps(response.json(), indent=2))
```

#### Option D: Using Postman/Insomnia

1. **Method:** POST
2. **URL:** `http://localhost:8000/v1/chat`
3. **Headers:**
   - `Content-Type: application/json`
4. **Body (raw JSON):**
```json
{
  "message": "Hello, I need help booking a flight",
  "session_id": "test_session_123"
}
```

---

## Example Test Cases

### Test 1: Basic Greeting

```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "session_id": "test1"}'
```

### Test 2: Flight Search

```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to search for flights from New York to Los Angeles on December 15th",
    "session_id": "test2"
  }'
```

### Test 3: Booking a Flight

```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to book a flight from JFK to LAX",
    "session_id": "test3"
  }'
```

### Test 4: Flight Status Inquiry

```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the status of flight AA123?",
    "session_id": "test4"
  }'
```

### Test 5: Conversation with Context (Same session_id)

```bash
# First message
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to book a flight",
    "session_id": "conversation_test"
  }'

# Follow-up message (uses same session_id for context)
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "From New York to Los Angeles",
    "session_id": "conversation_test"
  }'
```

---

## Expected Response Format

### Success Response

```json
{
  "response": "I'd be happy to help you book a flight...",
  "session_id": "test_session_123",
  "metrics": {
    "message_count": 1,
    "tool_calls": 0,
    "escalations": 0
  },
  "latency_ms": 1250.5,
  "escalation_triggered": false,
  "had_pii": false
}
```

### Error Response

```json
{
  "error": "Error message here",
  "detail": "Detailed error information"
}
```

---

## Interactive Testing - Best Option!

### Use Swagger/OpenAPI Docs (Easiest)

1. **Open browser:** http://localhost:8000/docs
2. **You'll see interactive API documentation**
3. **Click on `/v1/chat` endpoint**
4. **Click "Try it out"**
5. **Edit the request body:**
```json
{
  "message": "Hello, I need help",
  "session_id": "test_123"
}
```
6. **Click "Execute"**
7. **See the response below!**

### Alternative: ReDoc Documentation

Visit: **http://localhost:8000/redoc** for alternative documentation view

---

## Testing with cURL - Complete Examples

### Basic Test Script

Save as `test_api.sh`:

```bash
#!/bin/bash

API_URL="http://localhost:8000"

echo "Testing Health Endpoint..."
curl -s $API_URL/health | jq .
echo ""

echo "Testing Chat Endpoint..."
curl -s -X POST $API_URL/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, I need help booking a flight",
    "session_id": "test_script"
  }' | jq .

echo ""
echo "Done!"
```

Run: `chmod +x test_api.sh && ./test_api.sh`

---

## Testing with Python

Save as `test_api.py`:

```python
import requests
import json

API_URL = "http://localhost:8000"

def test_health():
    print("Testing Health Endpoint...")
    response = requests.get(f"{API_URL}/health")
    print(json.dumps(response.json(), indent=2))
    print()

def test_chat(message, session_id="test_python"):
    print(f"Testing Chat: {message}")
    response = requests.post(
        f"{API_URL}/v1/chat",
        headers={"Content-Type": "application/json"},
        json={
            "message": message,
            "session_id": session_id
        }
    )
    print(json.dumps(response.json(), indent=2))
    print()

if __name__ == "__main__":
    # Test health
    test_health()
    
    # Test chat
    test_chat("Hello, I need help booking a flight")
    test_chat("From New York to Los Angeles", session_id="test_python")
    test_chat("On December 15th", session_id="test_python")
```

Run: `python test_api.py`

---

## Troubleshooting

### Problem: "Connection refused" or "Cannot connect"

**Solution:**
```bash
# Check if container is running
docker ps

# Check if port 8000 is available
lsof -i :8000

# Check logs
docker-compose logs
```

### Problem: "404 Not Found"

**Solution:**
- Make sure URL is: `http://localhost:8000/v1/chat` (not `/chat`)
- Check if API is running on correct port

### Problem: "401 Unauthorized" or API key error

**Solution:**
```bash
# Check if .env file has correct API keys
# Restart Docker container after changing .env
docker-compose restart
```

### Problem: Empty response or timeout

**Solution:**
```bash
# Check logs for errors
docker-compose logs -f

# Check if OpenAI API key is valid
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer YOUR_API_KEY"
```

---

## Quick Commands Reference

```bash
# Health check
curl http://localhost:8000/health

# Test chat
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "session_id": "test"}'

# View logs
docker-compose logs -f

# Restart container
docker-compose restart

# Stop container
docker-compose down

# Check container status
docker ps
```

---

## Next Steps

1. ✅ Test health endpoint first
2. ✅ Try interactive docs at http://localhost:8000/docs
3. ✅ Test with cURL or Python script
4. ✅ Check logs if anything fails
5. ✅ Verify responses are correct

---

## Recommended Testing Flow

1. **Health Check** → Verify API is running
2. **Interactive Docs** → Test with browser (http://localhost:8000/docs)
3. **cURL/Python** → Test programmatically
4. **Check Logs** → Verify no errors

**Happy Testing! 🚀**


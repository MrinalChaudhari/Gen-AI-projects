# Testing Guide

## Quick Test Options

### Option 1: Test Flight API Integration (Recommended)

Test the three Flight API endpoints:

```bash
cd /Users/mrinalchaudhari/projects/Gen-AI-projects/AI\ Agents/airlineSupportChatBot

# Make sure .env file has your API keys
cp env.example .env
# Edit .env and add your keys

# Run the integration test
python test_flight_api_integration.py
```

This will test:
1. ✅ `save_passenger_information` - Creates a passenger and gets passenger_id
2. ✅ `search_flight` - Searches for flights and gets flight_id
3. ✅ `book_flight` - Books a flight using the IDs from steps 1 & 2

### Option 2: Test API Base URL

If you're not sure about your base URL, use this script:

```bash
python test_api_url.py
```

This will help you find which base URL works with your API key.

### Option 3: Test the Full Application

Run the actual airline support chatbot:

```bash
# Make sure .env file is configured
cp env.example .env
# Edit .env and add your API keys

# Run the application
python airlineCustomerService.py
```

Then interact with it:
```
Customer: I want to book a flight from JFK to LAX on December 15th
Customer: What's the status of flight AA123?
Customer: I need to check in for my booking ABC123
```

### Option 4: Test via FastAPI (Production API)

Run the FastAPI web service:

```bash
# Run the API server
python api.py
```

Then test with curl:

```bash
# Health check
curl http://localhost:8000/health

# Send a message
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I want to search for flights from JFK to LAX",
    "session_id": "test_session_123"
  }'
```

Or open in browser:
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Manual Testing

### Test Individual Functions

You can also test individual functions in Python:

```python
from airlineCustomerService import save_passenger_information, search_flight_api, book_flight_api

# Test save passenger
result = save_passenger_information(
    first_name="John",
    last_name="Doe",
    email="john@example.com",
    phone="15859572782",
    date_of_birth="1990-05-15"
)
print(result)

# Test search flight
result = search_flight_api(
    origin="JFK",
    destination="LAX",
    departure_date="2025-12-15",
    passengers=1
)
print(result)
```

## Troubleshooting

### If tests fail:

1. **Check .env file**:
   ```bash
   cat .env
   ```
   Make sure `FLIGHT_API_KEY` and `FLIGHT_API_BASE_URL` are set.

2. **Check API key format**:
   - Should not have quotes around it
   - Should be the full key

3. **Check base URL**:
   - Should be just the base (e.g., `https://api.api-ninjas.com`)
   - Not include endpoints

4. **Check API response**:
   - Run `test_flight_api_integration.py` to see detailed error messages
   - Check if endpoints are correct for your API

5. **Verify API key is valid**:
   - Make sure your API key has not expired
   - Check if you have the right permissions

## Expected Results

### Successful Test Output:

```
✅ SUCCESS! passenger_id: xxx-xxx-xxx
✅ SUCCESS! Found X flight(s)
✅ SUCCESS! confirmation_code: ABC123
🎉 ALL TESTS PASSED!
```

### If Endpoints Don't Match:

If your API uses different endpoints, you may see 404 errors. Check the error message and update the endpoint paths in `airlineCustomerService.py` accordingly.


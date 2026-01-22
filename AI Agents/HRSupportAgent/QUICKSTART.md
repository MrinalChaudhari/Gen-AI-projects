# Quick Start Guide

Get the HR Support Agent up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
cd HRSupportAgent
pip install -r requirements.txt
```

## Step 2: Set Up API Keys

Create a `.env` file with your API keys:

```bash
# Required
OPENAI_API_KEY=sk-your-openai-key
UNIFIED_API_KEY=your-unified-key
UNIFIED_WORKSPACE_ID=your-workspace-id
```

See [SETUP_ENV.md](./SETUP_ENV.md) for detailed instructions on getting API keys.

## Step 3: Run the API

```bash
python api.py
```

The API will start at `http://localhost:8000`

## Step 4: Test It Out

### Option A: Interactive Demo

```bash
python hrSupportAgent.py
```

Then type messages like:
- "What's my vacation balance?"
- "I need to request time off from December 20th to December 25th"
- "What benefits are available?"

### Option B: API Endpoint

Visit the interactive API docs:
```
http://localhost:8000/docs
```

Or use curl:
```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is my vacation balance?",
    "employee_id": "EMP001"
  }'
```

## Step 5: Run Tests

```bash
python test_api_simple.py
```

## Common Use Cases

### 1. Check Time Off Balance
```
Employee: "How many vacation days do I have?"
```

### 2. Request Time Off
```
Employee: "I want to take vacation from December 20th to December 25th"
```

### 3. View Benefits
```
Employee: "What health insurance plans are available?"
```

### 4. Enroll in Benefits
```
Employee: "I want to enroll in the premium health plan"
```

### 5. Onboarding Help
```
Employee: "What do I need to complete for onboarding?"
```

### 6. Compensation Query
```
Employee: "What's my current salary?"
```

## Troubleshooting

**API won't start?**
- Check that your `.env` file exists and has all required keys
- Verify API keys are correct (no extra spaces)

**401 Unauthorized errors?**
- Verify your OpenAI API key is valid
- Check Unified.to API key and workspace ID

**Can't connect to Unified.to?**
- Verify your workspace ID matches your account
- Check that your API key has proper permissions

## Next Steps

- Read the full [README.md](./README.md) for detailed documentation
- Check [SETUP_ENV.md](./SETUP_ENV.md) for environment setup
- Explore the API docs at `http://localhost:8000/docs`

## Need Help?

- Check the logs in `hr_support.log`
- Review session metrics via `/v1/metrics/{session_id}`
- See [Unified.to Documentation](https://docs.unified.to)


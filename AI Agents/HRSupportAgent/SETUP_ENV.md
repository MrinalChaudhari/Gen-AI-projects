# Environment Setup Guide for HR Support Agent

This guide will help you set up the environment variables and API keys needed to run the HR Support Agent.

## Required API Keys

### 1. OpenAI API Key

The agent uses OpenAI's GPT-4o-mini model for conversational AI.

**Steps to get OpenAI API Key:**
1. Go to [https://platform.openai.com](https://platform.openai.com)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new secret key
5. Copy the key (starts with `sk-`)

**Add to .env:**
```bash
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 2. Unified.to API Key and Workspace ID

The agent integrates with Unified.to HRIS API to access employee data, benefits, time off, and compensation information.

**Steps to get Unified.to credentials:**
1. Go to [https://app.unified.to](https://app.unified.to)
2. Sign up for an account
3. Navigate to **API Keys** section in the dashboard
4. Create a new API key
5. Copy your **Workspace ID** from the dashboard
6. Copy your **API Key**

**Add to .env:**
```bash
UNIFIED_API_KEY=your-unified-api-key-here
UNIFIED_WORKSPACE_ID=your-workspace-id-here
UNIFIED_API_BASE_URL=https://api.unified.to
```

## Setting Up Your .env File

1. **Create a `.env` file** in the `HRSupportAgent` directory:
```bash
touch .env
```

2. **Add the following content:**
```bash
# Required - OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here

# Required - Unified.to HRIS API Configuration
UNIFIED_API_KEY=your-unified-api-key-here
UNIFIED_WORKSPACE_ID=your-workspace-id-here
UNIFIED_API_BASE_URL=https://api.unified.to

# Optional - API Server Configuration
ENVIRONMENT=development
PORT=8000
HOST=0.0.0.0
ALLOWED_ORIGINS=*
TRUSTED_HOSTS=*
```

3. **Replace placeholder values** with your actual API keys

## Verifying Your Setup

### Test OpenAI API Key

```python
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Test the connection
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello"}]
)
print("OpenAI API Key is valid!")
```

### Test Unified.to API Key

```python
import requests
import os
from dotenv import load_dotenv

load_dotenv()

headers = {
    "Authorization": f"Bearer {os.getenv('UNIFIED_API_KEY')}",
    "Content-Type": "application/json"
}

url = f"{os.getenv('UNIFIED_API_BASE_URL')}/hris/{os.getenv('UNIFIED_WORKSPACE_ID')}/employees"
response = requests.get(url, headers=headers)

if response.status_code == 200:
    print("Unified.to API Key is valid!")
else:
    print(f"Error: {response.status_code} - {response.text}")
```

## Environment Variable Reference

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for AI agent | `sk-...` |
| `UNIFIED_API_KEY` | Unified.to API key for HRIS | `your-api-key` |
| `UNIFIED_WORKSPACE_ID` | Unified.to workspace ID | `workspace-123` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `UNIFIED_API_BASE_URL` | Unified.to API base URL | `https://api.unified.to` |
| `ENVIRONMENT` | Environment mode | `production` |
| `PORT` | API server port | `8000` |
| `HOST` | API server host | `0.0.0.0` |
| `ALLOWED_ORIGINS` | CORS allowed origins | `*` |
| `TRUSTED_HOSTS` | Trusted hosts for requests | `*` |

## Security Best Practices

1. **Never commit `.env` file** to version control
2. **Use different API keys** for development and production
3. **Rotate API keys** regularly
4. **Restrict API key permissions** when possible
5. **Use environment-specific configurations** for different deployments

## Troubleshooting

### Issue: "OpenAI API key not found"
- **Solution**: Make sure `.env` file exists and `OPENAI_API_KEY` is set
- **Check**: Verify the key starts with `sk-`

### Issue: "Unified.to API configuration missing"
- **Solution**: Set both `UNIFIED_API_KEY` and `UNIFIED_WORKSPACE_ID` in `.env`
- **Check**: Verify credentials in Unified.to dashboard

### Issue: "401 Unauthorized" from Unified.to
- **Solution**: Check that your API key is valid and has proper permissions
- **Check**: Verify workspace ID matches your account

### Issue: "Module not found" errors
- **Solution**: Install dependencies: `pip install -r requirements.txt`

## Next Steps

Once your environment is set up:
1. Run the interactive demo: `python hrSupportAgent.py`
2. Start the API server: `python api.py`
3. Test the API: Visit `http://localhost:8000/docs`

## Additional Resources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Unified.to API Documentation](https://docs.unified.to)
- [Unified.to HRIS Overview](https://docs.unified.to/hris/overview)


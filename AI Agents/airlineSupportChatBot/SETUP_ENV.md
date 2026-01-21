# Environment Setup Guide

## Error: Incorrect API Key

If you see this error:
```
Incorrect API key provided: your_openai_api_key_here
```

It means your `.env` file still has placeholder values instead of actual API keys.

## How to Fix

### Step 1: Create or Edit .env File

```bash
cd /Users/mrinalchaudhari/projects/Gen-AI-projects/AI\ Agents/airlineSupportChatBot

# If .env doesn't exist, copy from example
cp env.example .env
```

### Step 2: Edit .env File

Open `.env` file in any text editor:

```bash
# Option 1: Using nano
nano .env

# Option 2: Using TextEdit (macOS)
open -a TextEdit .env

# Option 3: Using VS Code
code .env
```

### Step 3: Replace Placeholder Values

Find these lines in `.env`:

```bash
OPENAI_API_KEY=your_openai_api_key_here
FLIGHT_API_KEY=your_flight_api_key_here
FLIGHT_API_BASE_URL=https://api.api-ninjas.com
```

Replace with your actual keys:

```bash
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx  # Your actual OpenAI API key
FLIGHT_API_KEY=your_actual_api_ninjas_key_here   # Your API Ninjas key (optional)
FLIGHT_API_BASE_URL=https://api.api-ninjas.com   # Base URL (already correct)
```

### Step 4: Get Your OpenAI API Key

1. Go to: https://platform.openai.com/account/api-keys
2. Sign in to your OpenAI account
3. Click "Create new secret key"
4. Copy the key (it starts with `sk-proj-` or `sk-`)
5. Paste it in your `.env` file (no quotes needed)

### Step 5: Save and Test

```bash
# Save the .env file

# Test the setup
python airlineCustomerService.py
```

## Important Notes

⚠️ **Never commit .env to git** - it contains sensitive keys!

The `.env` file should already be in `.gitignore` to prevent accidental commits.

## Quick Setup Command

```bash
# Navigate to project
cd /Users/mrinalchaudhari/projects/Gen-AI-projects/AI\ Agents/airlineSupportChatBot

# Create .env if it doesn't exist
if [ ! -f .env ]; then
  cp env.example .env
  echo "✅ Created .env file from example"
  echo "⚠️  Please edit .env and add your actual API keys"
else
  echo "✅ .env file already exists"
fi

# Open .env file for editing
open -a TextEdit .env  # macOS
# or
nano .env  # Linux/macOS terminal
```

## Verify Setup

After setting your keys, verify:

```bash
# Check if .env has actual keys (not placeholders)
grep -v "your_openai_api_key_here" .env | grep "OPENAI_API_KEY"
```

If you see a key that doesn't start with `your_`, you're good!

## Common Issues

1. **Still seeing placeholder**: Make sure you saved the `.env` file
2. **Key not working**: Double-check you copied the entire key (no spaces)
3. **Wrong key format**: OpenAI keys start with `sk-proj-` or `sk-`
4. **File not found**: Make sure you're in the correct directory


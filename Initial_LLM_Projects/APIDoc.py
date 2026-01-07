import os
import json
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load environment variables from .env
load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError("No API key found. Please set OPENAI_API_KEY in your .env")

# 2. Initialize OpenAI client (key read from env)
client = OpenAI()

# 3. Helper: load API spec or source code from a file
def load_api_input(path: str) -> str:
    """
    Load API info from a file.
    - If it's .json: treat as OpenAPI JSON and pretty-print.
    - Otherwise: treat as raw text (e.g., Python/TypeScript code).
    """
    _, ext = os.path.splitext(path)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    if ext.lower() == ".json":
        try:
            data = json.loads(content)
            # Pretty-print JSON so model sees structure clearly
            return json.dumps(data, indent=2)
        except json.JSONDecodeError:
            # Fall back to raw if JSON is invalid
            return content
    else:
        return content


def generate_api_docs(api_text: str, api_name: str = "API") -> str:
    """
    Call the model to generate clear, comprehensive API docs in Markdown.
    """
    system_prompt = f"""
You are an expert API documentation writer.

Write clear, comprehensive, developer-friendly documentation for the given API.
Your goals:
- Make the docs suitable for backend and frontend engineers.
- Be explicit and structured.
- Use Markdown formatting with headings, tables, and code blocks.

Documentation should include (if possible):
1. High-level overview of the {api_name}.
2. Authentication & authorization requirements.
3. Data model / key objects.
4. Endpoint reference:
   - Method + path (e.g., GET /users/{'{id}'})
   - Description
   - Path/query/body parameters (name, type, required, description)
   - Response schema (success + common error responses)
   - Example requests & responses (JSON).
5. Common error codes and troubleshooting notes.
6. Any rate limiting or performance considerations.
7. Best practices / usage tips.

Be concise but complete. Prefer practical examples.
"""

    user_message = f"""
Here is the API definition / code. Please generate full documentation based on it.

------ BEGIN API INPUT ------
{api_text}
------ END API INPUT ------
"""

    response = client.chat.completions.create(
        model="gpt-5-nano",   # or gpt-4.1, gpt-5.1, etc., if you have access
        messages=[
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_message.strip()},
        ]
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    # 4. Example usage: pass in your OpenAPI spec or source file
    # e.g., "openapi.json" or "app.py" or "routes.ts"
    api_file_path = "/Users/mrinalchaudhari/projects/Personal_Projects/openapi.json"  

    api_raw_text = load_api_input(api_file_path)
    docs = generate_api_docs(api_raw_text, api_name="Sample Service API")

    print("==== Generated API Documentation (Markdown) ====\n")
    print(docs)
    print("\n==== End of Documentation ====")

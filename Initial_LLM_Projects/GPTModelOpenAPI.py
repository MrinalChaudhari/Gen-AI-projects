import os
from dotenv import load_dotenv
from openai import OpenAI


# 1. Load environment variables from .env
load_dotenv(override=True)
api_key = os.getenv("OPENAI_API_KEY")

# 2. Basic checks for the API key
if not api_key:
    print("No API key was found - please add OPENAI_API_KEY to your .env file.")
elif not api_key.startswith("sk-proj-"):
    print("An API key was found, but it doesn't start with 'sk-proj-'; please check you're using the right key.")
elif api_key.strip() != api_key:
    print("An API key was found, but it looks like it has spaces/tabs at the start or end – please remove them.")
else:
    print("API key found and looks good so far!")

# 3. Initialize client (OpenAI will pick up the key from env var)
client = OpenAI()

# 4. Build the prompt for LeetCode 253 (Python version)
message = """
You are an expert Java interview assistant.

Problem: LeetCode 253. Meeting Rooms II
Given an array of meeting time intervals [[start, end], ...],
return the minimum number of conference rooms required.

Requirements:
- Use the optimal solution with time complexity O(n log n).
- Use a min-heap (priority queue) over end times.
- Provide a clean Python implementation in a class named Solution
  with the method:
      def minMeetingRooms(self, intervals: List[List[int]]) -> int
- Include the necessary imports.
- Add brief inline comments in the code.
- Return ONLY the Python code, no explanations or markdown.

"""

messages = [{"role": "user", "content": message}]

# 5. Call the model
response = client.chat.completions.create(
    model="gpt-5-nano",  # use the model you have access to
    messages=messages,
)

code = response.choices[0].message.content

# 6. Print the generated code to the terminal
print("==== Generated Python Solution ====\n")
print(code)
print("\n==== End of Solution ====")

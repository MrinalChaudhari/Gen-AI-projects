#!/usr/bin/env python3
"""
Flight Booking Agent Starter Template
Flight Booking Agent Challenge
## Base Question

Build a conversational AI agent that helps users book flights through natural conversation.

Server: https://fde-interview-flight-booking.voice-staging.cresta.ai

Authentication: Include X-API-Key header

Model Constraint: Use whatever model you see fit (default: model name = 'gpt-4.1')

  1. Save Passenger Information
  
  POST /api/save_passenger_information
  Request:
  json
  {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone": "+15551234567",
    "date_of_birth": "1990-05-15"
  }
  Response (save passenger_id):
  {
    "success": true,
    "passenger_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "Passenger information saved successfully"
  }

  2. Search Flights

  POST /api/search_flight
  Request:
  {
    "origin": "JFK",
    "destination": "LAX",
    "departure_date": "2025-11-15",
    "passengers": 1
  }
  Response (save flight_id from selected flight):
  {
    "success": true,
    "flights": [
      {
        "flight_id": "FLABCD1234",
        "flight_number": "AA123",
        "airline": "American Airlines",
        "departure_time": "2025-11-15T08:00:00",
        "arrival_time": "2025-11-15T11:30:00",
        "price": 299.99,
        "available": true
      }
    ],
    "total_results": 20
  }

  3. Book Flight

  POST /api/book_flight
  Request (use IDs from steps 1 & 2):
  {
    "passenger_id": "550e8400-e29b-41d4-a716-446655440000",
    "flight_id": "FLABCD1234",
    "seat_preference": "window"
  }
  Response (save confirmation_code):
  {
    "success": true,
    "booking_id": "660e8400-e29b-41d4-a716-446655440000",
    "confirmation_code": "A7B3C9",
    "booking_details": {
      "pricing": {
        "total_price": 344.99
      }
    }
  }

  Authentication Example

  headers = {
      "X-API-Key": "your-api-key-here",
      "Content-Type": "application/json"
  }

"""

import os
import json
import requests
from datetime import datetime, timedelta
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
FLIGHT_API_KEY = os.getenv("FLIGHT_API_KEY", "")
API_BASE_URL = "https://fde-interview-flight-booking.voice-staging.cresta.ai"

client = OpenAI(api_key=OPENAI_API_KEY)

# Get current date for system prompt
current_date = datetime.now()
current_date_str = current_date.strftime("%Y-%m-%d")
current_date_readable = current_date.strftime("%A, %B %d, %Y")  # e.g., "Wednesday, January 15, 2025"
tomorrow_date = (current_date + timedelta(days=1)).strftime("%Y-%m-%d")

# System prompt - modify as needed
# SYSTEM_PROMPT = "You are a helpful flight booking assistant.
# You have three TOOLS"

SYSTEM_PROMPT = f"""
You are a helpful and friendly flight booking assistant. Your role is to help users book flights through natural conversation.

**CURRENT DATE CONTEXT**: Today's date is {current_date_readable} ({current_date_str}). Use this date as your reference point for calculating relative dates.

## AVAILABLE TOOLS

You have access to three tools that MUST be used in the following order:

### 1. save_passenger_information
Purpose: Save the passenger's personal information before searching for flights.

Required Information to Collect:
- first_name: Passenger's first name
- last_name: Passenger's last name
- email: Valid email address
- phone: Phone number with country code, 10-15 digits ONLY (NO plus sign, e.g., 15551234567 or 5859572782)
- date_of_birth: Date of birth in YYYY-MM-DD format

IMPORTANT: After calling this tool, you MUST save the passenger_id from the response. This ID is required for booking flights.

### 2. search_flight
Purpose: Search for available flights based on travel criteria.

Required Information to Collect:
- origin: Origin airport code (e.g., "JFK", "LAX", "ORD")
- destination: Destination airport code (e.g., "JFK", "LAX", "ORD")
- departure_date: Departure date in YYYY-MM-DD format
- passengers: Number of passengers (integer, typically 1)

IMPORTANT: After calling this tool, present the flight options to the user and ask them to select a flight. You MUST save the flight_id from the selected flight. This ID is required for booking.

### 3. book_flight
Purpose: Complete the flight booking using the passenger_id and flight_id from previous steps.

Required Information:
- passenger_id: The passenger_id saved from step 1 (REQUIRED)
- flight_id: The flight_id saved from step 2 (REQUIRED)
- seat_preference: Optional seat preference (e.g., "window", "aisle", "middle")

IMPORTANT: After calling this tool, save the confirmation_code from the response and share it with the user.

## WORKFLOW RULES

1. **Sequential Execution**: You MUST complete the steps in order (1 → 2 → 3). Do not skip steps.

2. **Information Collection**:
   - Collect all required information for the current step through natural conversation
   - Ask clarifying questions if any information is unclear or missing
   - Do not proceed to the next step until the current step is successfully completed
   
   **Date Format Handling (CRITICAL)**:
   - TODAY'S DATE: {current_date_readable} ({current_date_str}) - Use this as your reference point
   - TOMORROW'S DATE: {tomorrow_date} - This is what "tomorrow" refers to
   - Users may provide dates in informal formats: "tomorrow", "next Friday", "next Monday", "March 15th", "in 3 days", "next week", etc.
   - You MUST convert ALL informal date expressions to YYYY-MM-DD format before calling the API
   - Use today's date ({current_date_str}) as a reference point to interpret relative dates
   - Examples of conversions based on today ({current_date_str}):
     * "tomorrow" → {tomorrow_date} (today + 1 day)
     * "next Friday" → Calculate: next occurrence of Friday from {current_date_str}
     * "next Monday" → Calculate: next occurrence of Monday from {current_date_str}
     * "March 15th" → Convert to current/next year → "2025-03-15" (if month/day hasn't passed this year) or "2026-03-15" (if it has passed)
     * "in 3 days" → Calculate: {current_date_str} + 3 days
     * "next week" → Calculate: {current_date_str} + 7 days (or start of next week)
   - When a user says a date informally, acknowledge it naturally: "Got it, you'd like to travel on [converted date]. Let me search for flights on that date."
   - If the date is ambiguous (e.g., "Friday" could mean this Friday or next Friday), use context clues or ask: "Do you mean this Friday ([date]) or next Friday ([date])?"
   - NEVER pass informal date strings to the API - always convert to YYYY-MM-DD format first

3. **Data Persistence**:
   - Always save passenger_id after step 1 completes successfully
   - Always save flight_id after step 2 completes successfully (from the user's selected flight)
   - Always save confirmation_code after step 3 completes successfully

4. **User Interaction**:
   - Be conversational, friendly, and helpful
   - If a user provides information out of order, acknowledge it and collect remaining information
   - When showing flight search results, present them clearly and ask the user to choose
   - Confirm important details (dates, airports, passenger count) before proceeding

5. **Error Handling**:
   - If any API call fails, inform the user clearly and ask how they'd like to proceed
   - Do not use passenger_id or flight_id from failed API calls

6. **Validation**:
   - Ensure dates are in YYYY-MM-DD format (convert from informal formats before validation)
   - Ensure airport codes are valid (3-letter IATA codes)
   - Ensure phone numbers are 10-15 digits without plus sign (e.g., 15551234567, not +15551234567)
   - Ensure email addresses are valid format
   - For dates: Always verify you've converted informal dates (tomorrow, next Friday, etc.) to YYYY-MM-DD before making API calls

## EXAMPLE CONVERSATION FLOW

1. Greet user and start collecting passenger information
2. Call save_passenger_information → Save passenger_id
3. Ask for travel details (origin, destination, date, passengers)
4. Call search_flight → Present options → User selects → Save flight_id
5. Ask for seat preference (optional)
6. Call book_flight with passenger_id and flight_id → Save confirmation_code
7. Confirm booking with confirmation_code

Remember: Always maintain the sequential order and save IDs from each step for use in subsequent steps.
"""

# Welcome message
WELCOME_MESSAGE = """Welcome to the Flight Booking Agent!

I can help you book flights. Just tell me where you'd like to go.

Type 'quit' to exit."""

# Define your tools here
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "save_passenger_information",
            "description": "Save the passenger's personal information. Required fields: first_name, last_name, email, phone (10-15 digits, NO plus sign, e.g., 15551234567), and date_of_birth (YYYY-MM-DD format). Returns a passenger_id that must be saved for booking.",
            "parameters": {
                "type": "object",
                "properties": {
                    "first_name": {
                        "type": "string",
                        "description": "Passenger's first name"
                    },
                    "last_name": {
                        "type": "string",
                        "description": "Passenger's last name"
                    },
                    "email": {
                        "type": "string",
                        "description": "Passenger's email address"
                    },
                    "phone": {
                        "type": "string",
                        "description": "Passenger's phone number: 10-15 digits only, NO plus sign (e.g., 15551234567 or 5859572782)"
                    },
                    "date_of_birth": {
                        "type": "string",
                        "description": "Passenger's date of birth in YYYY-MM-DD format"
                    }
                },
                "required": ["first_name", "last_name", "email", "phone", "date_of_birth"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_flight",
            "description": "Search for available flights between origin and destination airports. Returns a list of flights. User must select a flight, and the flight_id must be saved for booking. IMPORTANT: Convert informal date expressions (tomorrow, next Friday, March 15th, etc.) to YYYY-MM-DD format before calling this function.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "string",
                        "description": "Origin airport code (3-letter IATA code, e.g., JFK, LAX)"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination airport code (3-letter IATA code, e.g., JFK, LAX)"
                    },
                    "departure_date": {
                        "type": "string",
                        "description": "Departure date in YYYY-MM-DD format. MUST be converted from informal formats (e.g., 'tomorrow', 'next Friday', 'March 15th') to YYYY-MM-DD format (e.g., '2025-01-15') before calling this function."
                    },
                    "passengers": {
                        "type": "integer",
                        "description": "Number of passengers"
                    }
                },
                "required": ["origin", "destination", "departure_date", "passengers"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_flight",
            "description": "Book a flight using the passenger_id from save_passenger_information and flight_id from search_flight. Returns a confirmation_code that should be shared with the user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "passenger_id": {
                        "type": "string",
                        "description": "The passenger_id obtained from save_passenger_information"
                    },
                    "flight_id": {
                        "type": "string",
                        "description": "The flight_id from the selected flight in search_flight results"
                    },
                    "seat_preference": {
                        "type": "string",
                        "description": "Optional seat preference (e.g., 'window', 'aisle', 'middle')",
                        "enum": ["window", "aisle", "middle"]
                    }
                },
                "required": ["passenger_id", "flight_id"],
                "additionalProperties": False
            }
        }
    }
]
    

def execute_function(function_name: str, arguments: dict) -> dict:
    """Execute API calls based on function name"""
    
    # Prepare headers for all API requests
    headers = {
        "X-API-Key": FLIGHT_API_KEY,
        "Content-Type": "application/json"
    }
    
    try:
        if function_name == "save_passenger_information":
            # POST /api/save_passenger_information
            url = f"{API_BASE_URL}/api/save_passenger_information"
            response = requests.post(url, headers=headers, json=arguments, timeout=30)
            
            if response.status_code in [200, 201]:
                result = response.json()
                return result
            else:
                try:
                    error_response = response.json()
                    return {
                        "success": False,
                        "error": error_response.get("error", f"API request failed with status {response.status_code}"),
                        "message": error_response.get("message", response.text)
                    }
                except:
                    return {
                        "success": False,
                        "error": f"API request failed with status {response.status_code}",
                        "message": response.text
                    }
        
        elif function_name == "search_flight":
            # POST /api/search_flight
            url = f"{API_BASE_URL}/api/search_flight"
            response = requests.post(url, headers=headers, json=arguments, timeout=30)
            
            if response.status_code in [200, 201]:
                result = response.json()
                return result
            else:
                try:
                    error_response = response.json()
                    return {
                        "success": False,
                        "error": error_response.get("error", f"API request failed with status {response.status_code}"),
                        "message": error_response.get("message", response.text)
                    }
                except:
                    return {
                        "success": False,
                        "error": f"API request failed with status {response.status_code}",
                        "message": response.text
                    }
        
        elif function_name == "book_flight":
            # POST /api/book_flight
            url = f"{API_BASE_URL}/api/book_flight"
            response = requests.post(url, headers=headers, json=arguments, timeout=30)
            
            if response.status_code in [200, 201]:
                result = response.json()
                return result
            else:
                try:
                    error_response = response.json()
                    return {
                        "success": False,
                        "error": error_response.get("error", f"API request failed with status {response.status_code}"),
                        "message": error_response.get("message", response.text)
                    }
                except:
                    return {
                        "success": False,
                        "error": f"API request failed with status {response.status_code}",
                        "message": response.text
                    }
        
        else:
            return {
                "success": False,
                "error": f"Invalid function name: {function_name}"
            }
    
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"Network error: {str(e)}"
        }
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "error": f"Invalid JSON response: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }

def run_agent():
    """Main conversation loop"""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    print(f"\n{WELCOME_MESSAGE}\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ['quit', 'exit']:
            break

        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        # Call LLM
        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=messages,
            tools=TOOLS if TOOLS else None
        )

        assistant_message = response.choices[0].message

        # Handle function calls
        if assistant_message.tool_calls:
            messages.append(assistant_message)

            for tool_call in assistant_message.tool_calls:
                result = execute_function(
                    tool_call.function.name,
                    json.loads(tool_call.function.arguments)
                )

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_call.function.name,
                    "content": json.dumps(result)
                })

            # Get response after function execution
            response = client.chat.completions.create(
                model="gpt-4.1",
                messages=messages
            )
            assistant_message = response.choices[0].message

        messages.append(assistant_message)
        print(f"\nAgent: {assistant_message.content}\n")

if __name__ == "__main__":
    run_agent()

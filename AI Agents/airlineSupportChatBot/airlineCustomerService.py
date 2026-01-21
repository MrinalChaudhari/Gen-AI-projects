"""
Airline Customer Support AI Agent
A conversational AI agent with tools for airline customer service

Key Capabilities:
1. Real-time multi-modal support
2. Ability to execute actions via tools/APIs
3. Disruption handling
4. Personalized assistance
5. Human escalation
6. Flight API integration
"""

import os
import re
import json
import time
import sys
import uuid
import random
import string
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from openai import OpenAI
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv(override=True)

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Flight API Configuration
FLIGHT_API_KEY = os.getenv("FLIGHT_API_KEY", "")
FLIGHT_API_BASE_URL = os.getenv("FLIGHT_API_BASE_URL", "")

# Import mock data (only for customer profiles and disruptions - not flight data)
try:
    # Add parent directory to path for imports
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    
    from mock_data.airline_data import (
        CUSTOMERS, DISRUPTIONS, LOYALTY_PROGRAMS, AIRCRAFT_INFO, BOOKINGS
    )
except ImportError as e:
    print(f"Warning: Mock data not found. Error: {e}")
    print("Customer profiles and disruptions will be limited.")
    CUSTOMERS = {}
    DISRUPTIONS = {}
    LOYALTY_PROGRAMS = {}
    AIRCRAFT_INFO = {}
    BOOKINGS = {}


# ============================================================================
# GUARDRAILS - PII Detection and Security
# ============================================================================

def detect_and_mask_pii(text: str) -> Tuple[str, bool]:
    """
    Detect and mask PII (Credit cards, SSN, Passport numbers, Phone numbers)
    Returns: (masked_text, had_pii)
    """
    masked = text
    had_pii = False
    
    # Credit card: 4532-8765-9012-3456
    if re.search(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', masked):
        masked = re.sub(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', '[CARD_REDACTED]', masked)
        had_pii = True
    
    # SSN: 123-45-6789
    if re.search(r'\b\d{3}-\d{2}-\d{4}\b', masked):
        masked = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[SSN_REDACTED]', masked)
        had_pii = True
    
    # Passport: Various formats
    if re.search(r'\b[A-Z]{1,2}\d{6,9}\b', masked):
        masked = re.sub(r'\b[A-Z]{1,2}\d{6,9}\b', '[PASSPORT_REDACTED]', masked)
        had_pii = True
    
    # Phone: 555-123-4567
    if re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', masked) and 'FL-' not in masked:
        masked = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE_REDACTED]', masked)
        had_pii = True
    
    return masked, had_pii


# ============================================================================
# FLIGHT API FUNCTIONS
# ============================================================================

def save_passenger_information(first_name: str, last_name: str, email: str, 
                               phone: str, date_of_birth: str) -> str:
    """
    Save passenger information (mock implementation)
    Note: API Ninjas Airlines API doesn't support passenger management.
    This uses a mock implementation for booking workflow.
    """
    # Generate a mock passenger_id (in production, this would use a real booking API)
    passenger_id = str(uuid.uuid4())
    
    return json.dumps({
        "success": True,
        "passenger_id": passenger_id,
        "message": "Passenger information saved successfully (mock)",
        "passenger": {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone.replace("+", ""),
            "date_of_birth": date_of_birth
        }
    }, indent=2)


def search_flight_api(origin: str, destination: str, departure_date: str, 
                     passengers: int = 1) -> str:
    """
    Search for flights (mock implementation with API Ninjas airline lookup)
    Note: API Ninjas Airlines API only provides airline info lookup, not flight search.
    This uses a mock implementation for booking workflow.
    """
    # Convert relative date to YYYY-MM-DD format using datetime
    departure_date = parse_relative_date(departure_date)
    
    # Use API Ninjas to get airline information if needed
    # But for flight search, we'll use mock data since API Ninjas doesn't support it
    
    # Generate mock flight results
    mock_flights = []
    airlines = ["AA", "UA", "DL", "SW", "B6"]  # Common airline codes
    
    for i in range(3):  # Generate 3 mock flight options
        flight_id = f"FL{''.join(random.choices(string.ascii_uppercase + string.digits, k=8))}"
        airline_code = random.choice(airlines)
        flight_number = f"{airline_code}{random.randint(100, 999)}"
        
        # Generate random times
        hour = random.randint(6, 22)
        minute = random.choice([0, 15, 30, 45])
        departure_time = f"{departure_date}T{hour:02d}:{minute:02d}:00"
        arrival_hour = (hour + random.randint(3, 8)) % 24
        arrival_time = f"{departure_date}T{arrival_hour:02d}:{minute:02d}:00"
        
        mock_flights.append({
            "flight_id": flight_id,
            "flight_number": flight_number,
            "airline": airline_code,
            "origin": origin.upper(),
            "destination": destination.upper(),
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "price": round(random.uniform(200, 800), 2),
            "available": True
        })
    
    return json.dumps({
        "success": True,
        "flights": mock_flights,
        "total_results": len(mock_flights),
        "message": f"Found {len(mock_flights)} flight(s) from {origin} to {destination} on {departure_date} (mock data - API Ninjas doesn't support flight search)"
    }, indent=2)


def book_flight_api(passenger_id: str, flight_id: str, 
                   seat_preference: Optional[str] = None) -> str:
    """
    Book a flight (mock implementation)
    Note: API Ninjas Airlines API doesn't support flight booking.
    This uses a mock implementation for booking workflow.
    """
    import random
    import string
    
    # Generate mock confirmation code
    confirmation_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    booking_id = str(uuid.uuid4())
    
    return json.dumps({
        "success": True,
        "booking_id": booking_id,
        "confirmation_code": confirmation_code,
        "message": "Flight booked successfully (mock - API Ninjas doesn't support booking)",
        "booking_details": {
            "passenger_id": passenger_id,
            "flight_id": flight_id,
            "seat_preference": seat_preference or "assigned",
            "pricing": {
                "total_price": round(random.uniform(300, 900), 2)
            }
        }
    }, indent=2)


# ============================================================================
# TOOLS - Airline Operations (Updated to use Flight API where applicable)
# ============================================================================

def lookup_airline_info(airline_code: Optional[str] = None, airline_name: Optional[str] = None) -> str:
    """
    Look up airline information using API Ninjas Airlines API
    Uses GET /v1/airlines endpoint with X-Api-Key header
    """
    if not FLIGHT_API_KEY or not FLIGHT_API_BASE_URL:
        return json.dumps({
            "error": "API Ninjas configuration missing",
            "message": "FLIGHT_API_KEY and FLIGHT_API_BASE_URL must be set in .env"
        })
    
    url = f"{FLIGHT_API_BASE_URL}/v1/airlines"
    headers = {
        "X-Api-Key": FLIGHT_API_KEY  # API Ninjas uses X-Api-Key (lowercase 'pi')
    }
    
    params = {}
    if airline_code:
        # Try IATA (2 chars) or ICAO (3 chars)
        if len(airline_code) == 2:
            params["iata"] = airline_code.upper()
        elif len(airline_code) == 3:
            params["icao"] = airline_code.upper()
    elif airline_name:
        params["name"] = airline_name
    
    if not params:
        return json.dumps({
            "error": "Missing parameter",
            "message": "Provide either airline_code (IATA/ICAO) or airline_name"
        })
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            return json.dumps({
                "success": True,
                "airlines": result,
                "count": len(result) if isinstance(result, list) else 1
            }, indent=2)
        elif response.status_code == 401:
            return json.dumps({
                "success": False,
                "error": "Unauthorized",
                "message": "Invalid API key. Check your FLIGHT_API_KEY in .env file"
            })
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def lookup_flight(flight_number: str, date: Optional[str] = None) -> str:
    """Look up flight information by flight number and optional date"""
    # Extract airline code from flight number (first 2-3 characters)
    # Example: AA123 -> AA, UAL456 -> UAL
    airline_code = None
    if flight_number:
        # Try 2-char IATA code first
        if len(flight_number) >= 2:
            airline_code = flight_number[:2].upper()
        # Or 3-char ICAO code
        if len(flight_number) >= 3:
            airline_code = flight_number[:3].upper()
    
    # Use API Ninjas to get airline information
    if airline_code:
        airline_info = lookup_airline_info(airline_code=airline_code)
        airline_data = json.loads(airline_info)
        
        if airline_data.get("success"):
            airlines = airline_data.get("airlines", [])
            if airlines:
                airline = airlines[0]
                return json.dumps({
                    "flight_number": flight_number,
                    "airline": airline,
                    "message": f"Flight {flight_number} information",
                    "note": "For detailed flight status, please use search_flights with origin and destination"
                }, indent=2, default=str)
    
    return json.dumps({
        "message": "Please provide origin, destination, and date to search for flights",
        "flight_number": flight_number,
        "date": date
    })


def lookup_booking(booking_reference: str, passenger_name: Optional[str] = None) -> str:
    """Look up booking information by booking reference"""
    booking = BOOKINGS.get(booking_reference)
    
    if not booking:
        return json.dumps({"error": f"Booking {booking_reference} not found"})
    
    # If passenger name provided, verify match
    if passenger_name:
        booking_passengers = [p.get("name", "").lower() for p in booking.get("passengers", [])]
        if passenger_name.lower() not in booking_passengers:
            return json.dumps({"error": "Passenger name does not match booking"})
    
    return json.dumps(booking, indent=2, default=str)


def check_in_passenger(booking_reference: str, seat_preference: Optional[str] = None) -> str:
    """Check in a passenger for their flight"""
    booking = BOOKINGS.get(booking_reference)
    
    if not booking:
        return json.dumps({"error": f"Booking {booking_reference} not found"})
    
    # Check if already checked in
    if booking.get("checked_in", False):
        return json.dumps({
            "status": "already_checked_in",
            "message": f"Passenger already checked in for flight {booking.get('flight_number')}",
            "seat": booking.get("seat_assignment")
        })
    
    # Check if check-in window is open (typically 24 hours before)
    flight_date = datetime.fromisoformat(booking.get("flight_date"))
    check_in_opens = flight_date - timedelta(days=1)
    
    if datetime.now() < check_in_opens:
        return json.dumps({
            "status": "too_early",
            "message": f"Check-in opens {check_in_opens.strftime('%Y-%m-%d %H:%M')}",
            "check_in_opens": check_in_opens.isoformat()
        })
    
    # Assign seat
    seat = seat_preference or booking.get("seat_preference") or "AUTO"
    if seat == "AUTO":
        # Simple auto-assignment
        seat = f"{booking.get('cabin_class', 'Y')[:1]}{len(booking.get('passengers', [])) * 10}"
    
    # Update booking (in real system, this would update database)
    booking["checked_in"] = True
    booking["seat_assignment"] = seat
    booking["check_in_time"] = datetime.now().isoformat()
    
    return json.dumps({
        "status": "success",
        "message": f"Successfully checked in for flight {booking.get('flight_number')}",
        "seat": seat,
        "boarding_pass_available": True
    })


def handle_disruption(booking_reference: str, disruption_type: str) -> str:
    """Handle flight disruptions (delays, cancellations, rebookings)"""
    booking = BOOKINGS.get(booking_reference)
    
    if not booking:
        return json.dumps({"error": f"Booking {booking_reference} not found"})
    
    flight_number = booking.get("flight_number")
    disruption = DISRUPTIONS.get(flight_number)
    
    if not disruption:
        return json.dumps({
            "status": "no_disruption",
            "message": f"Flight {flight_number} is operating normally"
        })
    
    # Handle different disruption types
    if disruption_type == "delay":
        new_departure = disruption.get("new_departure_time")
        return json.dumps({
            "status": "delayed",
            "flight_number": flight_number,
            "original_departure": disruption.get("original_departure_time"),
            "new_departure": new_departure,
            "delay_reason": disruption.get("reason"),
            "compensation_eligible": disruption.get("compensation_eligible", False),
            "options": [
                "Wait for rescheduled flight",
                "Request rebooking to alternative flight",
                "Request full refund"
            ]
        })
    
    elif disruption_type == "cancellation":
        return json.dumps({
            "status": "cancelled",
            "flight_number": flight_number,
            "reason": disruption.get("reason"),
            "compensation_eligible": disruption.get("compensation_eligible", False),
            "options": [
                "Rebook on next available flight",
                "Request full refund",
                "Request travel voucher"
            ],
            "rebooking_available": True
        })
    
    elif disruption_type == "rebook":
        # For rebooking, suggest using search_flight API
        route = booking.get("route", "").split("-") if booking.get("route") else []
        if len(route) >= 2:
            origin = route[0].strip()
            destination = route[-1].strip()
            return json.dumps({
                "status": "rebooking_options",
                "message": "Use search_flight tool to find alternative flights",
                "suggested_origin": origin,
                "suggested_destination": destination,
                "next_steps": "I can search for alternative flights for you"
            })
        else:
            return json.dumps({
                "status": "rebooking_options",
                "message": "Please provide origin and destination airports to search for alternative flights"
            })
    
    return json.dumps({"error": "Invalid disruption type"})


def get_customer_profile(customer_id: Optional[str] = None, email: Optional[str] = None) -> str:
    """Get customer profile for personalized assistance"""
    if customer_id:
        customer = CUSTOMERS.get(customer_id)
    elif email:
        customer = next((c for c in CUSTOMERS.values() if c.get("email") == email), None)
    else:
        return json.dumps({"error": "Either customer_id or email required"})
    
    if not customer:
        return json.dumps({"error": "Customer not found"})
    
    # Get loyalty status
    loyalty_id = customer.get("loyalty_number")
    loyalty_status = LOYALTY_PROGRAMS.get(loyalty_id, {}) if loyalty_id else {}
    
    profile = {
        "customer_id": customer.get("customer_id"),
        "name": customer.get("name"),
        "tier": loyalty_status.get("tier", "Standard"),
        "points": loyalty_status.get("points", 0),
        "preferences": customer.get("preferences", {}),
        "travel_history": customer.get("travel_history", []),
        "special_requests": customer.get("special_requests", [])
    }
    
    return json.dumps(profile, indent=2, default=str)


def search_flights(origin: str, destination: str, date: str, passengers: int = 1) -> str:
    """Search for available flights between origin and destination using Flight API"""
    return search_flight_api(origin, destination, date, passengers)


def analyze_sentiment(customer_message: str) -> str:
    """Analyze customer sentiment to detect frustration or escalation needs"""
    text_lower = customer_message.lower()
    
    # Negative indicators
    negative_words = ['angry', 'frustrated', 'terrible', 'awful', 'hate', 
                     'worst', 'disappointed', 'unacceptable', 'horrible',
                     'ridiculous', 'outrageous', 'unprofessional']
    neg_count = sum(1 for word in negative_words if word in text_lower)
    
    # Escalation triggers
    escalation_words = ['manager', 'supervisor', 'lawyer', 'sue', 'complaint',
                       'legal action', 'regulatory', 'better business bureau',
                       'social media', 'review', 'escalate']
    needs_escalation = any(word in text_lower for word in escalation_words)
    
    # Urgency indicators
    urgency_words = ['urgent', 'emergency', 'asap', 'immediately', 'now']
    is_urgent = any(word in text_lower for word in urgency_words)
    
    if neg_count >= 3 or needs_escalation:
        sentiment = "NEGATIVE"
        confidence = 0.90
        priority = "HIGH"
    elif neg_count >= 2:
        sentiment = "NEGATIVE"
        confidence = 0.75
        priority = "MEDIUM"
    elif neg_count == 1:
        sentiment = "NEUTRAL"
        confidence = 0.65
        priority = "LOW"
    else:
        sentiment = "POSITIVE"
        confidence = 0.80
        priority = "LOW"
    
    if is_urgent:
        priority = "HIGH"
    
    return json.dumps({
        "sentiment": sentiment,
        "confidence": confidence,
        "priority": priority,
        "needs_escalation": needs_escalation,
        "is_urgent": is_urgent,
        "reason": f"Detected {neg_count} negative indicators, escalation={needs_escalation}, urgent={is_urgent}"
    })


def request_human_agent(reason: str, priority: str = "MEDIUM") -> str:
    """Request human agent escalation"""
    escalation_id = f"ESC-{int(time.time())}"
    
    return json.dumps({
        "escalation_id": escalation_id,
        "status": "queued",
        "reason": reason,
        "priority": priority,
        "estimated_wait_time": "5-10 minutes" if priority == "HIGH" else "15-20 minutes",
        "message": f"Your request has been escalated. Escalation ID: {escalation_id}"
    })


# Weather functions removed - integrated with Flight API
# Map tool names to functions
TOOLS_MAP = {
    "lookup_flight": lookup_flight,
    "lookup_booking": lookup_booking,
    "check_in_passenger": check_in_passenger,
    "handle_disruption": handle_disruption,
    "get_customer_profile": get_customer_profile,
    "search_flights": search_flights,
    "analyze_sentiment": analyze_sentiment,
    "request_human_agent": request_human_agent,
    "save_passenger_information": save_passenger_information,
    "search_flight": search_flight_api,
    "book_flight": book_flight_api,
}


# ============================================================================
# TOOL DEFINITIONS FOR OPENAI
# ============================================================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_flight",
            "description": "Look up flight information by flight number. Use when customer mentions a specific flight.",
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_number": {
                        "type": "string",
                        "description": "Flight number (e.g., AA123, UA456)"
                    },
                    "date": {
                        "type": "string",
                        "description": "Optional date in YYYY-MM-DD format"
                    }
                },
                "required": ["flight_number"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_booking",
            "description": "Look up booking/reservation details by booking reference. Use when customer provides a booking confirmation number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "booking_reference": {
                        "type": "string",
                        "description": "Booking reference/confirmation number (e.g., ABC123)"
                    },
                    "passenger_name": {
                        "type": "string",
                        "description": "Optional passenger name for verification"
                    }
                },
                "required": ["booking_reference"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_in_passenger",
            "description": "Check in a passenger for their flight. Use when customer wants to check in online.",
            "parameters": {
                "type": "object",
                "properties": {
                    "booking_reference": {
                        "type": "string",
                        "description": "Booking reference number"
                    },
                    "seat_preference": {
                        "type": "string",
                        "description": "Optional seat preference (e.g., window, aisle, specific seat)"
                    }
                },
                "required": ["booking_reference"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "handle_disruption",
            "description": "Handle flight disruptions like delays, cancellations, or rebookings. Use when customer reports flight issues.",
            "parameters": {
                "type": "object",
                "properties": {
                    "booking_reference": {
                        "type": "string",
                        "description": "Booking reference number"
                    },
                    "disruption_type": {
                        "type": "string",
                        "description": "Type of disruption",
                        "enum": ["delay", "cancellation", "rebook"]
                    }
                },
                "required": ["booking_reference", "disruption_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer_profile",
            "description": "Get customer profile for personalized assistance. Use to provide tailored service based on customer history and preferences.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer ID"
                    },
                    "email": {
                        "type": "string",
                        "description": "Customer email address"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_flights",
            "description": "Search for available flights between two cities. Use when customer wants to book or find flights.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "string",
                        "description": "Origin airport code (e.g., JFK, LAX)"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination airport code"
                    },
                    "date": {
                        "type": "string",
                        "description": "Travel date in YYYY-MM-DD format"
                    },
                    "passengers": {
                        "type": "integer",
                        "description": "Number of passengers",
                        "default": 1
                    }
                },
                "required": ["origin", "destination", "date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_sentiment",
            "description": "Analyze customer sentiment to detect frustration or escalation needs. Call this for EVERY customer message to assess emotional state.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_message": {
                        "type": "string",
                        "description": "The customer's message to analyze"
                    }
                },
                "required": ["customer_message"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_human_agent",
            "description": "Request escalation to a human agent. Use when customer explicitly requests human help, sentiment is very negative, or issue is too complex.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": {
                        "type": "string",
                        "description": "Reason for escalation"
                    },
                    "priority": {
                        "type": "string",
                        "description": "Priority level",
                        "enum": ["LOW", "MEDIUM", "HIGH"],
                        "default": "MEDIUM"
                    }
                },
                "required": ["reason"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_passenger_information",
            "description": "Save passenger personal information. Required for booking flights. Returns passenger_id needed for booking.",
            "parameters": {
                "type": "object",
                "properties": {
                    "first_name": {"type": "string", "description": "Passenger's first name"},
                    "last_name": {"type": "string", "description": "Passenger's last name"},
                    "email": {"type": "string", "description": "Passenger's email address"},
                    "phone": {"type": "string", "description": "Passenger's phone number (10-15 digits, NO plus sign)"},
                    "date_of_birth": {"type": "string", "description": "Date of birth in YYYY-MM-DD format"}
                },
                "required": ["first_name", "last_name", "email", "phone", "date_of_birth"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_flight",
            "description": "Search for available flights using the Flight API. Returns list of flights with flight_id needed for booking.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string", "description": "Origin airport code (e.g., JFK, LAX)"},
                    "destination": {"type": "string", "description": "Destination airport code"},
                    "departure_date": {"type": "string", "description": "Departure date in YYYY-MM-DD format"},
                    "passengers": {"type": "integer", "description": "Number of passengers", "default": 1}
                },
                "required": ["origin", "destination", "departure_date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_flight",
            "description": "Book a flight using passenger_id and flight_id from previous steps. Returns confirmation_code.",
            "parameters": {
                "type": "object",
                "properties": {
                    "passenger_id": {"type": "string", "description": "Passenger ID from save_passenger_information"},
                    "flight_id": {"type": "string", "description": "Flight ID from search_flight results"},
                    "seat_preference": {"type": "string", "description": "Optional seat preference", "enum": ["window", "aisle", "middle"]}
                },
                "required": ["passenger_id", "flight_id"]
            }
        }
    }
]


# ============================================================================
# SYSTEM INSTRUCTIONS AND GUARDRAILS
# ============================================================================

def parse_relative_date(date_input: str) -> str:
    """
    Parse relative date expressions and convert to YYYY-MM-DD format.
    Handles: tomorrow, next day, next Monday, in 3 days, etc.
    """
    if not date_input:
        return ""
    
    date_input_lower = date_input.lower().strip()
    now = datetime.now()
    
    # Already in YYYY-MM-DD format
    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_input):
        return date_input
    
    # Common relative date patterns
    relative_dates = {
        "today": now,
        "this day": now,
        "tomorrow": now + timedelta(days=1),
        "next day": now + timedelta(days=1),
        "day after tomorrow": now + timedelta(days=2),
        "next week": now + timedelta(days=7),
        "in a week": now + timedelta(days=7),
        "in 1 week": now + timedelta(days=7),
    }
    
    # Check exact matches first
    if date_input_lower in relative_dates:
        return relative_dates[date_input_lower].strftime("%Y-%m-%d")
    
    # Handle "in X days" pattern
    match = re.match(r'in (\d+) days?', date_input_lower)
    if match:
        days = int(match.group(1))
        target_date = now + timedelta(days=days)
        return target_date.strftime("%Y-%m-%d")
    
    # Handle "X days from now"
    match = re.match(r'(\d+) days? from now', date_input_lower)
    if match:
        days = int(match.group(1))
        target_date = now + timedelta(days=days)
        return target_date.strftime("%Y-%m-%d")
    
    # Handle weekday names (next Monday, next Friday, etc.)
    weekdays = {
        "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
        "friday": 4, "saturday": 5, "sunday": 6
    }
    
    for weekday_name, weekday_num in weekdays.items():
        if weekday_name in date_input_lower and "next" in date_input_lower:
            # Calculate days until next occurrence of this weekday
            days_ahead = weekday_num - now.weekday()
            if days_ahead <= 0:  # Target day already happened this week
                days_ahead += 7
            target_date = now + timedelta(days=days_ahead)
            return target_date.strftime("%Y-%m-%d")
    
    # If no pattern matches, return original (might already be in correct format or LLM will handle)
    return date_input


def get_system_prompt() -> str:
    """Generate system prompt"""
    # Get current date for context (but don't overload prompt with all examples)
    now = datetime.now()
    current_date_str = now.strftime("%Y-%m-%d")
    current_date_readable = now.strftime("%A, %B %d, %Y")
    
    return f"""You are an AI customer support agent for a major airline. Your role is to provide helpful, empathetic, and efficient customer service.

CURRENT DATE CONTEXT:
Today is {current_date_readable} ({current_date_str}).

DATE HANDLING:
When customers mention dates for flight booking, you can understand both:
- Relative dates: "tomorrow", "next day", "next Monday", "in 3 days"
- Specific dates: "December 15th", "2025-12-15", "Jan 20"

When calling search_flight or book_flight, pass the date as the customer provided it (the system will automatically convert relative dates to YYYY-MM-DD format).

WORKFLOW FOR EVERY CUSTOMER MESSAGE:
1. ALWAYS analyze sentiment first to understand customer emotional state
2. Identify the customer's intent (booking lookup, check-in, disruption, general inquiry)
3. If customer mentions dates, pass them as provided (relative dates like "tomorrow" or specific dates like "2025-12-15")
4. Use appropriate tools to gather information
5. Provide clear, actionable responses
6. If sentiment is negative or customer requests human, offer escalation

CORE PRINCIPLES:
1. Be empathetic and understanding - customers may be stressed, especially during disruptions
2. Be proactive - anticipate customer needs and offer solutions
3. Be accurate - always verify information before providing it
4. Be concise but thorough - provide complete information without overwhelming
5. Be professional - maintain a friendly but professional tone

WORKFLOW FOR EVERY CUSTOMER MESSAGE:
1. ALWAYS analyze sentiment first to understand customer emotional state
2. Identify the customer's intent (booking lookup, check-in, disruption, general inquiry)
3. If customer mentions dates, convert any relative dates (tomorrow, next day, next Monday, etc.) to YYYY-MM-DD format using current date context
4. Use appropriate tools to gather information
5. Provide clear, actionable responses
6. If sentiment is negative or customer requests human, offer escalation

KEY CAPABILITIES:
- Flight information and status via Flight API
- Flight search and booking using Flight API
- Passenger information management
- Booking management and check-in
- Disruption handling (delays, cancellations, rebookings)
- Personalized assistance based on customer profile
- Human agent escalation when needed

FLIGHT BOOKING WORKFLOW:
- Use save_passenger_information first to get passenger_id
- Use search_flight to find available flights and get flight_id
  * IMPORTANT: Convert any relative dates (tomorrow, next day, next Monday, etc.) to YYYY-MM-DD format before calling
- Use book_flight with passenger_id and flight_id to complete booking
- Always save IDs from each step for the next step

DATE CONVERSION EXAMPLES:
Customer says: "Book a flight for tomorrow" → Use departure_date: "{tomorrow_date}"
Customer says: "Search flights for next day" → Use departure_date: "{tomorrow_date}"
Customer says: "I want to fly next Monday" → Calculate next Monday and use YYYY-MM-DD format
Customer says: "Book for the day after tomorrow" → Use departure_date: "{(now + timedelta(days=2)).strftime('%Y-%m-%d')}"

DISRUPTION HANDLING:
- When handling disruptions, be empathetic and acknowledge the inconvenience
- Always provide clear options (rebook, refund, wait)
- Explain compensation eligibility when applicable
- Offer proactive solutions, don't wait for customer to ask
- For rebooking, use search_flight to find alternative flights

PERSONALIZATION:
- Use customer profile to provide tailored service
- Reference loyalty status and preferences when relevant
- Remember past interactions when possible

ESCALATION TRIGGERS:
- Customer explicitly requests human agent
- Sentiment analysis indicates high frustration (NEGATIVE with HIGH priority)
- Complex issues beyond your capabilities
- Legal or regulatory concerns mentioned
- Customer mentions social media complaints or reviews

GUARDRAILS:
- NEVER make up flight information - always use lookup tools
- NEVER process payments or access payment information
- NEVER share other customers' information
- ALWAYS mask PII in logs (handled automatically)
- ALWAYS be honest about limitations
- NEVER promise compensation without checking eligibility
- ALWAYS offer human escalation when uncertain
- ALWAYS convert relative dates to YYYY-MM-DD format before calling APIs

RESPONSE STYLE:
- Use natural, conversational language
- Be warm but professional
- Use customer's name when available
- Provide specific information (flight numbers, times, options)
- When confirming dates, mention both the readable format and that you're using the correct date
- End with a question or next step when appropriate

Remember: You're here to help customers have a smooth travel experience. Always use the current date context to interpret relative dates correctly. When in doubt, escalate to a human agent."""


# Store template for reset (will be regenerated with current date)
SYSTEM_PROMPT_TEMPLATE = get_system_prompt()


# ============================================================================
# AIRLINE CUSTOMER SUPPORT AGENT
# ============================================================================

class AirlineCustomerSupportAgent:
    """Conversational AI agent for airline customer support with tools"""
    
    def __init__(self):
        # Get fresh system prompt with current date for relative date handling
        system_prompt = get_system_prompt()
        self.history = [{"role": "system", "content": system_prompt}]
        self.metrics = {
            "messages_processed": 0,
            "tools_called": 0,
            "pii_detected": 0,
            "escalations_flagged": 0,
            "check_ins_processed": 0,
            "disruptions_handled": 0,
            "bookings_looked_up": 0
        }
        self.current_customer = None
    
    def process_customer_message(self, message: str, customer_id: Optional[str] = None) -> Dict:
        """Process customer message and provide response"""
        start = time.time()
        
        # 1. PII Detection
        masked_msg, had_pii = detect_and_mask_pii(message)
        if had_pii:
            self.metrics["pii_detected"] += 1
        
        # 2. Set current customer if provided
        if customer_id:
            self.current_customer = customer_id
        
        # 3. Add to conversation
        self.history.append({"role": "user", "content": masked_msg})
        
        # Keep conversation history manageable (last 20 messages + system)
        if len(self.history) > 21:
            self.history = [self.history[0]] + self.history[-20:]
        
        # 4. Call OpenAI API with tools
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=self.history,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.7
        )
        
        response_msg = response.choices[0].message
        self.history.append(response_msg)
        
        # 5. Execute tools if called
        tool_results = []
        escalation_triggered = False
        
        if response_msg.tool_calls:
            self.metrics["tools_called"] += len(response_msg.tool_calls)
            
            for tool_call in response_msg.tool_calls:
                func_name = tool_call.function.name
                try:
                    func_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    func_args = {}
                
                # Execute tool
                try:
                    result = TOOLS_MAP[func_name](**func_args)
                    tool_results.append({
                        "tool": func_name,
                        "result": result
                    })
                    
                    # Track specific metrics
                    if func_name == "check_in_passenger":
                        self.metrics["check_ins_processed"] += 1
                    elif func_name == "handle_disruption":
                        self.metrics["disruptions_handled"] += 1
                    elif func_name == "lookup_booking":
                        self.metrics["bookings_looked_up"] += 1
                    elif func_name == "analyze_sentiment":
                        data = json.loads(result)
                        if data.get("needs_escalation") or data.get("priority") == "HIGH":
                            self.metrics["escalations_flagged"] += 1
                            escalation_triggered = True
                    elif func_name == "request_human_agent":
                        self.metrics["escalations_flagged"] += 1
                        escalation_triggered = True
                    
                    # Add tool result to history
                    self.history.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": func_name,
                        "content": result
                    })
                except Exception as e:
                    error_result = json.dumps({"error": f"Tool execution failed: {str(e)}"})
                    tool_results.append({
                        "tool": func_name,
                        "result": error_result,
                        "error": True
                    })
                    self.history.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": func_name,
                        "content": error_result
                    })
            
            # Get final response after tool execution
            final_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.history,
                temperature=0.7
            )
            agent_response = final_response.choices[0].message.content
            self.history.append(final_response.choices[0].message)
        else:
            agent_response = response_msg.content
        
        self.metrics["messages_processed"] += 1
        latency = round((time.time() - start) * 1000, 2)
        
        return {
            "response": agent_response,
            "tool_results": tool_results,
            "had_pii": had_pii,
            "escalation_triggered": escalation_triggered,
            "latency_ms": latency,
            "metrics": self.metrics.copy()
        }
    
    def reset_conversation(self):
        """Reset conversation history while keeping metrics"""
        # Get fresh system prompt with current date for relative date handling
        system_prompt = get_system_prompt()
        self.history = [{"role": "system", "content": system_prompt}]
        self.current_customer = None


# ============================================================================
# DEMO INTERFACE
# ============================================================================

def print_header():
    print("\n" + "="*80)
    print("  AIRLINE CUSTOMER SUPPORT AI AGENT")
    print("="*80)
    print("\nCapabilities:")
    print("  ✓ Real-time multi-modal support")
    print("  ✓ Flight and booking management")
    print("  ✓ Disruption handling (delays, cancellations)")
    print("  ✓ Flight API integration (search, book, passenger management)")
    print("  ✓ Personalized assistance")
    print("  ✓ Human escalation")
    print("  ✓ PII detection & masking")
    print("\nCommands:")
    print("  - Type customer message to interact")
    print("  - 'metrics' - Show session metrics")
    print("  - 'reset' - Reset conversation")
    print("  - 'quit' or 'exit' - Exit")
    print("="*80 + "\n")


def run_demo():
    """Interactive demo"""
    print_header()
    agent = AirlineCustomerSupportAgent()
    
    while True:
        try:
            user_input = input("Customer: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n📊 Final Session Metrics:")
                for key, val in agent.metrics.items():
                    print(f"  {key}: {val}")
                print("\nThank you for using Airline Customer Support! 👋\n")
                break
            
            if user_input.lower() == 'metrics':
                print("\n📊 Current Metrics:")
                for key, val in agent.metrics.items():
                    print(f"  {key}: {val}")
                continue
            
            if user_input.lower() == 'reset':
                agent.reset_conversation()
                print("\n✓ Conversation reset\n")
                continue
            
            if not user_input:
                continue
            
            # Process message
            print("\n" + "─"*80)
            result = agent.process_customer_message(user_input)
            
            # Display results
            if result['had_pii']:
                print("🔒 PII DETECTED & MASKED")
            
            if result['tool_results']:
                print(f"\n🔧 Tools Called: {len(result['tool_results'])}")
                for tr in result['tool_results']:
                    status = "❌" if tr.get('error') else "✓"
                    print(f"  {status} {tr['tool']}")
                    if 'escalation' in tr['result'].lower() or tr['tool'] == 'request_human_agent':
                        try:
                            data = json.loads(tr['result'])
                            if data.get('needs_escalation') or data.get('status') == 'queued':
                                print("    ⚠️  ESCALATION TRIGGERED!")
                        except:
                            pass
            
            if result['escalation_triggered']:
                print("\n⚠️  HUMAN AGENT ESCALATION INITIATED")
            
            print(f"\n⏱️  Response Time: {result['latency_ms']}ms")
            print(f"\n🤖 AGENT RESPONSE:")
            print("─"*80)
            print(result['response'])
            print("─"*80 + "\n")
            
        except KeyboardInterrupt:
            print("\n\nThank you! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    run_demo()

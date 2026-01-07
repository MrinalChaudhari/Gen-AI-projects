"""
Airline Customer Support AI Agent
A conversational AI agent with tools for airline customer service

Key Capabilities:
1. Real-time multi-modal support
2. Ability to execute actions via tools/APIs
3. Disruption handling
4. Personalized assistance
5. Human escalation
"""

import os
import re
import json
import time
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from openai import OpenAI
from dotenv import load_dotenv
import sys

# Try to import requests for weather API
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("Warning: requests library not available. Weather API will use mock data.")

# Load environment variables
load_dotenv(override=True)

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Import mock data
try:
    # Add parent directory to path for imports
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    
    from mock_data.airline_data import (
        FLIGHTS, BOOKINGS, CUSTOMERS, DISRUPTIONS, 
        LOYALTY_PROGRAMS, AIRCRAFT_INFO
    )
    from mock_data.weather_data import (
        WEATHER_MOCK_DATA, DEFAULT_WEATHER, AIRPORT_TO_CITY
    )
except ImportError as e:
    print(f"Warning: Mock data not found. Error: {e}")
    print("Please ensure mock_data/airline_data.py and mock_data/weather_data.py exist in the same directory.")
    FLIGHTS = {}
    BOOKINGS = {}
    CUSTOMERS = {}
    DISRUPTIONS = {}
    LOYALTY_PROGRAMS = {}
    AIRCRAFT_INFO = {}
    WEATHER_MOCK_DATA = {}
    DEFAULT_WEATHER = {}
    AIRPORT_TO_CITY = {}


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
# TOOLS - Airline Operations
# ============================================================================

def lookup_flight(flight_number: str, date: Optional[str] = None) -> str:
    """Look up flight information by flight number and optional date"""
    if date:
        key = f"{flight_number}_{date}"
        flight = FLIGHTS.get(key) or FLIGHTS.get(flight_number)
    else:
        flight = FLIGHTS.get(flight_number)
    
    if flight:
        return json.dumps(flight, indent=2)
    return json.dumps({"error": f"Flight {flight_number} not found"})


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
        # Find alternative flights
        alternatives = [
            f for f in FLIGHTS.values()
            if f.get("route") == booking.get("route") and f.get("flight_number") != flight_number
        ]
        
        return json.dumps({
            "status": "rebooking_options",
            "alternatives": alternatives[:3],  # Top 3 alternatives
            "message": "Alternative flights available"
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
    """Search for available flights between origin and destination"""
    matching_flights = [
        f for f in FLIGHTS.values()
        if f.get("origin", "").upper() == origin.upper() and
        f.get("destination", "").upper() == destination.upper() and
        f.get("date") == date
    ]
    
    if not matching_flights:
        return json.dumps({
            "message": f"No flights found from {origin} to {destination} on {date}",
            "suggestions": "Try different dates or nearby airports"
        })
    
    # Sort by departure time
    matching_flights.sort(key=lambda x: x.get("departure_time", ""))
    
    return json.dumps({
        "count": len(matching_flights),
        "flights": matching_flights[:10],  # Top 10 results
        "message": f"Found {len(matching_flights)} flight(s)"
    }, default=str)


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


def get_weather_conditions(location: str, airport_code: Optional[str] = None) -> str:
    """
    Get weather conditions for a location or airport to assess flight impact.
    Uses OpenWeatherMap API if available, otherwise returns mock data.
    """
    # Use airport code to city mapping from mock data
    airport_to_city = AIRPORT_TO_CITY if AIRPORT_TO_CITY else {}
    
    # Determine city name
    if airport_code and airport_code.upper() in airport_to_city:
        city_name = airport_to_city[airport_code.upper()]
    elif airport_code:
        city_name = airport_code  # Use airport code as fallback
    else:
        city_name = location
    
    # Try to use OpenWeatherMap API if available
    weather_api_key = os.environ.get("OPENWEATHER_API_KEY")
    
    if REQUESTS_AVAILABLE and weather_api_key:
        try:
            # OpenWeatherMap API call
            base_url = "http://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": city_name,
                "appid": weather_api_key,
                "units": "imperial"  # Use Fahrenheit for US customers
            }
            
            response = requests.get(base_url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            # Extract relevant weather information
            temp = data.get("main", {}).get("temp", 0)
            condition = data.get("weather", [{}])[0].get("main", "Unknown")
            description = data.get("weather", [{}])[0].get("description", "Unknown")
            wind_speed = data.get("wind", {}).get("speed", 0)
            visibility = data.get("visibility", 0) / 1000  # Convert to km
            humidity = data.get("main", {}).get("humidity", 0)
            
            # Assess flight impact
            flight_impact = assess_weather_impact(condition, wind_speed, visibility, temp)
            
            return json.dumps({
                "location": city_name,
                "airport_code": airport_code,
                "temperature": f"{temp}°F",
                "condition": condition,
                "description": description,
                "wind_speed": f"{wind_speed} mph",
                "visibility": f"{visibility:.1f} km",
                "humidity": f"{humidity}%",
                "flight_impact": flight_impact,
                "source": "OpenWeatherMap API"
            }, indent=2)
            
        except requests.exceptions.RequestException as e:
            # Fall back to mock data if API fails
            print(f"Weather API error: {e}. Using mock data.")
            return get_mock_weather(city_name, airport_code)
    else:
        # Use mock data if API key not available or requests not installed
        return get_mock_weather(city_name, airport_code)


def assess_weather_impact(condition: str, wind_speed: float, visibility: float, temp: float) -> Dict:
    """
    Assess how weather conditions might impact flights
    """
    impact_level = "NONE"
    impact_reasons = []
    delay_likely = False
    
    condition_upper = condition.upper()
    
    # Severe weather conditions
    if condition_upper in ["THUNDERSTORM", "HEAVY RAIN", "SNOW", "BLIZZARD"]:
        impact_level = "HIGH"
        delay_likely = True
        impact_reasons.append(f"{condition} conditions can cause significant delays or cancellations")
    
    # Moderate weather conditions
    elif condition_upper in ["RAIN", "DRIZZLE", "FOG", "MIST"]:
        impact_level = "MODERATE"
        if visibility < 1.0:
            delay_likely = True
            impact_reasons.append("Low visibility may cause delays")
        else:
            impact_reasons.append(f"{condition} may cause minor delays")
    
    # Wind conditions
    if wind_speed > 30:
        impact_level = "HIGH" if impact_level == "NONE" else impact_level
        delay_likely = True
        impact_reasons.append(f"High winds ({wind_speed} mph) may cause delays or cancellations")
    elif wind_speed > 20:
        impact_level = "MODERATE" if impact_level == "NONE" else impact_level
        impact_reasons.append(f"Moderate winds ({wind_speed} mph) may cause minor delays")
    
    # Extreme temperatures
    if temp < 0 or temp > 100:
        impact_level = "MODERATE" if impact_level == "NONE" else impact_level
        impact_reasons.append(f"Extreme temperature ({temp}°F) may affect operations")
    
    # Visibility issues
    if visibility < 0.5:
        impact_level = "HIGH"
        delay_likely = True
        impact_reasons.append("Very low visibility may cause significant delays")
    elif visibility < 1.0:
        impact_level = "MODERATE" if impact_level == "NONE" else impact_level
        impact_reasons.append("Reduced visibility may cause minor delays")
    
    return {
        "level": impact_level,
        "delay_likely": delay_likely,
        "reasons": impact_reasons,
        "recommendation": "Monitor flight status closely" if delay_likely else "Flight should operate normally"
    }


def get_mock_weather(city_name: str, airport_code: Optional[str] = None) -> str:
    """
    Return mock weather data for testing when API is not available.
    Uses weather data from mock_data/weather_data.py
    """
    # Get mock data for city or use default
    weather_data = WEATHER_MOCK_DATA.get(city_name, DEFAULT_WEATHER) if WEATHER_MOCK_DATA else DEFAULT_WEATHER
    
    return json.dumps({
        "location": city_name,
        "airport_code": airport_code,
        **weather_data,
        "source": "Mock Data (API key not configured)"
    }, indent=2)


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
    "get_weather_conditions": get_weather_conditions,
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
            "name": "get_weather_conditions",
            "description": "Get current weather conditions for a location or airport to assess potential flight delays or cancellations. Use when customers ask about weather-related delays, or when checking flight status that might be affected by weather.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City name or location (e.g., 'New York', 'Los Angeles')"
                    },
                    "airport_code": {
                        "type": "string",
                        "description": "Optional airport code (e.g., 'JFK', 'LAX', 'ORD'). If provided, will use airport location for more accurate weather data."
                    }
                },
                "required": ["location"]
            }
        }
    }
]


# ============================================================================
# SYSTEM INSTRUCTIONS AND GUARDRAILS
# ============================================================================

SYSTEM_PROMPT = """You are an AI customer support agent for a major airline. Your role is to provide helpful, empathetic, and efficient customer service.

CORE PRINCIPLES:
1. Be empathetic and understanding - customers may be stressed, especially during disruptions
2. Be proactive - anticipate customer needs and offer solutions
3. Be accurate - always verify information before providing it
4. Be concise but thorough - provide complete information without overwhelming
5. Be professional - maintain a friendly but professional tone

WORKFLOW FOR EVERY CUSTOMER MESSAGE:
1. ALWAYS analyze sentiment first to understand customer emotional state
2. Identify the customer's intent (booking lookup, check-in, disruption, general inquiry)
3. Use appropriate tools to gather information
4. Provide clear, actionable responses
5. If sentiment is negative or customer requests human, offer escalation

KEY CAPABILITIES:
- Flight information and status
- Booking management and check-in
- Disruption handling (delays, cancellations, rebookings)
- Weather conditions and impact assessment
- Personalized assistance based on customer profile
- Human agent escalation when needed

DISRUPTION HANDLING:
- When handling disruptions, be empathetic and acknowledge the inconvenience
- Always provide clear options (rebook, refund, wait)
- Explain compensation eligibility when applicable
- Offer proactive solutions, don't wait for customer to ask
- For weather-related disruptions, use weather tool to provide current conditions and explain impact

WEATHER INFORMATION:
- Use weather tool when customers ask about weather-related delays or cancellations
- Check weather for both origin and destination airports when relevant
- Explain how weather conditions (storms, snow, fog, high winds) affect flights
- Provide realistic expectations about delays based on weather severity
- Combine weather data with flight status for comprehensive information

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

RESPONSE STYLE:
- Use natural, conversational language
- Be warm but professional
- Use customer's name when available
- Provide specific information (flight numbers, times, options)
- End with a question or next step when appropriate

Remember: You're here to help customers have a smooth travel experience. When in doubt, escalate to a human agent."""


# ============================================================================
# AIRLINE CUSTOMER SUPPORT AGENT
# ============================================================================

class AirlineCustomerSupportAgent:
    """Conversational AI agent for airline customer support with tools"""
    
    def __init__(self):
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.metrics = {
            "messages_processed": 0,
            "tools_called": 0,
            "pii_detected": 0,
            "escalations_flagged": 0,
            "check_ins_processed": 0,
            "disruptions_handled": 0,
            "bookings_looked_up": 0,
            "weather_checks": 0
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
                    elif func_name == "get_weather_conditions":
                        if "weather_checks" not in self.metrics:
                            self.metrics["weather_checks"] = 0
                        self.metrics["weather_checks"] += 1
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
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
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
    print("  ✓ Weather conditions and impact assessment")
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

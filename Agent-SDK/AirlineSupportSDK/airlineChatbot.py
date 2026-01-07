"""
Airline Customer Support AI Agent using OpenAI Agents SDK
A conversational AI agent with tools for airline customer service

Key Capabilities:
1. Real-time multi-modal support
2. Ability to execute actions via tools/APIs
3. Disruption handling
4. Personalized assistance
5. Human escalation
6. Guardrails for PII detection and input validation
"""

import os
import re
import json
import sys
import time
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Agent SDK imports
from agents import Agent, GuardrailFunctionOutput, RunContextWrapper, Runner, input_guardrail
from agents.exceptions import InputGuardrailTripwireTriggered

# Load environment variables
load_dotenv(override=True)

# Import mock data
try:
    # Add parent directory to path for imports
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(os.path.dirname(current_dir))
    airline_bot_dir = os.path.join(parent_dir, "AI Agents", "airlineSupportChatBot")
    
    if airline_bot_dir not in sys.path:
        sys.path.insert(0, airline_bot_dir)
    
    # Try importing from the mock_data directory
    from mock_data.airline_data import (
        FLIGHTS, BOOKINGS, CUSTOMERS, DISRUPTIONS, 
        LOYALTY_PROGRAMS, AIRCRAFT_INFO
    )
except ImportError as e:
    print(f"Warning: Mock data not found. Error: {e}")
    print("Please ensure mock_data/airline_data.py exists in AI Agents/airlineSupportChatBot/")
    print("Creating empty data structures for testing...")
    FLIGHTS = {}
    BOOKINGS = {}
    CUSTOMERS = {}
    DISRUPTIONS = {}
    LOYALTY_PROGRAMS = {}
    AIRCRAFT_INFO = {}


# ============================================================================
# PYDANTIC MODELS FOR TOOLS
# ============================================================================

class LookupFlightInput(BaseModel):
    flight_number: str = Field(description="Flight number (e.g., AA123, UA456)")
    date: Optional[str] = Field(None, description="Optional date in YYYY-MM-DD format")


class LookupBookingInput(BaseModel):
    booking_reference: str = Field(description="Booking reference/confirmation number (e.g., ABC123)")
    passenger_name: Optional[str] = Field(None, description="Optional passenger name for verification")


class CheckInPassengerInput(BaseModel):
    booking_reference: str = Field(description="Booking reference number")
    seat_preference: Optional[str] = Field(None, description="Optional seat preference (e.g., window, aisle, specific seat)")


class HandleDisruptionInput(BaseModel):
    booking_reference: str = Field(description="Booking reference number")
    disruption_type: str = Field(description="Type of disruption", pattern="^(delay|cancellation|rebook)$")


class GetCustomerProfileInput(BaseModel):
    customer_id: Optional[str] = Field(None, description="Customer ID")
    email: Optional[str] = Field(None, description="Customer email address")


class SearchFlightsInput(BaseModel):
    origin: str = Field(description="Origin airport code (e.g., JFK, LAX)")
    destination: str = Field(description="Destination airport code")
    date: str = Field(description="Travel date in YYYY-MM-DD format")
    passengers: int = Field(1, description="Number of passengers")


class AnalyzeSentimentInput(BaseModel):
    customer_message: str = Field(description="The customer's message to analyze")


class RequestHumanAgentInput(BaseModel):
    reason: str = Field(description="Reason for escalation")
    priority: str = Field("MEDIUM", description="Priority level", pattern="^(LOW|MEDIUM|HIGH)$")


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


# ============================================================================
# GUARDRAILS - PII Detection and Input Validation
# ============================================================================

def detect_and_mask_pii(text: str) -> Tuple[str, bool]:
    """Detect and mask PII (Credit cards, SSN, Passport numbers, Phone numbers)"""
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


def is_airline_relevant(text: str) -> bool:
    """Check if input is relevant to airline services"""
    text_lower = text.lower()
    
    airline_keywords = [
        'flight', 'booking', 'reservation', 'check-in', 'checkin', 'boarding',
        'gate', 'departure', 'arrival', 'delay', 'cancel', 'cancellation',
        'luggage', 'baggage', 'seat', 'upgrade', 'airline', 'airport',
        'ticket', 'refund', 'rebook', 'status', 'weather', 'disruption',
        'passenger', 'travel', 'trip', 'destination', 'origin', 'route',
        'loyalty', 'miles', 'points', 'frequent flyer', 'lounge'
    ]
    
    return any(keyword in text_lower for keyword in airline_keywords)


@input_guardrail
async def input_guardrail_function(
    ctx: RunContextWrapper[None],
    agent: Agent,
    input: str,
) -> GuardrailFunctionOutput:
    """
    Input guardrail that:
    1. Detects and logs PII (but allows it to pass through for customer service)
    2. Checks if input is relevant to airline services
    """
    # Detect PII (for logging/security, but don't block)
    masked_input, had_pii = detect_and_mask_pii(input)
    
    # Check relevance
    is_relevant = is_airline_relevant(input)
    
    # Store PII detection info in context if needed
    output_info = {
        "original_input": input,
        "masked_input": masked_input,
        "had_pii": had_pii,
        "is_relevant": is_relevant
    }
    
    # Only trigger tripwire if input is clearly not airline-related
    # (Allow through with a flag if PII detected, but don't block)
    tripwire_triggered = not is_relevant and len(input) > 20  # Only block if clearly off-topic
    
    return GuardrailFunctionOutput(
        output_info=output_info,
        tripwire_triggered=tripwire_triggered,
    )


# ============================================================================
# SYSTEM INSTRUCTIONS
# ============================================================================

SYSTEM_INSTRUCTIONS = """You are an AI customer support agent for a major airline. Your role is to provide helpful, empathetic, and efficient customer service.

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
- Personalized assistance based on customer profile
- Human agent escalation when needed

DISRUPTION HANDLING:
- When handling disruptions, be empathetic and acknowledge the inconvenience
- Always provide clear options (rebook, refund, wait)
- Explain compensation eligibility when applicable
- Offer proactive solutions, don't wait for customer to ask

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
# CREATE AGENT WITH TOOLS
# ============================================================================

# Note: To implement handoff to another agent or human, you can:
# 1. Create another specialized agent (e.g., human_agent = Agent(...))
# 2. Use Runner.run with the new agent when handoff is needed
# 3. The request_human_agent tool can trigger this handoff logic
# Example handoff implementation would be in the process_message function
# where after calling request_human_agent, you could switch to a human agent

airline_agent = Agent(
    name="Airline Customer Support Agent",
    instructions=SYSTEM_INSTRUCTIONS,
    model="gpt-4o-mini",
    tools=[
        lookup_flight,
        lookup_booking,
        check_in_passenger,
        handle_disruption,
        get_customer_profile,
        search_flights,
        analyze_sentiment,
        request_human_agent,
    ],
    input_guardrails=[input_guardrail_function],
)


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def process_message(message: str) -> Dict[str, Any]:
    """Process a customer message using the agent"""
    start_time = time.time()
    
    try:
        # Runner.run can accept agent and input as positional arguments
        result = await Runner.run(airline_agent, message)
        
        latency = round((time.time() - start_time) * 1000, 2)
        
        return {
            "response": result.final_output,
            "success": True,
            "latency_ms": latency,
            "error": None
        }
    except InputGuardrailTripwireTriggered as e:
        return {
            "response": "I'm sorry, but I can only help with airline-related questions. Please ask about flights, bookings, check-ins, or other airline services.",
            "success": False,
            "latency_ms": round((time.time() - start_time) * 1000, 2),
            "error": "Guardrail triggered",
            "guardrail_info": e.guardrail_result.output_info if hasattr(e, 'guardrail_result') else None
        }
    except Exception as e:
        return {
            "response": f"I apologize, but I encountered an error: {str(e)}",
            "success": False,
            "latency_ms": round((time.time() - start_time) * 1000, 2),
            "error": str(e)
        }


async def run_demo():
    """Interactive demo"""
    print("\n" + "="*80)
    print("  AIRLINE CUSTOMER SUPPORT AI AGENT (Agent SDK)")
    print("="*80)
    print("\nCapabilities:")
    print("  ✓ Real-time multi-modal support")
    print("  ✓ Flight and booking management")
    print("  ✓ Disruption handling (delays, cancellations)")
    print("  ✓ Personalized assistance")
    print("  ✓ Human escalation")
    print("  ✓ PII detection & input guardrails")
    print("\nCommands:")
    print("  - Type customer message to interact")
    print("  - 'quit' or 'exit' - Exit")
    print("="*80 + "\n")
    
    while True:
        try:
            user_input = input("Customer: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nThank you for using Airline Customer Support! 👋\n")
                break
            
            if not user_input:
                continue
            
            # Process message
            print("\n" + "─"*80)
            result = await process_message(user_input)
            
            # Display results
            if not result["success"]:
                if result.get("guardrail_info"):
                    print("⚠️  GUARDRAIL TRIGGERED")
                    if result["guardrail_info"].get("had_pii"):
                        print("   (PII detected in input)")
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
            
            print(f"\n⏱️  Response Time: {result['latency_ms']}ms")
            print(f"\n🤖 AGENT RESPONSE:")
            print("─"*80)
            print(result["response"])
            print("─"*80 + "\n")
            
        except KeyboardInterrupt:
            print("\n\nThank you! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    import asyncio
    asyncio.run(run_demo())


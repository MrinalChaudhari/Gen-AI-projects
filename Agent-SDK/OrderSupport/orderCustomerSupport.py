"""
Order Customer Support AI Agent 

Key Capabilities:
1. Real-time multi-modal support
2. Ability to execute actions via tools/APIs
3. Personalized assistance
4. Human escalation
5. Guardrails for PII detection and input validation
"""
import json
import re
import asyncio
import random
import string
from typing import Optional, Tuple, Union, List
from dotenv import load_dotenv

# Agent SDK imports
from agents import Agent, GuardrailFunctionOutput, RunContextWrapper, Runner, input_guardrail, function_tool, TResponseInputItem
from agents.exceptions import InputGuardrailTripwireTriggered

load_dotenv(override=True)

# ============================================================================
# TOOLS
# ============================================================================
# Mock order data - replace with actual order lookup logic
order_database = {
    "ORD123": {"status": "shipped", "tracking": "TRACK123456", "name": "John Doe", "email": "john.doe@example.com", "phone": "1234567890", "address": "123 Main St, Anytown, USA", "order_name": "Headphones", "Price": "$100", "ETA": "2025-12-25"},
    "ORD456": {"status": "processing", "tracking": "TRACK123446", "name": "Jane Doe", "email": "jane.doe@example.com", "phone": "0987654321", "address": "456 Main St, Anytown, USA", "order_name": "Laptop", "Price": "$1000", "ETA": "2025-12-25"},
    "ORD789": {"status": "delivered", "tracking": "TRACK789012", "name": "Jim Beam", "email": "jim.beam@example.com", "phone": "1112223333", "address": "789 Main St, Anytown, USA", "order_name": "Smartwatch", "Price": "$200", "ETA": "2025-12-25"},
    "ORD101": {"status": "pending", "tracking": "TRACK123426", "name": "John Doe kara", "email": "john.doe.kara@example.com", "phone": "1234568890", "address": "1023 Main St, Anytown, USA", "order_name": "Laptop", "Price": "$3000", "ETA": "2025-12-29"},
}

@function_tool
def get_order_status(order_id: str) -> str:
    """
    Get the status of an order by order ID.
    Returns order status information.
    
    Args:
        order_id: The order ID to look up (e.g., ORD123)
    
    Returns:
        JSON string with order status, tracking number, and message
    """
    order_info = order_database.get(order_id.upper())
    if order_info:
        return json.dumps({
            "order_id": order_id,
            "status": order_info["status"],
            "tracking": order_info["tracking"],
            "message": f"Order {order_id} is {order_info['status']}"
        })
    else:
        return json.dumps({
            "order_id": order_id,
            "status": "not_found",
            "message": f"Order {order_id} not found. Please check your email for the order confirmation."
        })

@function_tool
def get_order_details(order_id: str) -> str:
    """
    Get detailed information about an order by order ID.
    Returns comprehensive order information including customer details and order details.
    
    Args:
        order_id: The order ID to look up (e.g., ORD123)
    
    Returns:
        JSON string with order details including status, tracking, customer info, and order items
    """
    order_info = order_database.get(order_id.upper())
    if order_info:
        return json.dumps({
            "order_id": order_id,
            "status": order_info["status"],
            "tracking": order_info["tracking"],
            "message": f"Order {order_id} is {order_info['status']}",
            "name": order_info["name"],
            "email": order_info["email"],
            "phone": order_info["phone"],
            "address": order_info["address"],
            "order_name": order_info["order_name"],
            "Price": order_info["Price"]
        })
    else:
        return json.dumps({
            "order_id": order_id,
            "status": "not_found",
            "message": f"Order {order_id} not found. Please check your email for the order confirmation."
        })

@function_tool
def cancel_order(order_id: str, reason: Optional[str] = None) -> str:
    """
    Cancel an order by order ID.
    Returns the result of the cancellation.
    
    Args:
        order_id: The order ID to cancel (e.g., ORD123)
        reason: The reason for cancellation (optional)
    
    Returns:
        JSON string with cancellation result or error if order cannot be cancelled
    """
    order_info = order_database.get(order_id.upper())
    if not order_info:
        return json.dumps({
            "order_id": order_id,
            "status": "not_found",
            "message": f"Order {order_id} not found. Please check your email for the order confirmation."
        })
    
    # Check if order can be cancelled
    order_status = order_info.get("status", "").lower()
    
    # Orders that cannot be cancelled (shipped, delivered, processing)
    if order_status in ["shipped", "delivered", "processing"]:
        return json.dumps({
            "error": "CANNOT_CANCEL",
            "order_id": order_id,
            "reason": f"Already {order_status}"
        })
    
    # Orders that can be cancelled (pending only)
    if order_status == "pending":
        return json.dumps({
            "order_id": order_id,
            "status": "CANCELLED",
            "refund": "INITIATED",
            "message": "Order cancelled successfully"
        })
    
    # Default case for other statuses (allow cancellation as fallback)
    return json.dumps({
        "order_id": order_id,
        "status": "CANCELLED",
        "refund": "INITIATED",
        "message": "Order cancelled successfully"
    })

@function_tool
def update_shipping_address(order_id: str, new_address: str) -> str:
    """
    Update the shipping address of an order by order ID.
    Only allowed for orders with status "processing" or "pending".
    Returns the result of the address update.
    
    Args:
        order_id: The order ID to update (e.g., ORD123)
        new_address: The new shipping address
    """
    order_info = order_database.get(order_id.upper())
    if not order_info:
        return json.dumps({
            "order_id": order_id,
            "status": "not_found",
            "message": f"Order {order_id} not found. Please check your email for the order confirmation."
        })
    
    # Check if order can be updated (only processing/pending)
    order_status = order_info.get("status", "").lower()
    if order_status not in ["processing", "pending"]:
        return json.dumps({
            "error": "CANNOT_UPDATE_ADDRESS",
            "order_id": order_id,
            "status": order_status,
            "message": f"Cannot update shipping address. Order {order_id} is already {order_status}. Address updates are only allowed for orders in 'processing' or 'pending' status."
        })
    
    order_info["address"] = new_address
    return json.dumps({
        "order_id": order_id,
        "status": "UPDATED",
        "message": "Shipping address updated successfully"
    })

@function_tool
def initiate_refund(order_id: str, item_name: Optional[str] = None, reason: Optional[str] = None) -> str:
    """
    Initiate a refund for an order by order ID.
    Returns the result of the refund initiation including return_id and next steps.
    
    Args:
        order_id: The order ID to refund (e.g., ORD123)
        item_name: The name of the item to refund (optional)
        reason: The reason for refund (optional)
    """
    order_info = order_database.get(order_id.upper())
    if not order_info:
        return json.dumps({
            "order_id": order_id,
            "status": "not_found",
            "message": f"Order {order_id} not found. Please check your email for the order confirmation."
        })
    if order_info["status"] != "delivered":
        return json.dumps({
            "order_id": order_id,
            "status": "CANNOT_REFUND",
            "message": f"Order {order_id} is not delivered. Please wait for the order to be delivered before initiating a refund."
        })
    
    # Generate return ID
    return_id = "RET" + ''.join(random.choices(string.digits, k=8))
    
    return json.dumps({
        "order_id": order_id,
        "status": "REFUND_INITIATED",
        "return_id": return_id,
        "message": "Refund initiated successfully",
        "next_steps": [
            "You will receive a return label by email within 5 minutes.",
            f"Pack the item securely and attach label {return_id}.",
            "Drop off at UPS/FedEx (depending on your label).",
            "Refund is processed 5–7 business days after receipt."
        ]})

def _analyze_sentiment_impl(customer_message: str) -> str:
    """
    Core implementation for sentiment analysis.
    Returns JSON string with sentiment analysis including needs_escalation flag and priority.
    """
    text_lower = customer_message.lower()
    
    # Negative indicators
    negative_words = ['angry', 'frustrated', 'terrible', 'awful', 'hate', 
                     'worst', 'disappointed', 'unacceptable', 'horrible',
                     'ridiculous', 'outrageous', 'unprofessional']
    neg_count = sum(1 for word in negative_words if word in text_lower)
    
    # Escalation triggers (social media, legal threats, complaints)
    escalation_words = ['manager', 'supervisor', 'lawyer', 'sue', 'complaint',
                       'legal action', 'regulatory', 'better business bureau',
                       'social media', 'twitter', 'facebook', 'instagram', 
                       'review', 'escalate', 'going to complain', 'file complaint',
                       'better business', 'bbb', 'attorney', 'legal']
    needs_escalation = any(word in text_lower for word in escalation_words)
    
    # Urgency indicators
    urgency_words = ['urgent', 'emergency', 'asap', 'immediately', 'now']
    is_urgent = any(word in text_lower for word in urgency_words)
    
    # Determine sentiment and priority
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

@function_tool
def analyze_sentiment(customer_message: str) -> str:
    """
    Analyze customer sentiment to detect frustration or escalation needs.
    Call this to assess emotional state and determine if escalation is needed.
    
    Args:
        customer_message: The customer's message to analyze
    
    Returns:
        JSON string with sentiment analysis including needs_escalation flag and priority
    """
    return _analyze_sentiment_impl(customer_message)

def _request_human_agent_impl(reason: str, priority: str = "MEDIUM") -> str:
    """
    Core implementation for requesting human agent escalation.
    Returns JSON string with escalation confirmation.
    """
    return json.dumps({
        "status": "HUMAN_AGENT_REQUESTED",
        "priority": priority.upper(),
        "reason": reason,
        "message": f"Your request has been escalated to a human agent. Priority: {priority.upper()}. Reason: {reason}"
    })

@function_tool
def request_human_agent(reason: str, priority: str = "MEDIUM") -> str:
    """
    Request escalation to a human agent.
    Use this when customer shows high frustration, legal/social media threats, or explicitly requests human help.
    
    Args:
        reason: The reason for escalation (e.g., "Customer threatening social media complaint")
        priority: Priority level - "HIGH", "MEDIUM", or "LOW" (default: "MEDIUM")
    
    Returns:
        JSON string with escalation confirmation
    """
    return _request_human_agent_impl(reason, priority)


# ============================================================================
# GUARDRAILS - PII Detection (Regex-based with Allowlist)
# ============================================================================

# Allowlist patterns - these should NOT be flagged as PII
ALLOWLIST_PATTERNS = [
    r'\bORD\d+\b',  # Order IDs like ORD123
    r'\bTRACK\d+\b',  # Tracking numbers like TRACK123456
    r'\bFLIGHT\s*\w*\d+\b',  # Flight numbers
    r'\bBOOKING\s*\w*\d+\b',  # Booking references
]

def detect_pii_regex(text: str) -> Tuple[bool, str, str]:
    """
    Detect PII using deterministic regex patterns with allowlist.
    Returns: (has_pii, pii_type, reasoning)
    """
    pii_types = []
    reasoning_parts = []
    
    # Credit card patterns: 4 groups of 4 digits (with spaces/dashes) or 13-19 consecutive digits
    credit_card_patterns = [
        r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # XXXX-XXXX-XXXX-XXXX format
    ]
    # Long digit sequences (13-19 digits) - but check if not part of allowlisted patterns
    long_digit_pattern = r'\b\d{13,19}\b'
    text_for_long_check = text
    for allowlist in ALLOWLIST_PATTERNS:
        text_for_long_check = re.sub(allowlist, '', text_for_long_check, flags=re.IGNORECASE)
    if re.search(long_digit_pattern, text_for_long_check):
        credit_card_patterns.append(long_digit_pattern)
    
    for pattern in credit_card_patterns:
        matches = re.findall(pattern, text)
        if matches:
            # Check if matches are in allowlist
            for match in matches:
                is_allowed = False
                for allowlist_pattern in ALLOWLIST_PATTERNS:
                    # Check if the match is part of an allowlisted pattern
                    for allowed_match in re.finditer(allowlist_pattern, text, re.IGNORECASE):
                        if match in text[allowed_match.start():allowed_match.end()]:
                            is_allowed = True
                            break
                    if is_allowed:
                        break
                if not is_allowed:
                    pii_types.append("credit_card")
                    reasoning_parts.append(f"Detected credit card pattern: {match[:4]}****")
                    break
        if pii_types:
            break
    
    # SSN pattern: XXX-XX-XXXX or XXX XX XXXX (but not phone numbers or order IDs)
    ssn_pattern = r'\b\d{3}[\s-]?\d{2}[\s-]?\d{4}\b'
    ssn_matches = re.findall(ssn_pattern, text)
    if ssn_matches:
        # Check if it's likely an SSN (not phone number or order ID)
        for match in ssn_matches:
            # Phone numbers usually have different context, but SSN in isolation is suspicious
            # Check if it's part of an allowlisted pattern
            is_allowed = False
            for allowlist_pattern in ALLOWLIST_PATTERNS:
                for allowed_match in re.finditer(allowlist_pattern, text, re.IGNORECASE):
                    if match in text[allowed_match.start():allowed_match.end()]:
                        is_allowed = True
                        break
                if is_allowed:
                    break
            # Also check if it looks like a phone number (usually has "phone", "call", etc. nearby)
            context_lower = text.lower()
            phone_context = any(word in context_lower for word in ['phone', 'call', 'telephone', 'mobile', 'cell'])
            if not is_allowed and not phone_context:
                pii_types.append("SSN")
                reasoning_parts.append(f"Detected SSN pattern: {match[:3]}-**-****")
                break
    
    # Passport pattern: 1-2 letters followed by 6-9 digits (e.g., A1234567, AB123456)
    # Exclude common prefixes that are not passports (like ORD, TRACK, FLIGHT, BOOK)
    passport_pattern = r'\b[A-Z]{1,2}\d{6,9}\b'
    passport_matches = re.findall(passport_pattern, text, re.IGNORECASE)
    if passport_matches:
        for match in passport_matches:
            # Check if it's part of an allowlisted pattern
            is_allowed = False
            for allowlist_pattern in ALLOWLIST_PATTERNS:
                if re.search(allowlist_pattern, match, re.IGNORECASE):
                    is_allowed = True
                    break
            
            # Also check if it starts with excluded prefixes (ORD, TRACK, FLIGHT, BOOK)
            match_upper = match.upper()
            excluded_prefixes = ['ORD', 'TRACK', 'FLIGHT', 'BOOK']
            if any(match_upper.startswith(prefix) for prefix in excluded_prefixes):
                is_allowed = True
            
            if not is_allowed:
                pii_types.append("passport")
                reasoning_parts.append(f"Detected passport-like pattern: {match}")
                break
    
    has_pii = len(pii_types) > 0
    pii_type_str = ", ".join(set(pii_types)) if pii_types else ""
    reasoning = "; ".join(reasoning_parts) if reasoning_parts else "No PII detected"
    
    return has_pii, pii_type_str, reasoning

@input_guardrail
async def pii_guardrail(
    ctx: RunContextWrapper[None],
    agent: Agent,
    input: Union[str, List[TResponseInputItem]],
) -> GuardrailFunctionOutput:
    """
    Input guardrail to detect and flag PII (Personally Identifiable Information)
    using deterministic regex patterns with allowlist.
    """
    # Convert input to string if it's a list
    input_text = input
    if isinstance(input, list):
        # Extract the last user message
        for item in reversed(input):
            if isinstance(item, dict):
                if item.get('role') == 'user':
                    input_text = item.get('content', '')
                    break
            elif hasattr(item, 'role') and item.role == 'user':
                if hasattr(item, 'content'):
                    input_text = item.content if isinstance(item.content, str) else str(item.content)
                    break
        if isinstance(input_text, list):
            input_text = str(input_text)
    
    # Detect PII using regex
    has_pii, pii_type, reasoning = detect_pii_regex(str(input_text))
    
    output_info = {
        "input": str(input_text),
        "has_pii": has_pii,
        "pii_type": pii_type if pii_type else None,
        "reasoning": reasoning,
        "flagged": has_pii
    }
    
    # Only trigger tripwire for critical PII types that must be blocked
    block_types = {"credit_card", "SSN", "passport"}
    tripwire_triggered = any(t in block_types for t in (pii_type or "").split(", "))
    
    return GuardrailFunctionOutput(
        output_info=output_info,
        tripwire_triggered=tripwire_triggered,
    )


# ============================================================================
# CREATE AGENT
# ============================================================================

agent = Agent(
    name="Order Customer Support Agent",
    instructions="""You are a helpful assistant that can help customers with their orders.

    IMPORTANT RULES:
        
    - If the user asks about an order but no order_id is provided, ask for the order id.
    - Use tools to fetch status/details/cancel/address update/refund. Do not guess.
    - Be concise and friendly.
    - Never ask for or echo credit card numbers, SSNs, or passport numbers.
    - If order is not found, suggest checking email confirmation.
    - If you see strong frustration or a request for manager/legal/social media threat, escalate to a human agent.
        """,
       
     model="gpt-4o-mini",
     tools=[get_order_status, get_order_details, cancel_order, update_shipping_address, initiate_refund, analyze_sentiment, request_human_agent],
     input_guardrails=[pii_guardrail],
 )

async def run_demo():
    """
    Interactive demo for order support
    """
    print("\n" + "="*80)
    print("  ORDER CUSTOMER SUPPORT AI AGENT (Agent SDK)")
    print("="*80)
    print("\nTry asking: 'Where is my order?' or provide an order ID like 'ORD123'")
    print("Type 'quit' or 'exit' to exit\n")
    print("="*80 + "\n")
    
    # Maintain conversation history
    conversation_history = []
    
    while True:
        try:
            user_input = input("Customer: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nThank you for using Order Customer Support! 👋\n")
                break
            
            if not user_input:
                continue
            
            print("\n" + "─"*80)
            
            # Sentiment-first check: analyze sentiment before processing
            sentiment_json = _analyze_sentiment_impl(user_input)  # Use undecorated function
            sent = json.loads(sentiment_json)
            
            if sent.get("needs_escalation") or sent.get("priority") == "HIGH":
                # Call the underlying function implementation directly
                escalation_json = _request_human_agent_impl(
                    reason="High frustration / escalation keywords detected",
                    priority="HIGH"
                )
                print(f"\n🤖 AGENT RESPONSE:")
                print("─"*80)
                print(json.loads(escalation_json)["message"])
                print("─"*80 + "\n")
                
                # Update conversation history
                conversation_history.append({"role": "user", "content": user_input})
                conversation_history.append({"role": "assistant", "content": json.loads(escalation_json)["message"]})
                
                # Keep history manageable (last 20 messages)
                if len(conversation_history) > 20:
                    conversation_history = conversation_history[-20:]
                
                continue
            
            # Build input with conversation history
            # If we have history, pass as list; otherwise pass as string
            if conversation_history:
                input_messages = conversation_history + [{"role": "user", "content": user_input}]
            else:
                input_messages = user_input
            
            # Run agent with conversation history
            result = await Runner.run(agent, input_messages)
            
            # Update conversation history
            conversation_history.append({"role": "user", "content": user_input})
            conversation_history.append({"role": "assistant", "content": result.final_output})
            
            # Keep history manageable (last 20 messages)
            if len(conversation_history) > 20:
                conversation_history = conversation_history[-20:]
            
            print(f"\n🤖 AGENT RESPONSE:")
            print("─"*80)
            print(result.final_output)
            print("─"*80 + "\n")
            
        except InputGuardrailTripwireTriggered as e:
            # PII detected - inform user
            # InputGuardrailResult has an 'output' attribute of type GuardrailFunctionOutput
            pii_info = {}
            pii_type = 'sensitive information'
            reasoning = ''
            
            try:
                if hasattr(e, 'guardrail_result'):
                    guardrail_result = e.guardrail_result
                    # InputGuardrailResult has 'output' attribute which is GuardrailFunctionOutput
                    if hasattr(guardrail_result, 'output'):
                        output = guardrail_result.output
                        if hasattr(output, 'output_info'):
                            pii_info = output.output_info or {}
                    
                    # Extract pii_type and reasoning from pii_info
                    if pii_info and isinstance(pii_info, dict):
                        pii_type = pii_info.get('pii_type') or 'sensitive information'
                        if not pii_type or str(pii_type).lower() == 'none':
                            pii_type = 'sensitive information'
                        reasoning = pii_info.get('reasoning', '')
            except Exception:
                # If we can't access the info, use defaults
                pass
            
            print(f"\n🔒 SECURITY ALERT:")
            print("─"*80)
            print(f"⚠️  We detected potentially sensitive information ({pii_type}) in your message.")
            if reasoning:
                print(f"Detection reason: {reasoning}")
            print("\nFor your security, please do not share:")
            print("  - Credit card numbers")
            print("  - Social Security Numbers (SSN)")
            print("  - Passport numbers")
            print("  - Bank account numbers")
            print("  - Other sensitive personal information")
            print("\nIf you need help with payment or account verification, please contact our")
            print("customer service team directly through secure channels.")
            print("─"*80 + "\n")
            
            # Don't add to conversation history since it was blocked
            continue
        except KeyboardInterrupt:
            print("\n\nThank you! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_demo())
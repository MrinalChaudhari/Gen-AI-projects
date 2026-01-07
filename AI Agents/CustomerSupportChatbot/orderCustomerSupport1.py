import os
import json
import re
import asyncio
import random
import string
from typing import Optional, Tuple, Dict, Any, List

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# -----------------------------------------------------------------------------
# Mock DB
# -----------------------------------------------------------------------------
order_database = {
    "ORD123": {"status": "shipped", "tracking": "TRACK123456", "name": "John Doe",
              "email": "john.doe@example.com", "phone": "1234567890",
              "address": "123 Main St, Anytown, USA", "order_name": "Headphones",
              "price": 100, "eta": "2025-12-25"},
    "ORD456": {"status": "processing", "tracking": "TRACK123446", "name": "Jane Doe",
              "email": "jane.doe@example.com", "phone": "0987654321",
              "address": "456 Main St, Anytown, USA", "order_name": "Laptop",
              "price": 1000, "eta": "2025-12-25"},
    "ORD789": {"status": "delivered", "tracking": "TRACK789012", "name": "Jim Beam",
              "email": "jim.beam@example.com", "phone": "1112223333",
              "address": "789 Main St, Anytown, USA", "order_name": "Smartwatch",
              "price": 200, "eta": "2025-12-25"},
    "ORD101": {"status": "pending", "tracking": "TRACK123426", "name": "John Doe kara",
              "email": "john.doe.kara@example.com", "phone": "1234568890",
              "address": "1023 Main St, Anytown, USA", "order_name": "Laptop",
              "price": 3000, "eta": "2025-12-29"},
}

# -----------------------------------------------------------------------------
# Helpers: masking (avoid returning raw PII)
# -----------------------------------------------------------------------------
def mask_email(email: str) -> str:
    try:
        name, domain = email.split("@", 1)
        return (name[:1] + "***@" + domain) if name else "***@" + domain
    except Exception:
        return "masked_email"

def mask_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    return "***-***-" + digits[-4:] if len(digits) >= 4 else "***-***-****"

def mask_address(addr: str) -> str:
    parts = [p.strip() for p in (addr or "").split(",")]
    # Keep only city/state-ish
    return ", ".join(parts[-2:]) if len(parts) >= 2 else "Address on file"

# -----------------------------------------------------------------------------
# Tools (plain python functions)
# -----------------------------------------------------------------------------
def get_order_status(order_id: str) -> Dict[str, Any]:
    info = order_database.get(order_id.upper())
    if not info:
        return {"order_id": order_id, "status": "not_found",
                "message": "Order not found. Please check your email confirmation."}
    return {
        "order_id": order_id,
        "status": info["status"],
        "tracking": info["tracking"],
        "eta": info.get("eta"),
        "message": f"Order {order_id} is {info['status']}"
    }

def get_order_details(order_id: str) -> Dict[str, Any]:
    info = order_database.get(order_id.upper())
    if not info:
        return {"order_id": order_id, "status": "not_found",
                "message": "Order not found. Please check your email confirmation."}

    # Return masked PII
    return {
        "order_id": order_id,
        "status": info["status"],
        "tracking": info["tracking"],
        "eta": info.get("eta"),
        "order_name": info["order_name"],
        "price": info["price"],
        "customer": {
            "name": info["name"],                 # name is usually okay; you can mask if you want
            "email": mask_email(info["email"]),
            "phone": mask_phone(info["phone"]),
            "address": mask_address(info["address"]),
        }
    }

def cancel_order(order_id: str, reason: Optional[str] = None) -> Dict[str, Any]:
    info = order_database.get(order_id.upper())
    if not info:
        return {"order_id": order_id, "status": "not_found",
                "message": "Order not found. Please verify the order id."}

    status = info["status"].lower()
    if status in ["shipped", "delivered", "processing"]:
        return {"error": "CANNOT_CANCEL", "order_id": order_id,
                "reason": f"Already {status}"}

    # pending (or fallback)
    info["status"] = "cancelled"
    return {"order_id": order_id, "status": "CANCELLED", "refund": "INITIATED",
            "message": "Order cancelled successfully", "reason": reason}

def update_shipping_address(order_id: str, new_address: str) -> Dict[str, Any]:
    info = order_database.get(order_id.upper())
    if not info:
        return {"order_id": order_id, "status": "not_found",
                "message": "Order not found. Please verify the order id."}

    status = info["status"].lower()
    if status not in ["processing", "pending"]:
        return {"error": "CANNOT_UPDATE_ADDRESS", "order_id": order_id,
                "status": status,
                "message": "Address updates are only allowed for processing/pending orders."}

    info["address"] = new_address
    return {"order_id": order_id, "status": "UPDATED",
            "message": "Shipping address updated successfully"}

def initiate_refund(order_id: str, item_name: Optional[str] = None,
                    reason: Optional[str] = None) -> Dict[str, Any]:
    info = order_database.get(order_id.upper())
    if not info:
        return {"order_id": order_id, "status": "not_found",
                "message": "Order not found. Please verify the order id."}

    if info["status"].lower() != "delivered":
        return {"order_id": order_id, "status": "CANNOT_REFUND",
                "message": "Refunds are allowed only after delivery."}

    return_id = "RET" + "".join(random.choices(string.digits, k=8))
    return {
        "order_id": order_id,
        "status": "REFUND_INITIATED",
        "return_id": return_id,
        "item_name": item_name,
        "reason": reason,
        "next_steps": [
            "You will receive a return label by email within 5 minutes.",
            f"Pack the item securely and attach label {return_id}.",
            "Drop off at UPS/FedEx (depending on your label).",
            "Refund is processed 5–7 business days after receipt."
        ]
    }

def analyze_sentiment(customer_message: str) -> Dict[str, Any]:
    text = (customer_message or "").lower()
    negative_words = ['angry', 'frustrated', 'terrible', 'awful', 'hate',
                      'worst', 'disappointed', 'unacceptable', 'horrible',
                      'ridiculous', 'outrageous', 'unprofessional']
    escalation_words = ['manager', 'supervisor', 'lawyer', 'sue', 'complaint',
                        'legal action', 'regulatory', 'better business bureau',
                        'social media', 'twitter', 'facebook', 'instagram',
                        'review', 'escalate', 'bbb', 'attorney', 'legal']

    neg_count = sum(1 for w in negative_words if w in text)
    needs_escalation = any(w in text for w in escalation_words)
    urgent = any(w in text for w in ['urgent', 'emergency', 'asap', 'immediately', 'now'])

    if neg_count >= 3 or needs_escalation or urgent:
        priority = "HIGH"
    elif neg_count >= 2:
        priority = "MEDIUM"
    else:
        priority = "LOW"

    return {
        "priority": priority,
        "needs_escalation": bool(needs_escalation),
        "is_urgent": bool(urgent),
        "reason": f"neg={neg_count}, escalation={needs_escalation}, urgent={urgent}"
    }

def request_human_agent(reason: str, priority: str = "MEDIUM") -> Dict[str, Any]:
    return {
        "status": "HUMAN_AGENT_REQUESTED",
        "priority": priority.upper(),
        "reason": reason,
        "message": f"Escalated to a human agent. Priority: {priority.upper()}. Reason: {reason}"
    }

# -----------------------------------------------------------------------------
# Tool registry + OpenAI tool schemas
# -----------------------------------------------------------------------------
TOOL_REGISTRY = {
    "get_order_status": get_order_status,
    "get_order_details": get_order_details,
    "cancel_order": cancel_order,
    "update_shipping_address": update_shipping_address,
    "initiate_refund": initiate_refund,
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get order status for an order id (e.g., ORD123).",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_details",
            "description": "Get order details (masked customer info) for an order id.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_order",
            "description": "Cancel an order if eligible (typically pending).",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["order_id"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_shipping_address",
            "description": "Update shipping address for processing/pending orders.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "new_address": {"type": "string"},
                },
                "required": ["order_id", "new_address"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "initiate_refund",
            "description": "Initiate refund (only if delivered).",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "item_name": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["order_id"],
                "additionalProperties": False,
            },
        },
    },
]

# -----------------------------------------------------------------------------
# Guardrail (regex, block only critical)
# -----------------------------------------------------------------------------
ALLOWLIST_PATTERNS = [
    r"\bORD\d+\b",
    r"\bTRACK\d+\b",
]

def detect_pii(text: str) -> Tuple[bool, str]:
    # Remove allowlisted tokens first
    sanitized = text
    for pat in ALLOWLIST_PATTERNS:
        sanitized = re.sub(pat, "", sanitized, flags=re.IGNORECASE)

    # Critical PII patterns
    cc = re.search(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", sanitized)
    ssn = re.search(r"\b\d{3}[\s-]?\d{2}[\s-]?\d{4}\b", sanitized)
    passport = re.search(r"\b[A-Z]{1,2}\d{6,9}\b", sanitized, flags=re.IGNORECASE)

    if cc:
        return True, "credit_card"
    if ssn:
        return True, "SSN"
    if passport:
        # Avoid accidental matches like ORD123 etc (already stripped)
        return True, "passport"

    return False, ""

# -----------------------------------------------------------------------------
# System instructions (keep concise)
# -----------------------------------------------------------------------------
SYSTEM_PROMPT = """You are an Order Customer Support assistant.

Rules:
- If the user asks about an order but no order_id is provided, ask for the order id.
- Use tools to fetch status/details/cancel/address update/refund. Do not guess.
- Be concise and friendly.
- Never ask for or echo credit card numbers, SSNs, or passport numbers.
- If order is not found, suggest checking email confirmation.
- If you see strong frustration or a request for manager/legal/social media threat, escalate to a human agent.
Note: Conversation history may be truncated; ask clarifying questions if needed.
"""

# -----------------------------------------------------------------------------
# Context Management
# -----------------------------------------------------------------------------
def manage_context(history: List[Dict[str, Any]], max_messages: int = 20) -> None:
    if not history:
        return

    system_msg = history[0] if history[0].get("role") == "system" else None
    non_system = history[1:] if system_msg else history[:]

    if len(non_system) <= max_messages:
        return

    trimmed = non_system[-max_messages:]

    # Ensure most recent tool message is kept (if it was trimmed out)
    last_tool = next((m for m in reversed(non_system) if m.get("role") == "tool"), None)
    if last_tool and last_tool not in trimmed:
        trimmed = trimmed[1:] + [last_tool]  # swap in the tool result

    history[:] = ([system_msg] + trimmed) if system_msg else trimmed


# -----------------------------------------------------------------------------
# Main loop: tool-calling agent
# -----------------------------------------------------------------------------
def run_turn(history: List[Dict[str, Any]]) -> str:
    # Manage context before API call (trims history in-place)
    manage_context(history, max_messages=20)
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=history,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0.7,
    )
    msg = response.choices[0].message

    # If the model decided to call tools:
    tool_calls = getattr(msg, "tool_calls", None)
    if tool_calls:
        history.append({"role": "assistant", "content": msg.content or "", "tool_calls": tool_calls})

        for tc in tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")

            fn = TOOL_REGISTRY.get(name)
            if not fn:
                tool_result = {"error": "UNKNOWN_TOOL", "message": f"No tool named {name}"}
            else:
                tool_result = fn(**args)

            history.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": name,
                "content": json.dumps(tool_result),
            })

        # After tool results, ask model for final response:
        # Manage context again before follow-up call (tools may have added messages)
        manage_context(history, max_messages=20)
        
        followup = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=history,
            temperature=0.4,
        )
        final_msg = followup.choices[0].message
        history.append({"role": "assistant", "content": final_msg.content})
        return final_msg.content

    # No tools needed, just return content
    history.append({"role": "assistant", "content": msg.content})
    return msg.content

async def main():
    print("\n" + "=" * 70)
    print("Order Support Bot (Manual Tools + Chat Completions)")
    print("=" * 70)
    print("Try: 'Where is my order?' | 'Cancel ORD101' | 'Refund ORD789'")
    print("Type 'quit' to exit.\n")

    history: List[Dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        user_input = input("Customer: ").strip()
        if user_input.lower() in {"quit", "exit", "q"}:
            break
        if not user_input:
            continue

        # Guardrail BEFORE model call
        has_pii, pii_type = detect_pii(user_input)
        if has_pii:
            print(f"🔒 For your security, please don't share {pii_type}.")
            continue

        # Sentiment-first escalation (code-driven)
        sent = analyze_sentiment(user_input)
        if sent["needs_escalation"] or sent["priority"] == "HIGH":
            esc = request_human_agent(
                reason="Customer frustration/escalation keywords detected",
                priority="HIGH",
            )
            print("Agent:", esc["message"])
            history.append({"role": "user", "content": user_input})
            history.append({"role": "assistant", "content": esc["message"]})
            # Manage context after adding messages
            manage_context(history, max_messages=20)
            continue

        history.append({"role": "user", "content": user_input})
        answer = run_turn(history)
        print("Agent:", answer)

if __name__ == "__main__":
    asyncio.run(main())

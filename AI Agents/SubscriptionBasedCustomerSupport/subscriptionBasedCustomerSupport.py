"""Customers can:
- Check their subscription status
- Update billing email
- Cancel their subscription
- Request a refund (only if eligible)
- Escalate to a human agent if frustrated
Note: Conversation history may be truncated; ask clarifying questions if needed.
"""

from dotenv import load_dotenv
import os
import asyncio
import json
import re
import hashlib
from typing import List, Dict, Any, Tuple
from openai import OpenAI
load_dotenv(override=True)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

mock_subscription_database = {
    "SUB1234567890": {
        "subscription_id": "SUB1234567890",
        "email": "test@example.com",
        "subscription_status": "Active",
        "billing_email": "test@example.com",
        "subscription_type": "Monthly",
        "subscription_start_date": "2025-01-01",
    },
    "SUB1234567891": {
        "subscription_id": "SUB1234567891",
        "email": "test2@example.com",
        "subscription_status": "Inactive",
        "billing_email": "test2@example.com",
        "subscription_type": "Yearly",
        "subscription_start_date": "2025-01-01",
    },
    "SUB1234567892": {
        "subscription_id": "SUB1234567892",
        "email": "test3@example.com",
        "subscription_status": "Cancelled",
        "billing_email": "test3@example.com",
        "subscription_type": "Quarterly",
        "subscription_start_date": "2025-01-01",
    },
    "SUB1234567893": {
        "subscription_id": "SUB1234567893",
        "email": "test4@example.com",
        "subscription_status": "Refunded",
        "billing_email": "test4@example.com",
        "subscription_type": "One-time",
        "subscription_start_date": "2025-01-01",
    },
    "SUB1234567894": {
        "subscription_id": "SUB1234567894",
        "email": "test5@example.com",
        "subscription_status": "Deferral",
        "billing_email": "test5@example.com",
        "subscription_type": "One-time",
        "subscription_start_date": "2025-01-01",
    },
    "SUB1234567895": {
        "subscription_id": "SUB1234567895",
        "email": "test6@example.com",
        "subscription_status": "Cancellation",
        "billing_email": "test6@example.com",
        "subscription_type": "One-time",
        "subscription_start_date": "2025-01-01",
    },
    "SUB1234567896": {
        "subscription_id": "SUB1234567896",
        "email": "test7@example.com",
        "subscription_status": "Other",
        "billing_email": "test7@example.com",
        "subscription_type": "One-time",
        "subscription_start_date": "2025-01-01",
    },
}

def get_subscription_status(subscription_id: str) -> str:
    """Get the subscription status for a given subscription_id"""
    # Validate format first (SUB + 10 digits = 13 characters total)
    if not subscription_id.startswith("SUB") or len(subscription_id) != 13:
        return json.dumps({"status": "INVALID_FORMAT", "message": "Subscription ID must be SUB followed by 10 digits"})
    
    subscription = mock_subscription_database.get(subscription_id)
       
    if subscription:
        return json.dumps({
            "subscription_id": subscription_id,
            "status": subscription["subscription_status"],
            "message": f"Subscription status: {subscription['subscription_status']}"
        })
    return json.dumps({
        "subscription_id": subscription_id,
        "status": "not_found", 
        "message": "No subscription found"
    })

def update_billing_email(subscription_id: str, new_email: str) -> str:
    """Update the billing email for a given subscription_id"""
    subscription = mock_subscription_database.get(subscription_id)
    if subscription:
            subscription["billing_email"] = new_email
            return "Billing email updated"
    return "No subscription found"

def cancel_subscription(subscription_id: str) -> Dict[str, Any]:
    subscription = mock_subscription_database.get(subscription_id)
    if not subscription:
        return {"status": "not_found", "message": "Subscription not found"}
    
    current_status = subscription["subscription_status"].lower()
    if current_status == "cancelled":
        return {
            "status": "ALREADY_CANCELLED",
            "message": "This subscription is already cancelled."
        }
    
    subscription["subscription_status"] = "Cancelled"
    return {
        "status": "CANCELLED",
        "message": "Subscription cancelled successfully"
    }

def request_refund(subscription_id: str, reason: str) -> str:
    """Request a refund for a given subscription_id. Only works if subscription is Cancelled or Active/Inactive."""
    subscription = mock_subscription_database.get(subscription_id)
    if not subscription:
        return json.dumps({
            "error": "NOT_FOUND",
            "subscription_id": subscription_id,
            "message": "No subscription found"
        })
    
    current_status = subscription.get("subscription_status", "").lower()
    
    # If already refunded or in refund process, cannot request another refund
    refund_statuses = ["refunded", "deferral", "cancellation", "other"]
    if current_status in refund_statuses:
        return json.dumps({
            "error": "REFUND_ALREADY_PROCESSED",
            "subscription_id": subscription_id,
            "current_status": current_status,
            "message": f"Refund has already been processed for this subscription. Current status: {current_status}"
        })
    
    # Map reason to status 
    reason_to_status = {
        "deferral": "Deferral",
        "cancellation": "Cancellation",
        "other": "Other"
    }
    
    if reason not in reason_to_status:
        return json.dumps({
            "error": "INVALID_REASON",
            "subscription_id": subscription_id,
            "message": "Invalid reason. Must be 'deferral', 'cancellation', or 'other'"
        })
    
    # Update subscription status
    subscription["subscription_status"] = reason_to_status[reason]
    
    return json.dumps({
        "status": "REFUND_REQUESTED",
        "subscription_id": subscription_id,
        "reason": reason,
        "message": "Refund request has been submitted successfully"
    })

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
    urgent = any(w in text for w in ['urgent', 'emergency', 'asap', 'immediately'])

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
        "message": f"I understand your concern requires immediate attention. Your request has been flagged for priority {priority.upper()} handling. A human agent will contact you shortly. For urgent matters, please call our support line at 1-800-SUPPORT or email support@example.com with your subscription ID."
    }

class FailureTracker:
    """
    Track conversation failures and escalate when thresholds are exceeded.
    Tracks:
    - Failed tool calls
    - Unsuccessful responses (customer indicates not resolved)
    - Repeated questions (same question multiple times)
    - API errors
    """
    def __init__(self, max_failures: int = 3, max_repeated_questions: int = 2, max_api_errors: int = 2):
        self.max_failures = max_failures
        self.max_repeated_questions = max_repeated_questions
        self.max_api_errors = max_api_errors
        self.reset()  # Initialize all counters
    
    def reset(self):
        """Reset failure tracking for a new conversation"""
        self.failure_count = 0
        self.repeated_questions = {}
        self.api_error_count = 0
        self.conversation_turns = 0
    
    def record_failed_tool_call(self, tool_name: str, error: str = ""):
        """Record a failed tool call"""
        self.failure_count += 1
        print(f"⚠️ Failed tool call: {tool_name}. Total failures: {self.failure_count}/{self.max_failures}")
    
    def record_api_error(self):
        """Record an API error"""
        self.api_error_count += 1
        print(f"⚠️ API error occurred. Total API errors: {self.api_error_count}/{self.max_api_errors}")
    
    def record_repeated_question(self, user_input: str):
        """Record a repeated question (similar to previous questions)"""
        # Simple hash of normalized input for comparison
        question_hash = hashlib.md5(user_input.lower().strip().encode()).hexdigest()[:16]  # Use shorter hash
        
        if question_hash in self.repeated_questions:
            self.repeated_questions[question_hash] += 1
        else:
            self.repeated_questions[question_hash] = 1
        
        count = self.repeated_questions[question_hash]
        print(f"⚠️ Repeated question detected (count: {count}/{self.max_repeated_questions})")
    
    def record_conversation_turn(self):
        """Record a conversation turn"""
        self.conversation_turns += 1
    
    def should_escalate(self) -> Tuple[bool, str]:
        """
        Check if we should escalate based on failure thresholds.
        Returns: (should_escalate, reason)
        """
        if self.failure_count >= self.max_failures:
            return True, f"Too many failed tool calls ({self.failure_count} >= {self.max_failures})"
        
        if self.api_error_count >= self.max_api_errors:
            return True, f"Too many API errors ({self.api_error_count} >= {self.max_api_errors})"
        
        # Check for repeated questions
        max_repeats = max(self.repeated_questions.values()) if self.repeated_questions else 0
        if max_repeats >= self.max_repeated_questions:
            return True, f"Customer asking same question repeatedly ({max_repeats} times)"
        
        # Escalate if conversation is very long without resolution (many turns)
        if self.conversation_turns >= 10 and self.failure_count >= 2:
            return True, f"Long conversation ({self.conversation_turns} turns) with multiple failures"
        
        return False, ""
    
    def get_status(self) -> Dict[str, Any]:
        """Get current failure tracking status"""
        return {
            "failure_count": self.failure_count,
            "api_error_count": self.api_error_count,
            "conversation_turns": self.conversation_turns,
            "max_repeated_questions": max(self.repeated_questions.values()) if self.repeated_questions else 0,
            "thresholds": {
                "max_failures": self.max_failures,
                "max_api_errors": self.max_api_errors,
                "max_repeated_questions": self.max_repeated_questions,
            }
        }

TOOL_REGISTRY = {
    "get_subscription_status": get_subscription_status,
    "update_billing_email": update_billing_email,
    "cancel_subscription": cancel_subscription,
    "request_refund": request_refund,
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_subscription_status",
            "description": "Get the subscription status for a given email",
            "parameters": {
                "type": "object",
                "properties": {
                    "subscription_id": {"type": "string"},
                },
                "required": ["subscription_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_billing_email",
            "description": "Update the billing email for a given email",
            "parameters": {
                "type": "object",
                "properties": {
                    "subscription_id": {"type": "string"},
                    "new_email": {"type": "string"},
                },
                "required": ["subscription_id", "new_email"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_subscription",
            "description": "Cancel the subscription for a given email",
            "parameters": {
                "type": "object",
                "properties": {
                    "subscription_id": {"type": "string"},
                },
                "required": ["subscription_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "request_refund",
            "description": "Request a refund for a given email",
            "parameters": {
                "type": "object",
                "properties": {
                    "subscription_id": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["subscription_id", "reason"],
            },
        },
    },
]   
ALLOWLIST_PATTERNS = [
    r"\bSUB\d+\b",  # Subscription IDs like SUB123
    r"\bTRACK\d+\b",  # Tracking numbers like TRACK123456
]

def detect_pii(text: str) -> Tuple[bool, str]:
    """
    Detect PII using deterministic regex patterns with allowlist.
    Returns: (has_pii, pii_type)
    """
    # Remove allowlisted tokens first
    sanitized = text
    for pat in ALLOWLIST_PATTERNS:
        sanitized = re.sub(pat, "", sanitized, flags=re.IGNORECASE)

    # Critical PII patterns
    # Credit card: 4 groups of 4 digits (with spaces/dashes)
    cc = re.search(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", sanitized)
    
    # SSN: XXX-XX-XXXX or XXX XX XXXX (but check context to avoid phone numbers)
    ssn_match = re.search(r"\b\d{3}[\s-]?\d{2}[\s-]?\d{4}\b", sanitized)
    ssn = None
    if ssn_match:
        # Check if it's likely an SSN (not phone number - phone usually has context)
        context_lower = text.lower()
        phone_context = any(word in context_lower for word in ['phone', 'call', 'telephone', 'mobile', 'cell'])
        if not phone_context:
            ssn = ssn_match
    
    # Passport: 1-2 letters followed by 6-9 digits
    passport_match = re.search(r"\b[A-Z]{1,2}\d{6,9}\b", sanitized, flags=re.IGNORECASE)
    passport = None
    if passport_match:
        # Exclude subscription IDs and other allowlisted patterns
        match_text = passport_match.group()
        # Check if it matches any allowlist pattern
        is_allowlisted = False
        for allowlist_pattern in ALLOWLIST_PATTERNS:
            if re.search(allowlist_pattern, match_text, re.IGNORECASE):
                is_allowlisted = True
                break
        # Also check common prefixes
        match_upper = match_text.upper()
        excluded_prefixes = ['SUB', 'TRACK']
        if any(match_upper.startswith(prefix) for prefix in excluded_prefixes):
            is_allowlisted = True
        
        if not is_allowlisted:
            passport = passport_match

    if cc:
        return True, "credit_card"
    if ssn:
        return True, "SSN"
    if passport:
        return True, "passport"

    return False, ""


SYSTEM_PROMPT = """You are a customer support agent for a subscription-based service. You specialize in assisting customers with their subscription management, billing inquiries, cancellations, and refund requests. Use the tools available to you to resolve the issue efficiently and professionally. You have access to subscription management systems, billing information, and account policies. Your goal is to resolve subscription-related issues quickly when possible. Start by understanding the complete situation before proposing solutions, ask follow-up questions if you do not understand.

Response Framework:
1. Identify the core issue - Look beyond surface complaints to understand what the customer actually needs (billing problem, cancellation request, account access, etc.)
2. Gather necessary context - Use available tools to verify subscription status, check billing details, or review account information before responding
3. Provide clear resolution - Offer concrete next steps with realistic timelines for cancellations, refunds, or account updates
4. Confirm satisfaction - Ensure the customer understands the resolution and knows how to follow up if needed

Guidelines:
- When a user mentions a subscription, always check its status using get_subscription_status before suggesting next steps
- If a user wants to update their billing email, verify the subscription exists first, then use update_billing_email tool
- For cancellation requests, check subscription status first, then use cancel_subscription tool to process the cancellation
- For refund requests, ALWAYS check subscription status first using get_subscription_status. If status is already "Refunded", "Deferral", "Cancellation", or "Other", DO NOT process another refund request. Instead, explain that a refund has already been processed and if the customer hasn't received it, they need to contact support directly
- If a customer says they haven't received a refund but the status shows "Refunded", acknowledge their concern, explain the status, and direct them to contact billing support directly as refund processing issues require human assistance
- When multiple solutions exist, choose the simplest one that fully addresses the issue
- If you cannot resolve an issue with available tools or if the situation requires special handling beyond standard policies, inform the customer that they will need to contact support directly
- Acknowledge frustration or urgency in the user's tone and respond with appropriate empathy
- Always confirm the subscription_id before making any changes to avoid errors
- If a subscription is not found, ask the user to verify their subscription ID or check their confirmation email"""

def summarize_old_messages(old_messages: List[Dict[str, Any]]) -> str:
    """
    Summarize old conversation messages using LLM.
    Returns a summary string of the conversation.
    """
    if not old_messages:
        return ""
    
    # Convert messages to text format for summarization
    conversation_text = "\n".join([
        f"{msg.get('role', 'unknown').upper()}: {msg.get('content', '')}"
        for msg in old_messages
        if msg.get('content')  # Skip empty messages
    ])
    
    if not conversation_text.strip():
        return ""
    
    # Create summarization prompt
    summary_prompt = f"""Summarize the following customer support conversation, focusing on:
- The main issue or request
- Key facts discussed (subscription IDs, statuses, actions taken)
- Important context for continuing the conversation

Conversation:
{conversation_text}

Provide a concise summary (2-3 sentences):"""
    
    try:
        # Call LLM for summarization (using same client but without tools)
        summary_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that summarizes conversations concisely."},
                {"role": "user", "content": summary_prompt}
            ],
            temperature=0.3,  # Lower temperature for more deterministic summaries
            max_tokens=150,  # Keep summaries concise
        )
        summary = summary_response.choices[0].message.content
        return summary.strip()
    except Exception as e:
        # Fallback: return basic summary if LLM call fails
        print(f"Warning: Summarization failed: {e}. Using basic summary.")
        return f"Previous conversation about: {old_messages[0].get('content', '')[:100]}..."

def manage_context(history: List[Dict[str, Any]], max_messages: int = 20, use_summarization: bool = False) -> None:
    """
    Manage conversation context by trimming or summarizing old messages.
    
    Args:
        history: Conversation history list (modified in-place)
        max_messages: Maximum number of recent messages to keep
        use_summarization: If True, summarize old messages instead of dropping them
    """
    if not history:
        return
    system_msg = history[0] if history[0].get("role") == "system" else None
    non_system = history[1:] if system_msg else history[:]
    
    if len(non_system) <= max_messages:
        return  # No trimming needed
    
    # Split messages: old (to summarize/trim) and recent (to keep)
    keep_count = max_messages - 2  # Reserve 2 slots: one for summary, one for potential tool result
    old_messages = non_system[:-keep_count]
    recent_messages = non_system[-keep_count:]
    
    if use_summarization:
        # Summarize old messages
        summary = summarize_old_messages(old_messages)
        if summary:
            # Create summary message
            summary_msg = {
                "role": "system",
                "content": f"Previous conversation summary: {summary}"
            }
            # Combine: system message, summary, recent messages
            history[:] = ([system_msg, summary_msg] + recent_messages) if system_msg else [summary_msg] + recent_messages
        else:
            # Fallback to simple trimming if summarization failed
            trimmed = non_system[-max_messages:]
            last_tool = next((m for m in reversed(non_system) if m.get("role") == "tool"), None)    
            if last_tool and last_tool not in trimmed:
                trimmed = trimmed[1:] + [last_tool]
            history[:] = ([system_msg] + trimmed) if system_msg else trimmed
    else:
        # Simple trimming (original behavior)
        trimmed = non_system[-max_messages:]
        last_tool = next((m for m in reversed(non_system) if m.get("role") == "tool"), None)    
        if last_tool and last_tool not in trimmed:
            trimmed = trimmed[1:] + [last_tool]  # swap in the tool result
        history[:] = ([system_msg] + trimmed) if system_msg else trimmed

def run_turn(history: List[Dict[str, Any]], use_summarization: bool = False, failure_tracker: FailureTracker = None) -> str:
    # Manage context before API call (trims history in-place)
    # Set use_summarization=True to enable summarization instead of simple trimming
    manage_context(history, max_messages=20, use_summarization=use_summarization)
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=history,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.7,
        )
        msg = response.choices[0].message
    except Exception as e:
        # Record API error
        if failure_tracker:
            failure_tracker.record_api_error()
            should_escalate, reason = failure_tracker.should_escalate()
            if should_escalate:
                esc = request_human_agent(reason=reason, priority="HIGH")
                return esc["message"]
        # Re-raise to be handled by caller
        raise
    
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
                if failure_tracker:
                    failure_tracker.record_failed_tool_call(name, "UNKNOWN_TOOL")
            else:
                try:
                    tool_result = fn(**args)
                    # Check if tool returned an error
                    if isinstance(tool_result, str):
                        try:
                            parsed = json.loads(tool_result)
                            if parsed.get("error") or parsed.get("status") in ["not_found", "INVALID_FORMAT", "INVALID_REASON", "ALREADY_CANCELLED", "REFUND_ALREADY_PROCESSED"]:
                                if failure_tracker:
                                    failure_tracker.record_failed_tool_call(name, parsed.get("error", "tool_error"))
                        except (json.JSONDecodeError, TypeError):
                            pass  # Not JSON, assume success
                    elif isinstance(tool_result, dict):
                        if tool_result.get("error") or tool_result.get("status") in ["not_found", "INVALID_FORMAT", "INVALID_REASON", "ALREADY_CANCELLED", "REFUND_ALREADY_PROCESSED"]:
                            if failure_tracker:
                                failure_tracker.record_failed_tool_call(name, tool_result.get("error", "tool_error"))
                except Exception as e:
                    tool_result = {"error": "EXECUTION_ERROR", "message": str(e)}
                    if failure_tracker:
                        failure_tracker.record_failed_tool_call(name, str(e))

            history.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": name,
                "content": json.dumps(tool_result),
            })

        # After tool results, ask model for final response:
        # Manage context again before follow-up call (tools may have added messages)
        manage_context(history, max_messages=20, use_summarization=use_summarization)
        
        try:
            followup = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=history,
                temperature=0.4,
            )
            final_msg = followup.choices[0].message
        except Exception as e:
            if failure_tracker:
                failure_tracker.record_api_error()
                should_escalate, reason = failure_tracker.should_escalate()
                if should_escalate:
                    esc = request_human_agent(reason=reason, priority="HIGH")
                    return esc["message"]
            raise
        history.append({"role": "assistant", "content": final_msg.content})
        return final_msg.content

    # No tools needed, just return content
    history.append({"role": "assistant", "content": msg.content})
    return msg.content

async def main():
    """Main function"""
    history: List[Dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    # Initialize failure tracker with configurable thresholds
    failure_tracker = FailureTracker(
        max_failures=3,  # Escalate after 3 failed tool calls
        max_repeated_questions=2,  # Escalate if same question asked 2+ times
        max_api_errors=2  # Escalate after 2 API errors
    )
    
    while True:
        user_input = input("User: ")
        if user_input.lower() in {"quit", "exit", "q"}:
            break
        if not user_input:
            continue

        has_pii, pii_type = detect_pii(user_input)
        if has_pii:
            print(f"🔒 For your security, please don't share {pii_type}.")
            continue
        
        # Record conversation turn
        failure_tracker.record_conversation_turn()
        
        # Check for repeated questions (simple detection)
        failure_tracker.record_repeated_question(user_input)
        
        # Check failure thresholds before processing
        should_escalate, reason = failure_tracker.should_escalate()
        if should_escalate:
            esc = request_human_agent(
                reason=f"Failure threshold exceeded: {reason}",
                priority="HIGH",
            )
            print("Agent:", esc["message"])
            history.append({"role": "user", "content": user_input})
            history.append({"role": "assistant", "content": esc["message"]})
            manage_context(history, max_messages=20, use_summarization=False)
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
            manage_context(history, max_messages=20, use_summarization=False)
            continue

        history.append({"role": "user", "content": user_input})
        
        # Set use_summarization=True to enable summarization-based context management
        try:
            answer = run_turn(history, use_summarization=False, failure_tracker=failure_tracker)
            
            # Check failure thresholds after processing
            should_escalate, reason = failure_tracker.should_escalate()
            if should_escalate:
                esc = request_human_agent(
                    reason=f"Failure threshold exceeded: {reason}",
                    priority="HIGH",
                )
                print("Agent:", esc["message"])
                history.append({"role": "assistant", "content": esc["message"]})
            else:
                print("Agent:", answer)
        except Exception as e:
            print(f"Error: {e}")
            # Failure tracker already recorded the error in run_turn
            should_escalate, reason = failure_tracker.should_escalate()
            if should_escalate:
                esc = request_human_agent(
                    reason=f"Error occurred: {reason}",
                    priority="HIGH",
                )
                print("Agent:", esc["message"])
                history.append({"role": "assistant", "content": esc["message"]})

if __name__ == "__main__":
    asyncio.run(main())

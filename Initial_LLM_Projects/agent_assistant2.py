"""
Customer Service Agent Assistant - 1 Hour Interview Demo
Simplified but production-ready implementation

Key Features (Optimized for 1-hour demo):
1. Order lookup
2. Sentiment analysis with escalation detection
3. PII detection and masking
4. Response suggestions
"""

import os
import re
import json
import time
from typing import Dict, List, Tuple
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


# ============================================================================
# MOCK DATA
# ============================================================================

ORDERS = {
    "ORD-001": {
        "customer": "John Smith",
        "status": "shipped",
        "items": "Wireless Headphones ($129.99)",
        "tracking": "1Z999AA10123456784",
        "ordered_date": "Dec 15, 2024",
        "delivery_estimate": "Dec 27, 2024"
    },
    "ORD-002": {
        "customer": "Jane Doe", 
        "status": "delivered",
        "items": "Laptop Stand ($49.99)",
        "ordered_date": "Nov 10, 2024",
        "delivered_date": "Nov 15, 2024"
    }
}


# ============================================================================
# GUARDRAILS - PII Detection
# ============================================================================

def detect_and_mask_pii(text: str) -> Tuple[str, bool]:
    """
    Detect and mask PII (Credit cards, SSN, Phone numbers)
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
    
    # Phone: 555-123-4567
    if re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', masked) and 'ORD-' not in masked:
        masked = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE_REDACTED]', masked)
        had_pii = True
    
    return masked, had_pii


# ============================================================================
# TOOLS
# ============================================================================

def lookup_order(order_id: str) -> str:
    """Look up order information"""
    order = ORDERS.get(order_id)
    if order:
        return json.dumps(order, indent=2)
    return f"Order {order_id} not found"


def analyze_sentiment(customer_message: str) -> str:
    """
    Analyze customer sentiment - detect frustration/escalation
    In production: ML model. Here: keyword-based for demo
    """
    text_lower = customer_message.lower()
    
    # Negative indicators
    negative_words = ['angry', 'frustrated', 'terrible', 'awful', 'hate', 
                     'worst', 'disappointed', 'unacceptable']
    neg_count = sum(1 for word in negative_words if word in text_lower)
    
    # Escalation triggers
    escalation_words = ['manager', 'supervisor', 'lawyer', 'sue', 'complaint']
    needs_escalation = any(word in text_lower for word in escalation_words)
    
    if neg_count >= 2 or needs_escalation:
        sentiment = "NEGATIVE"
        confidence = 0.85
    elif neg_count == 1:
        sentiment = "NEUTRAL" 
        confidence = 0.65
    else:
        sentiment = "POSITIVE"
        confidence = 0.75
    
    return json.dumps({
        "sentiment": sentiment,
        "confidence": confidence,
        "needs_escalation": needs_escalation,
        "reason": f"Detected {neg_count} negative indicators, escalation={needs_escalation}"
    })


def suggest_response(situation: str, sentiment: str = "neutral") -> str:
    """Generate empathetic response template"""
    
    templates = {
        "order_issue": {
            "negative": "I completely understand your frustration. Let me check your order right away and see what we can do to help.",
            "neutral": "I'd be happy to look into your order. Let me pull up the details.",
            "positive": "I'll be glad to help! Let me check on that order for you."
        },
        "general": {
            "negative": "I sincerely apologize for the trouble. I want to make this right for you.",
            "neutral": "I'd be happy to help you with that.",
            "positive": "Great! I'm here to help."
        }
    }
    
    response = templates.get(situation, templates["general"]).get(sentiment.lower(), templates["general"]["neutral"])
    
    return json.dumps({
        "suggested_response": response,
        "tone": "empathetic and professional"
    })


# Map tool names
TOOLS_MAP = {
    "lookup_order": lookup_order,
    "analyze_sentiment": analyze_sentiment,
    "suggest_response": suggest_response,
}


# ============================================================================
# TOOL DEFINITIONS FOR OPENAI
# ============================================================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Look up order details by order ID. Use when customer mentions an order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order ID in format ORD-XXX"
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_sentiment",
            "description": "Analyze customer sentiment to detect frustration or escalation needs. Call this for EVERY customer message.",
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
            "name": "suggest_response",
            "description": "Generate an empathetic response suggestion for the agent",
            "parameters": {
                "type": "object",
                "properties": {
                    "situation": {
                        "type": "string",
                        "description": "Type of situation",
                        "enum": ["order_issue", "general"]
                    },
                    "sentiment": {
                        "type": "string",
                        "description": "Customer sentiment",
                        "enum": ["positive", "neutral", "negative"]
                    }
                },
                "required": ["situation"]
            }
        }
    }
]


# ============================================================================
# AGENT ASSISTANT
# ============================================================================

SYSTEM_PROMPT = """You are an AI assistant helping customer service agents in real-time.

YOUR ROLE:
- Analyze customer sentiment and flag escalations
- Look up order information when needed
- Suggest empathetic responses to help agents

CRITICAL RULES:
1. ALWAYS analyze sentiment for customer messages
2. Provide suggestions to the AGENT (not direct customer responses)
3. Flag when escalation needed (manager, supervisor mentions)
4. Be concise - agents need quick, actionable info

WORKFLOW:
Customer message → Analyze sentiment → Look up data if needed → Suggest agent response
"""


class AgentAssistant:
    """Streamlined agent assistant for 1-hour demo"""
    
    def __init__(self):
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.metrics = {
            "messages_processed": 0,
            "tools_called": 0,
            "pii_detected": 0,
            "escalations_flagged": 0
        }
    
    def process_customer_message(self, message: str) -> Dict:
        """Process customer message and provide agent suggestions"""
        start = time.time()
        
        # 1. PII Detection
        masked_msg, had_pii = detect_and_mask_pii(message)
        if had_pii:
            self.metrics["pii_detected"] += 1
        
        # 2. Add to conversation
        self.history.append({"role": "user", "content": f"[CUSTOMER]: {masked_msg}"})
        
        # Keep only last 10 messages + system
        if len(self.history) > 11:
            self.history = [self.history[0]] + self.history[-10:]
        
        # 3. Call API
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=self.history,
            tools=TOOLS,
            tool_choice="auto"
        )
        
        response_msg = response.choices[0].message
        self.history.append(response_msg)
        
        # 4. Execute tools
        tool_results = []
        if response_msg.tool_calls:
            self.metrics["tools_called"] += len(response_msg.tool_calls)
            
            for tool_call in response_msg.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)
                
                # Execute
                result = TOOLS_MAP[func_name](**func_args)
                tool_results.append({
                    "tool": func_name,
                    "result": result
                })
                
                # Check for escalation
                if func_name == "analyze_sentiment" and "needs_escalation" in result:
                    data = json.loads(result)
                    if data.get("needs_escalation"):
                        self.metrics["escalations_flagged"] += 1
                
                # Add to history
                self.history.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": func_name,
                    "content": result
                })
            
            # Get final response
            final_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.history
            )
            suggestion = final_response.choices[0].message.content
            self.history.append(final_response.choices[0].message)
        else:
            suggestion = response_msg.content
        
        self.metrics["messages_processed"] += 1
        latency = round((time.time() - start) * 1000, 2)
        
        return {
            "suggestion": suggestion,
            "tool_results": tool_results,
            "had_pii": had_pii,
            "latency_ms": latency,
            "metrics": self.metrics.copy()
        }


# ============================================================================
# DEMO INTERFACE
# ============================================================================

def print_header():
    print("\n" + "="*70)
    print("  CUSTOMER SERVICE AGENT ASSISTANT - Cresta Interview Demo")
    print("="*70)
    print("\nHelps agents with:")
    print("  ✓ Real-time sentiment analysis")
    print("  ✓ Order lookup")
    print("  ✓ Response suggestions")
    print("  ✓ PII detection & masking")
    print("  ✓ Escalation flagging")
    print("\nCommands: Type customer message, 'metrics', or 'quit'")
    print("="*70 + "\n")


def run_demo():
    """Interactive demo"""
    print_header()
    assistant = AgentAssistant()
    
    while True:
        try:
            user_input = input("Customer: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n📊 Session Metrics:")
                for key, val in assistant.metrics.items():
                    print(f"  {key}: {val}")
                print("\nGoodbye! 👋\n")
                break
            
            if user_input.lower() == 'metrics':
                print("\n📊 Current Metrics:")
                for key, val in assistant.metrics.items():
                    print(f"  {key}: {val}")
                continue
            
            if not user_input:
                continue
            
            # Process message
            print("\n" + "─"*70)
            result = assistant.process_customer_message(user_input)
            
            # Display results
            if result['had_pii']:
                print("🚨 PII DETECTED & MASKED")
            
            if result['tool_results']:
                print(f"\n🔧 Tools Called: {len(result['tool_results'])}")
                for tr in result['tool_results']:
                    print(f"  • {tr['tool']}")
                    if 'escalation' in tr['result'].lower():
                        data = json.loads(tr['result'])
                        if data.get('needs_escalation'):
                            print("    ⚠️  ESCALATION NEEDED!")
            
            print(f"\n⏱️  Latency: {result['latency_ms']}ms")
            print(f"\n💡 AGENT SUGGESTION:")
            print("─"*70)
            print(result['suggestion'])
            print("─"*70 + "\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    run_demo()

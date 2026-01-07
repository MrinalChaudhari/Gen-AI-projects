"""
Customer Service Agent Assistant - Cresta AI Interview Demo
Real-time AI assistant for customer service agents in e-commerce

Key Features:
- Order lookup and management
- Policy knowledge base
- Sentiment analysis
- Response suggestions
- PII detection and masking
- Compliance guardrails
"""

import os
import re
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


# ============================================================================
# MOCK DATA - In production, these would be real databases/APIs
# ============================================================================

# Mock customer database
CUSTOMER_DATABASE = {
    "customer@email.com": {
        "customer_id": "CUST-12345",
        "name": "John Smith",
        "tier": "Gold",
        "lifetime_value": 5400.00,
        "orders_count": 12
    }
}

# Mock order database
ORDER_DATABASE = {
    "ORD-78901": {
        "order_id": "ORD-78901",
        "customer_email": "customer1@email.com",
        "order_date": "2024-12-15",
        "status": "shipped",
        "tracking": "1Z999AA10123456784",
        "items": [
            {"name": "Wireless Headphones", "price": 129.99, "quantity": 1},
            {"name": "Phone Case", "price": 19.99, "quantity": 2}
        ],
        "total": 169.97,
        "estimated_delivery": "2024-12-26",
        "return_eligible": True
    },
    "ORD-78902": {
        "order_id": "ORD-78902",
        "customer_email": "customer@email.com",
        "order_date": "2024-11-10",
        "status": "delivered",
        "delivered_date": "2024-11-15",
        "items": [
            {"name": "Laptop Stand", "price": 49.99, "quantity": 1}
        ],
        "total": 49.99,
        "return_eligible": False  # Outside 30-day window
    }
}

# Company policies
POLICIES = {
    "returns": {
        "window_days": 30,
        "conditions": [
            "Item must be unused and in original packaging",
            "Return shipping is free for defective items",
            "Customer pays return shipping for change of mind",
            "Refund processed within 5-7 business days after receipt"
        ],
        "exclusions": ["Final sale items", "Digital products", "Personalized items"]
    },
    "refunds": {
        "processing_time": "5-7 business days",
        "method": "Original payment method",
        "partial_refunds": "Available for damaged items with photos"
    },
    "shipping": {
        "standard": "5-7 business days",
        "expedited": "2-3 business days",
        "international": "10-15 business days",
        "free_threshold": 50.00
    },
    "warranty": {
        "electronics": "1 year manufacturer warranty",
        "accessories": "90 days",
        "claim_process": "Contact support with proof of purchase"
    }
}


# ============================================================================
# GUARDRAILS - PII Detection and Compliance
# ============================================================================

class ComplianceGuardrails:
    """Detect and handle PII, compliance violations"""
    
    # PII patterns
    PII_PATTERNS = {
        'credit_card': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
        'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
        'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        # We'll allow email for order lookup
    }
    
    # Prohibited statements (compliance violations)
    PROHIBITED_STATEMENTS = [
        r"guarantee.*delivery.*\d+.*day",  # Don't guarantee delivery dates
        r"definitely.*arrive",
        r"promise.*refund",  # Don't promise refunds without verification
        r"always.*in stock",
        r"medical.*advice",  # No medical claims
        r"legal.*advice",
    ]
    
    @classmethod
    def detect_pii(cls, text: str) -> Dict[str, List[str]]:
        """Detect PII in text"""
        detected = {}
        
        for pii_type, pattern in cls.PII_PATTERNS.items():
            if pii_type == 'email':
                continue  # Allow emails for order lookup
            
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                detected[pii_type] = matches
        
        return detected
    
    @classmethod
    def mask_pii(cls, text: str) -> Tuple[str, bool]:
        """
        Mask PII in text
        Returns: (masked_text, had_pii)
        """
        masked = text
        had_pii = False
        
        # Mask credit cards
        if re.search(cls.PII_PATTERNS['credit_card'], masked):
            masked = re.sub(cls.PII_PATTERNS['credit_card'], '[CREDIT_CARD_REDACTED]', masked)
            had_pii = True
        
        # Mask SSN
        if re.search(cls.PII_PATTERNS['ssn'], masked):
            masked = re.sub(cls.PII_PATTERNS['ssn'], '[SSN_REDACTED]', masked)
            had_pii = True
        
        # Mask phone (but be careful not to mask order IDs)
        if re.search(cls.PII_PATTERNS['phone'], masked) and 'ORD-' not in masked:
            masked = re.sub(cls.PII_PATTERNS['phone'], '[PHONE_REDACTED]', masked)
            had_pii = True
        
        return masked, had_pii
    
    @classmethod
    def check_compliance(cls, text: str) -> List[str]:
        """Check for compliance violations in agent responses"""
        violations = []
        
        text_lower = text.lower()
        for pattern in cls.PROHIBITED_STATEMENTS:
            if re.search(pattern, text_lower):
                violations.append(f"Prohibited statement detected: {pattern}")
        
        return violations


# ============================================================================
# TOOLS - Customer Service Functions
# ============================================================================

def lookup_order(order_id: str = None, customer_email: str = None) -> str:
    """
    Look up order information by order ID or customer email
    """
    try:
        if order_id:
            order = ORDER_DATABASE.get(order_id)
            if order:
                return json.dumps(order, indent=2)
            return f"Order {order_id} not found"
        
        elif customer_email:
            orders = [o for o in ORDER_DATABASE.values() 
                     if o['customer_email'] == customer_email]
            if orders:
                return json.dumps(orders, indent=2)
            return f"No orders found for {customer_email}"
        
        return "Please provide order_id or customer_email"
    
    except Exception as e:
        return f"Error looking up order: {str(e)}"


def get_policy_info(policy_type: str) -> str:
    """
    Retrieve company policy information
    policy_type: 'returns', 'refunds', 'shipping', 'warranty'
    """
    try:
        policy = POLICIES.get(policy_type.lower())
        if policy:
            return json.dumps(policy, indent=2)
        
        available = ", ".join(POLICIES.keys())
        return f"Policy type '{policy_type}' not found. Available: {available}"
    
    except Exception as e:
        return f"Error retrieving policy: {str(e)}"


def analyze_sentiment(conversation_snippet: str) -> str:
    """
    Analyze customer sentiment from conversation
    In production, this would call a real sentiment analysis model
    """
    try:
        # Simple keyword-based sentiment (in production, use ML model)
        negative_keywords = ['angry', 'frustrated', 'upset', 'terrible', 'awful', 
                           'hate', 'worst', 'disappointed', 'unacceptable', 'ridiculous']
        positive_keywords = ['thanks', 'great', 'appreciate', 'happy', 'excellent', 
                           'perfect', 'wonderful', 'pleased']
        
        text_lower = conversation_snippet.lower()
        
        negative_count = sum(1 for kw in negative_keywords if kw in text_lower)
        positive_count = sum(1 for kw in positive_keywords if kw in text_lower)
        
        # Check for escalation triggers
        escalation_triggers = ['manager', 'supervisor', 'lawyer', 'sue', 'complaint']
        needs_escalation = any(trigger in text_lower for trigger in escalation_triggers)
        
        if negative_count > positive_count + 2:
            sentiment = "NEGATIVE"
            confidence = min(0.7 + (negative_count * 0.1), 0.95)
        elif positive_count > negative_count + 1:
            sentiment = "POSITIVE"
            confidence = min(0.7 + (positive_count * 0.1), 0.95)
        else:
            sentiment = "NEUTRAL"
            confidence = 0.6
        
        result = {
            "sentiment": sentiment,
            "confidence": confidence,
            "needs_escalation": needs_escalation,
            "reasoning": f"Detected {negative_count} negative and {positive_count} positive indicators"
        }
        
        return json.dumps(result, indent=2)
    
    except Exception as e:
        return f"Error analyzing sentiment: {str(e)}"


def suggest_response(situation: str, customer_sentiment: str = "neutral") -> str:
    """
    Generate empathetic response suggestions for agents
    """
    try:
        templates = {
            "order_delay": {
                "negative": "I completely understand your frustration about the delay. Let me check on your order right away and see what we can do to help.",
                "neutral": "I'd be happy to look into your order status. Let me pull up the details for you.",
                "positive": "Thanks for reaching out! Let me check on that order for you right away."
            },
            "refund_request": {
                "negative": "I sincerely apologize for the trouble you've experienced. I want to make this right for you. Let me review your order and our return policy to find the best solution.",
                "neutral": "I'd be happy to help with your refund request. Let me look into the details of your order.",
                "positive": "I'll be glad to assist with that refund. Let me check your order details."
            },
            "product_inquiry": {
                "negative": "I'm sorry to hear you're having concerns. I want to make sure we find the right solution for you.",
                "neutral": "I'd be happy to provide more information about that product.",
                "positive": "Great question! I'd be glad to help you learn more about that."
            }
        }
        
        situation_key = situation.lower().replace(" ", "_")
        sentiment_key = customer_sentiment.lower()
        
        if situation_key in templates:
            response = templates[situation_key].get(sentiment_key, templates[situation_key]['neutral'])
        else:
            response = "I'd be happy to help you with that. Let me look into this for you."
        
        return json.dumps({
            "suggested_response": response,
            "tone": "empathetic and helpful",
            "tips": [
                "Acknowledge the customer's feelings",
                "Use active voice and personal pronouns (I, we)",
                "Provide clear next steps"
            ]
        }, indent=2)
    
    except Exception as e:
        return f"Error generating suggestion: {str(e)}"


def check_return_eligibility(order_id: str) -> str:
    """
    Check if an order is eligible for return based on policies
    """
    try:
        order = ORDER_DATABASE.get(order_id)
        if not order:
            return f"Order {order_id} not found"
        
        # Check if already marked as eligible
        if order.get('return_eligible') is False:
            return json.dumps({
                "eligible": False,
                "reason": "Order is outside the 30-day return window",
                "order_date": order['order_date'],
                "policy_window_days": POLICIES['returns']['window_days']
            }, indent=2)
        
        return json.dumps({
            "eligible": True,
            "conditions": POLICIES['returns']['conditions'],
            "process": "Customer can initiate return through account portal or contact support"
        }, indent=2)
    
    except Exception as e:
        return f"Error checking eligibility: {str(e)}"


# Map tool names to functions
AVAILABLE_TOOLS = {
    "lookup_order": lookup_order,
    "get_policy_info": get_policy_info,
    "analyze_sentiment": analyze_sentiment,
    "suggest_response": suggest_response,
    "check_return_eligibility": check_return_eligibility,
}


# ============================================================================
# TOOL DEFINITIONS FOR OPENAI
# ============================================================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Look up order information by order ID or customer email. Use this when customer mentions their order or asks about order status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID (format: ORD-XXXXX)"
                    },
                    "customer_email": {
                        "type": "string",
                        "description": "Customer's email address"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_policy_info",
            "description": "Retrieve company policy information for returns, refunds, shipping, or warranty. Use when customer asks about policies or to verify eligibility.",
            "parameters": {
                "type": "object",
                "properties": {
                    "policy_type": {
                        "type": "string",
                        "description": "Type of policy to retrieve",
                        "enum": ["returns", "refunds", "shipping", "warranty"]
                    }
                },
                "required": ["policy_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_sentiment",
            "description": "Analyze customer sentiment from their messages. Use this to detect frustration, satisfaction, or escalation needs. ALWAYS call this for customer messages.",
            "parameters": {
                "type": "object",
                "properties": {
                    "conversation_snippet": {
                        "type": "string",
                        "description": "The customer's message or recent conversation text to analyze"
                    }
                },
                "required": ["conversation_snippet"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "suggest_response",
            "description": "Generate empathetic response suggestions for the agent based on the situation and customer sentiment.",
            "parameters": {
                "type": "object",
                "properties": {
                    "situation": {
                        "type": "string",
                        "description": "The situation type",
                        "enum": ["order_delay", "refund_request", "product_inquiry", "general"]
                    },
                    "customer_sentiment": {
                        "type": "string",
                        "description": "Customer's current sentiment",
                        "enum": ["positive", "neutral", "negative"]
                    }
                },
                "required": ["situation"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_return_eligibility",
            "description": "Check if a specific order is eligible for return based on company policies and order date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID to check (format: ORD-XXXXX)"
                    }
                },
                "required": ["order_id"]
            }
        }
    }
]


# ============================================================================
# CONTEXT ENGINEERING
# ============================================================================

@dataclass
class AgentContext:
    """Context about the agent and current conversation"""
    agent_id: str = "AGENT-001"
    agent_name: str = "Sarah"
    customer_name: str = None
    customer_email: str = None
    conversation_start: datetime = None
    interaction_count: int = 0


def build_system_prompt(context: AgentContext) -> str:
    """Build context-aware system prompt for agent assistant"""
    return f"""You are an AI assistant helping customer service agent {context.agent_name} (ID: {context.agent_id}) provide excellent support.

YOUR ROLE:
- Provide real-time suggestions and information to help the agent
- Look up orders, policies, and customer information when needed
- Analyze customer sentiment and flag escalations
- Suggest empathetic responses
- Ensure compliance with company policies

CRITICAL RULES:
1. ALWAYS analyze sentiment for customer messages
2. Suggest actions to the AGENT, don't speak directly to the customer
3. Flag when escalation is needed
4. Never guarantee delivery dates or promise refunds without verification
5. Maintain professional, empathetic tone
6. Be concise - agents need quick, actionable information

AVAILABLE INFORMATION:
- Order database (lookup by order ID or email)
- Company policies (returns, refunds, shipping, warranty)
- Sentiment analysis
- Response templates

EXAMPLE WORKFLOW:
Customer: "My order still hasn't arrived!"
1. Analyze sentiment (likely negative/frustrated)
2. Look up their order
3. Check shipping status
4. Suggest empathetic response
5. Provide clear next steps for agent

Current conversation started: {context.conversation_start or 'Just now'}
"""


def manage_context(messages: List[Dict], max_turns: int = 15) -> List[Dict]:
    """Manage conversation context window"""
    if len(messages) <= max_turns * 2 + 1:
        return messages
    
    system_msgs = [m for m in messages if m.get("role") == "system"]
    recent_msgs = messages[-(max_turns * 2):]
    
    return system_msgs + recent_msgs


# ============================================================================
# MAIN AGENT ASSISTANT
# ============================================================================

class CustomerServiceAssistant:
    """Real-time agent assistant for customer service"""
    
    def __init__(self, agent_context: AgentContext = None):
        self.context = agent_context or AgentContext()
        self.context.conversation_start = datetime.now()
        self.conversation_history = []
        self.metrics = {
            "tool_calls": 0,
            "pii_detections": 0,
            "compliance_violations": 0,
            "escalations_flagged": 0
        }
        
        # Initialize with system prompt
        system_prompt = build_system_prompt(self.context)
        self.conversation_history.append({"role": "system", "content": system_prompt})
    
    def process_message(self, message: str, is_customer: bool = True) -> Dict[str, Any]:
        """
        Process a message from customer or agent
        Returns suggestions and analysis for the agent
        """
        start_time = time.time()
        
        # 1. PII Detection
        masked_message, had_pii = ComplianceGuardrails.mask_pii(message)
        if had_pii:
            self.metrics["pii_detections"] += 1
            print(f"\n⚠️  PII DETECTED AND MASKED")
        
        # 2. Add context label
        role_label = "CUSTOMER" if is_customer else "AGENT"
        contextualized_message = f"[{role_label}]: {masked_message}"
        
        # 3. Manage context window
        self.conversation_history.append({"role": "user", "content": contextualized_message})
        self.conversation_history = manage_context(self.conversation_history, max_turns=15)
        
        # 4. Call API
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.conversation_history,
                tools=TOOLS,
                tool_choice="auto",
            )
            
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls
            
            # Add assistant response
            self.conversation_history.append(response_message)
            
            # 5. Execute tools
            tool_results = []
            if tool_calls:
                self.metrics["tool_calls"] += len(tool_calls)
                print(f"\n🔧 Calling {len(tool_calls)} tool(s)...")
                
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    print(f"  → {function_name}({json.dumps(function_args)})")
                    
                    # Execute tool
                    function_to_call = AVAILABLE_TOOLS[function_name]
                    function_response = function_to_call(**function_args)
                    
                    # Check for escalations in sentiment analysis
                    if function_name == "analyze_sentiment" and "needs_escalation" in function_response:
                        result_json = json.loads(function_response)
                        if result_json.get("needs_escalation"):
                            self.metrics["escalations_flagged"] += 1
                    
                    tool_results.append({
                        "tool": function_name,
                        "args": function_args,
                        "result": function_response
                    })
                    
                    # Add to conversation
                    self.conversation_history.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": function_response
                    })
                
                # Get final response with tool results
                second_response = client.chat.completions.create(
                    model="gpt-5-nano",
                    messages=self.conversation_history,
                )
                
                final_message = second_response.choices[0].message
                self.conversation_history.append(final_message)
                assistant_suggestion = final_message.content
            
            else:
                assistant_suggestion = response_message.content
            
            # 6. Compliance check on assistant's suggestion
            violations = ComplianceGuardrails.check_compliance(assistant_suggestion)
            if violations:
                self.metrics["compliance_violations"] += len(violations)
            
            # 7. Build response
            processing_time = time.time() - start_time
            
            return {
                "suggestion": assistant_suggestion,
                "tool_results": tool_results,
                "pii_detected": had_pii,
                "compliance_violations": violations,
                "processing_time_ms": round(processing_time * 1000, 2),
                "metrics": self.metrics.copy()
            }
        
        except Exception as e:
            return {
                "error": str(e),
                "suggestion": "System error - please proceed manually",
                "processing_time_ms": round((time.time() - start_time) * 1000, 2)
            }


# ============================================================================
# INTERACTIVE DEMO
# ============================================================================

def run_demo():
    """Run interactive demo of agent assistant"""
    print("="  * 80)
    print("  CUSTOMER SERVICE AGENT ASSISTANT - Cresta AI Demo")
    print("=" * 80)
    print("\nThis assistant helps customer service agents in real-time.")
    print("\nCommands:")
    print("  - Type 'customer: <message>' for customer messages")
    print("  - Type 'agent: <message>' for agent responses")
    print("  - Type 'metrics' to see performance metrics")
    print("  - Type 'quit' to exit\n")
    print("=" * 80)
    
    assistant = CustomerServiceAssistant(
        AgentContext(agent_name="Sarah", agent_id="AGENT-001")
    )
    
    # Simulated conversation starter
    print("\n💬 Starting simulated customer conversation...")
    print("   (In production, this would be live conversation transcription)\n")
    
    while True:
        try:
            user_input = input("\n📝 Input: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n📊 Final Metrics:")
                for key, value in assistant.metrics.items():
                    print(f"  - {key}: {value}")
                print("\nGoodbye! 👋\n")
                break
            
            if user_input.lower() == 'metrics':
                print("\n📊 Current Metrics:")
                for key, value in assistant.metrics.items():
                    print(f"  - {key}: {value}")
                continue
            
            if not user_input:
                continue
            
            # Determine if customer or agent message
            is_customer = True
            message = user_input
            
            if user_input.lower().startswith('customer:'):
                message = user_input[9:].strip()
                is_customer = True
            elif user_input.lower().startswith('agent:'):
                message = user_input[6:].strip()
                is_customer = False
            
            # Process message
            print(f"\n{'─' * 80}")
            print(f"Processing {'CUSTOMER' if is_customer else 'AGENT'} message...")
            print(f"{'─' * 80}")
            
            result = assistant.process_message(message, is_customer=is_customer)
            
            # Display results
            print(f"\n⏱️  Processing Time: {result.get('processing_time_ms')}ms")
            
            if result.get('pii_detected'):
                print(f"🚨 PII DETECTED - Message has been masked in logs")
            
            if result.get('compliance_violations'):
                print(f"\n⚠️  COMPLIANCE VIOLATIONS:")
                for violation in result['compliance_violations']:
                    print(f"  - {violation}")
            
            if result.get('tool_results'):
                print(f"\n🔧 Tool Results:")
                for tool_result in result['tool_results']:
                    print(f"\n  Tool: {tool_result['tool']}")
                    print(f"  Args: {json.dumps(tool_result['args'])}")
                    result_preview = str(tool_result['result'])[:200]
                    print(f"  Result: {result_preview}...")
            
            print(f"\n💡 AGENT SUGGESTION:")
            print(f"{'─' * 80}")
            print(f"{result.get('suggestion', 'No suggestion')}")
            print(f"{'─' * 80}")
        
        except KeyboardInterrupt:
            print("\n\nInterrupted. Goodbye! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")


if __name__ == "__main__":
    run_demo()

"""
Example usage of the Airline Customer Support Agent
Demonstrates programmatic usage of the agent
"""

from customerServiceChatbot import AirlineCustomerSupportAgent

def example_usage():
    """Example of using the agent programmatically"""
    
    # Initialize agent
    agent = AirlineCustomerSupportAgent()
    
    # Example 1: Flight lookup
    print("=" * 80)
    print("Example 1: Flight Information Query")
    print("=" * 80)
    result = agent.process_customer_message("What's the status of flight AA123?")
    print(f"Response: {result['response']}\n")
    
    # Example 2: Booking lookup
    print("=" * 80)
    print("Example 2: Booking Information Query")
    print("=" * 80)
    result = agent.process_customer_message("I need information about my booking ABC123")
    print(f"Response: {result['response']}\n")
    
    # Example 3: Check-in request
    print("=" * 80)
    print("Example 3: Check-in Request")
    print("=" * 80)
    result = agent.process_customer_message("I want to check in for my flight, booking reference ABC123")
    print(f"Response: {result['response']}\n")
    
    # Example 4: Disruption handling
    print("=" * 80)
    print("Example 4: Flight Delay Inquiry")
    print("=" * 80)
    result = agent.process_customer_message("My flight UA789 is delayed. What are my options?")
    print(f"Response: {result['response']}\n")
    
    # Example 5: Personalized assistance
    print("=" * 80)
    print("Example 5: Personalized Service")
    print("=" * 80)
    result = agent.process_customer_message(
        "I'm a frequent flyer. Can you help me with my upcoming trip?",
        customer_id="CUST001"
    )
    print(f"Response: {result['response']}\n")
    
    # Example 6: Escalation scenario
    print("=" * 80)
    print("Example 6: Escalation Scenario")
    print("=" * 80)
    result = agent.process_customer_message(
        "This is absolutely unacceptable! I want to speak to a manager immediately!"
    )
    print(f"Response: {result['response']}\n")
    print(f"Escalation triggered: {result['escalation_triggered']}\n")
    
    # Print final metrics
    print("=" * 80)
    print("Session Metrics")
    print("=" * 80)
    for key, value in result['metrics'].items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    example_usage()

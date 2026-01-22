"""
Example usage of HR Support Agent
Demonstrates how to use the agent programmatically
"""

from hrSupportAgent import HRSupportAgent
import json

def example_basic_usage():
    """Basic usage example"""
    print("="*80)
    print("Example 1: Basic Usage")
    print("="*80)
    
    # Create agent instance
    agent = HRSupportAgent()
    
    # Process a message
    result = agent.process_employee_message(
        message="What's my vacation balance?",
        employee_id="EMP001"
    )
    
    print(f"\nResponse: {result['response']}")
    print(f"\nMetrics: {result['metrics']}")
    print(f"Latency: {result['latency_ms']}ms")

def example_conversation():
    """Example of a multi-turn conversation"""
    print("\n" + "="*80)
    print("Example 2: Multi-turn Conversation")
    print("="*80)
    
    agent = HRSupportAgent()
    employee_id = "EMP001"
    
    # First message
    print("\nEmployee: What's my vacation balance?")
    result1 = agent.process_employee_message(
        message="What's my vacation balance?",
        employee_id=employee_id
    )
    print(f"Agent: {result1['response']}")
    
    # Follow-up message
    print("\nEmployee: I want to request vacation from December 20th to December 25th")
    result2 = agent.process_employee_message(
        message="I want to request vacation from December 20th to December 25th",
        employee_id=employee_id
    )
    print(f"Agent: {result2['response']}")

def example_benefits_enrollment():
    """Example of benefits enrollment workflow"""
    print("\n" + "="*80)
    print("Example 3: Benefits Enrollment")
    print("="*80)
    
    agent = HRSupportAgent()
    employee_id = "EMP001"
    
    # Ask about benefits
    print("\nEmployee: What health insurance benefits are available?")
    result1 = agent.process_employee_message(
        message="What health insurance benefits are available?",
        employee_id=employee_id
    )
    print(f"Agent: {result1['response']}")
    
    # Enroll in a benefit (this would typically use benefit_id from previous response)
    print("\nEmployee: I want to enroll in the premium health plan")
    result2 = agent.process_employee_message(
        message="I want to enroll in the premium health plan",
        employee_id=employee_id
    )
    print(f"Agent: {result2['response']}")

def example_onboarding():
    """Example of onboarding workflow"""
    print("\n" + "="*80)
    print("Example 4: Onboarding")
    print("="*80)
    
    agent = HRSupportAgent()
    employee_id = "NEW_EMP001"
    
    print("\nEmployee: What do I need to complete for onboarding?")
    result = agent.process_employee_message(
        message="What do I need to complete for onboarding?",
        employee_id=employee_id
    )
    print(f"Agent: {result['response']}")

def example_compensation_query():
    """Example of compensation query"""
    print("\n" + "="*80)
    print("Example 5: Compensation Query")
    print("="*80)
    
    agent = HRSupportAgent()
    employee_id = "EMP001"
    
    print("\nEmployee: What's my current salary?")
    result = agent.process_employee_message(
        message="What's my current salary?",
        employee_id=employee_id
    )
    print(f"Agent: {result['response']}")

def example_sentiment_analysis():
    """Example showing sentiment analysis and escalation"""
    print("\n" + "="*80)
    print("Example 6: Sentiment Analysis & Escalation")
    print("="*80)
    
    agent = HRSupportAgent()
    employee_id = "EMP001"
    
    # Frustrated message
    print("\nEmployee: I'm really frustrated with the benefits enrollment process. This is unacceptable!")
    result = agent.process_employee_message(
        message="I'm really frustrated with the benefits enrollment process. This is unacceptable!",
        employee_id=employee_id
    )
    print(f"Agent: {result['response']}")
    print(f"\nEscalation Triggered: {result['escalation_triggered']}")
    
    if result['escalation_triggered']:
        print("⚠️  Human HR agent escalation was triggered due to negative sentiment")

def example_metrics():
    """Example showing how to access metrics"""
    print("\n" + "="*80)
    print("Example 7: Metrics")
    print("="*80)
    
    agent = HRSupportAgent()
    employee_id = "EMP001"
    
    # Process a few messages
    agent.process_employee_message("What's my vacation balance?", employee_id)
    agent.process_employee_message("I want to request time off", employee_id)
    agent.process_employee_message("What benefits are available?", employee_id)
    
    # Show metrics
    print("\nSession Metrics:")
    for key, value in agent.metrics.items():
        print(f"  {key}: {value}")

def run_all_examples():
    """Run all examples"""
    try:
        example_basic_usage()
        example_conversation()
        example_benefits_enrollment()
        example_onboarding()
        example_compensation_query()
        example_sentiment_analysis()
        example_metrics()
        
        print("\n" + "="*80)
        print("✓ All examples completed!")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n" + "="*80)
    print("HR Support Agent - Usage Examples")
    print("="*80)
    print("\nNote: These examples require valid API keys in .env file")
    print("See SETUP_ENV.md for setup instructions\n")
    
    run_all_examples()


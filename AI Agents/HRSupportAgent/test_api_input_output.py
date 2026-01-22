"""
Test and Inspect API Input/Output
Shows request payloads and response data for all API endpoints
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def print_request(method, endpoint, payload=None, headers=None):
    """Print formatted request information"""
    print("📤 REQUEST:")
    print(f"  Method: {method}")
    print(f"  URL: {BASE_URL}{endpoint}")
    if headers:
        print(f"  Headers: {json.dumps(headers, indent=2)}")
    if payload:
        print(f"  Payload:")
        print(json.dumps(payload, indent=2))
    print()

def print_response(response):
    """Print formatted response information"""
    print("📥 RESPONSE:")
    print(f"  Status Code: {response.status_code}")
    print(f"  Headers: {dict(response.headers)}")
    try:
        data = response.json()
        print(f"  Body:")
        print(json.dumps(data, indent=2, default=str))
    except:
        print(f"  Body (raw): {response.text}")
    print()

def test_health_check():
    """Test health check endpoint"""
    print_section("1. Health Check")
    
    endpoint = "/health"
    print_request("GET", endpoint)
    
    response = requests.get(f"{BASE_URL}{endpoint}")
    print_response(response)
    
    return response.status_code == 200

def test_chat_endpoint_basic():
    """Test basic chat endpoint"""
    print_section("2. Chat Endpoint - Basic Query")
    
    endpoint = "/v1/chat"
    payload = {
        "message": "Hello, what can you help me with?",
        "session_id": "test_session_1"
    }
    
    print_request("POST", endpoint, payload=payload)
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
    print_response(response)
    
    return response.status_code == 200

def test_chat_with_employee_id():
    """Test chat with employee ID"""
    print_section("3. Chat Endpoint - With Employee ID")
    
    endpoint = "/v1/chat"
    payload = {
        "message": "What's my employee profile?",
        "employee_id": "EMP001",
        "session_id": "test_session_2"
    }
    
    print_request("POST", endpoint, payload=payload)
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
    print_response(response)
    
    if response.status_code == 200:
        data = response.json()
        print("\n📊 Response Analysis:")
        print(f"  Response Text Length: {len(data.get('response', ''))}")
        print(f"  Latency: {data.get('latency_ms')}ms")
        print(f"  Tools Called: {len(data.get('tool_results', []))}")
        if data.get('tool_results'):
            print("  Tools Used:")
            for tool in data.get('tool_results', []):
                print(f"    - {tool.get('tool')}")
    
    return response.status_code == 200

def test_chat_time_off_query():
    """Test chat with time off query"""
    print_section("4. Chat Endpoint - Time Off Query")
    
    endpoint = "/v1/chat"
    payload = {
        "message": "What's my vacation balance?",
        "employee_id": "EMP001",
        "session_id": "test_session_3"
    }
    
    print_request("POST", endpoint, payload=payload)
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
    print_response(response)
    
    return response.status_code == 200

def test_chat_benefits_query():
    """Test chat with benefits query"""
    print_section("5. Chat Endpoint - Benefits Query")
    
    endpoint = "/v1/chat"
    payload = {
        "message": "What health insurance benefits are available?",
        "employee_id": "EMP001",
        "session_id": "test_session_4"
    }
    
    print_request("POST", endpoint, payload=payload)
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
    print_response(response)
    
    return response.status_code == 200

def test_metrics_endpoint():
    """Test metrics endpoint"""
    print_section("6. Metrics Endpoint")
    
    session_id = "test_session_2"
    endpoint = f"/v1/metrics/{session_id}"
    
    print_request("GET", endpoint)
    
    response = requests.get(f"{BASE_URL}{endpoint}")
    print_response(response)
    
    return response.status_code == 200

def test_session_reset():
    """Test session reset"""
    print_section("7. Session Reset")
    
    session_id = "test_session_2"
    endpoint = f"/v1/session/{session_id}/reset"
    
    print_request("POST", endpoint)
    
    response = requests.post(f"{BASE_URL}{endpoint}")
    print_response(response)
    
    return response.status_code == 200

def test_conversation_flow():
    """Test a multi-turn conversation"""
    print_section("8. Multi-Turn Conversation Flow")
    
    endpoint = "/v1/chat"
    session_id = "conversation_test"
    employee_id = "EMP001"
    
    messages = [
        "What's my vacation balance?",
        "I want to request vacation from December 20th to December 25th",
        "What benefits are available?"
    ]
    
    for i, message in enumerate(messages, 1):
        print(f"\n--- Turn {i} ---")
        payload = {
            "message": message,
            "employee_id": employee_id,
            "session_id": session_id
        }
        
        print_request("POST", endpoint, payload=payload)
        
        response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
        print_response(response)
        
        if response.status_code != 200:
            print(f"❌ Error on turn {i}")
            break

def test_error_cases():
    """Test error cases"""
    print_section("9. Error Cases")
    
    endpoint = "/v1/chat"
    
    # Test 1: Empty message
    print("\n--- Test: Empty Message ---")
    payload = {"message": "", "session_id": "error_test"}
    print_request("POST", endpoint, payload=payload)
    response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
    print_response(response)
    
    # Test 2: Missing message
    print("\n--- Test: Missing Message ---")
    payload = {"session_id": "error_test"}
    print_request("POST", endpoint, payload=payload)
    try:
        response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
        print_response(response)
    except Exception as e:
        print(f"  Error: {e}")
    
    # Test 3: Invalid session
    print("\n--- Test: Invalid Session Metrics ---")
    endpoint_metrics = "/v1/metrics/invalid_session_12345"
    print_request("GET", endpoint_metrics)
    response = requests.get(f"{BASE_URL}{endpoint_metrics}")
    print_response(response)

def test_detailed_tool_output():
    """Test with detailed tool output inspection"""
    print_section("10. Detailed Tool Output Inspection")
    
    endpoint = "/v1/chat"
    payload = {
        "message": "What's my employee profile? Show me all the details.",
        "employee_id": "EMP001",
        "session_id": "detailed_test"
    }
    
    print_request("POST", endpoint, payload=payload)
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        print_response(response)
        
        print("\n🔍 Detailed Analysis:")
        print(f"  Response Length: {len(data.get('response', ''))} characters")
        print(f"  Latency: {data.get('latency_ms')}ms")
        print(f"  PII Detected: {data.get('had_pii', False)}")
        print(f"  Escalation Triggered: {data.get('escalation_triggered', False)}")
        
        if data.get('tool_results'):
            print(f"\n  Tools Executed ({len(data['tool_results'])}):")
            for i, tool_result in enumerate(data['tool_results'], 1):
                print(f"\n    Tool {i}: {tool_result.get('tool')}")
                if tool_result.get('error'):
                    print(f"      ❌ Error: {tool_result.get('result')[:200]}")
                else:
                    result_data = tool_result.get('result', '')
                    if len(result_data) > 200:
                        print(f"      ✓ Result (truncated): {result_data[:200]}...")
                    else:
                        print(f"      ✓ Result: {result_data}")
        
        if data.get('metrics'):
            print(f"\n  Session Metrics:")
            for key, value in data['metrics'].items():
                print(f"    {key}: {value}")
    else:
        print_response(response)

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*80)
    print("  HR Support API - Input/Output Inspection")
    print("="*80)
    print(f"\nTesting API at: {BASE_URL}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    
    results = []
    
    try:
        results.append(("Health Check", test_health_check()))
        results.append(("Basic Chat", test_chat_endpoint_basic()))
        results.append(("Chat with Employee ID", test_chat_with_employee_id()))
        results.append(("Time Off Query", test_chat_time_off_query()))
        results.append(("Benefits Query", test_chat_benefits_query()))
        results.append(("Metrics", test_metrics_endpoint()))
        results.append(("Session Reset", test_session_reset()))
        test_conversation_flow()
        test_error_cases()
        test_detailed_tool_output()
        
        print_section("Test Summary")
        print("Results:")
        for test_name, passed in results:
            status = "✓ PASS" if passed else "❌ FAIL"
            print(f"  {status}: {test_name}")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print(f"Make sure the API is running at {BASE_URL}")
        print("Start it with: python api.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Allow running specific tests
        test_name = sys.argv[1].lower()
        if test_name == "health":
            test_health_check()
        elif test_name == "chat":
            test_chat_endpoint_basic()
        elif test_name == "employee":
            test_chat_with_employee_id()
        elif test_name == "conversation":
            test_conversation_flow()
        elif test_name == "detailed":
            test_detailed_tool_output()
        else:
            print(f"Unknown test: {test_name}")
            print("Available tests: health, chat, employee, conversation, detailed")
    else:
        run_all_tests()


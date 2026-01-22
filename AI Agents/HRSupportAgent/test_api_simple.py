"""
Simple test script for HR Support API
Tests basic functionality of the API endpoints
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("✓ Health check passed")
    return data

def test_chat_endpoint():
    """Test chat endpoint"""
    print("\nTesting chat endpoint...")
    
    # Test 1: Simple question
    payload = {
        "message": "What's my vacation balance?",
        "employee_id": "EMP001",
        "session_id": "test_session_1"
    }
    
    response = requests.post(f"{BASE_URL}/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    print(f"✓ Chat endpoint passed - Response: {data['response'][:100]}...")
    
    # Test 2: Follow-up question
    payload2 = {
        "message": "How do I request time off?",
        "employee_id": "EMP001",
        "session_id": "test_session_1"  # Same session for context
    }
    
    response2 = requests.post(f"{BASE_URL}/v1/chat", json=payload2)
    assert response2.status_code == 200
    data2 = response2.json()
    print(f"✓ Follow-up question passed - Response: {data2['response'][:100]}...")
    
    return data

def test_metrics_endpoint():
    """Test metrics endpoint"""
    print("\nTesting metrics endpoint...")
    
    session_id = "test_session_1"
    response = requests.get(f"{BASE_URL}/v1/metrics/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert "metrics" in data
    assert "session_id" in data
    print(f"✓ Metrics endpoint passed - Messages processed: {data['metrics'].get('messages_processed', 0)}")
    return data

def test_session_reset():
    """Test session reset"""
    print("\nTesting session reset...")
    
    session_id = "test_session_1"
    response = requests.post(f"{BASE_URL}/v1/session/{session_id}/reset")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Session reset successfully"
    print("✓ Session reset passed")
    return data

def test_time_off_request():
    """Test time off request workflow"""
    print("\nTesting time off request workflow...")
    
    payload = {
        "message": "I want to request vacation from 2025-12-20 to 2025-12-25",
        "employee_id": "EMP001",
        "session_id": "test_session_2"
    }
    
    response = requests.post(f"{BASE_URL}/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    print(f"✓ Time off request test passed - Response: {data['response'][:100]}...")
    return data

def test_benefits_query():
    """Test benefits query"""
    print("\nTesting benefits query...")
    
    payload = {
        "message": "What health insurance benefits are available?",
        "employee_id": "EMP001",
        "session_id": "test_session_3"
    }
    
    response = requests.post(f"{BASE_URL}/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    print(f"✓ Benefits query test passed - Response: {data['response'][:100]}...")
    return data

def run_all_tests():
    """Run all tests"""
    print("="*80)
    print("HR Support API - Test Suite")
    print("="*80)
    
    try:
        test_health_check()
        test_chat_endpoint()
        test_metrics_endpoint()
        test_session_reset()
        test_time_off_request()
        test_benefits_query()
        
        print("\n" + "="*80)
        print("✓ All tests passed!")
        print("="*80)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("Make sure the API is running: python api.py")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    run_all_tests()


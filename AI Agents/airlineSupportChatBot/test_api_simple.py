#!/usr/bin/env python3
"""
Simple test script for the deployed API
Run this after deploying the API to test it
"""

import requests
import json
import sys

API_URL = "http://localhost:8000"

def print_separator():
    print("\n" + "="*80 + "\n")

def test_health():
    """Test health endpoint"""
    print("1. Testing Health Endpoint...")
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed!")
            print(json.dumps(response.json(), indent=2))
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Connection refused! Is the API running?")
        print("   Make sure Docker container is running:")
        print("   docker-compose up -d")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_chat(message, session_id="test_session"):
    """Test chat endpoint"""
    print(f"\n2. Testing Chat: '{message}'")
    try:
        response = requests.post(
            f"{API_URL}/v1/chat",
            headers={"Content-Type": "application/json"},
            json={
                "message": message,
                "session_id": session_id
            },
            timeout=30  # Chat might take longer
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Chat response received!")
            print("\nResponse:")
            print(json.dumps(result, indent=2))
            return True
        else:
            print(f"❌ Chat failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("="*80)
    print("API Testing Script - Airline Support ChatBot")
    print("="*80)
    
    # Test 1: Health check
    print_separator()
    if not test_health():
        print("\n❌ Health check failed! Cannot proceed with chat tests.")
        print("\nTroubleshooting:")
        print("1. Check if Docker container is running: docker ps")
        print("2. Check logs: docker-compose logs")
        print("3. Make sure API is running on port 8000")
        sys.exit(1)
    
    # Test 2: Simple chat
    print_separator()
    test_chat("Hello, I need help", "test1")
    
    # Test 3: Flight search
    print_separator()
    test_chat("I want to search for flights from JFK to LAX on December 15th", "test2")
    
    # Test 4: Booking conversation
    print_separator()
    print("3. Testing Booking Conversation (with context)...")
    test_chat("I want to book a flight", "booking_test")
    print("\n4. Follow-up message...")
    test_chat("From New York to Los Angeles", "booking_test")
    print("\n5. Another follow-up...")
    test_chat("On December 15th", "booking_test")
    
    # Summary
    print_separator()
    print("✅ All tests completed!")
    print("\nNext steps:")
    print("1. Try interactive API docs: http://localhost:8000/docs")
    print("2. Check logs: docker-compose logs -f")
    print("3. Test with cURL: see TEST_API.md for examples")
    print_separator()

if __name__ == "__main__":
    main()


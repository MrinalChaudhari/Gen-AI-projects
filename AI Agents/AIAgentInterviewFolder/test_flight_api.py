#!/usr/bin/env python3
"""
Test script for Flight Booking API
Tests all three endpoints with sample data and prints detailed input/output
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

# Configuration
FLIGHT_API_KEY = os.getenv("FLIGHT_API_KEY", "")
API_BASE_URL = "https://fde-interview-flight-booking.voice-staging.cresta.ai"

def print_separator():
    """Print a visual separator"""
    print("\n" + "="*80 + "\n")

def test_save_passenger_information():
    """Test the save_passenger_information endpoint"""
    print_separator()
    print("TEST 1: save_passenger_information")
    print_separator()
    
    url = f"{API_BASE_URL}/api/save_passenger_information"
    
    headers = {
        "X-API-Key": FLIGHT_API_KEY,
        "Content-Type": "application/json"
    }
    
    # Test data - try different phone number formats
    # The API says "Expected 10-15 digits" - testing without "+" sign
    test_cases = [
        {
            "name": "Test Case 1: Phone number WITHOUT plus sign (11 digits)",
            "data": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "15859572782",  # Without + sign, 11 digits
                "date_of_birth": "1990-05-15"
            }
        },
        {
            "name": "Test Case 2: Standard US phone WITHOUT plus sign (11 digits)",
            "data": {
                "first_name": "Jane",
                "last_name": "Smith",
                "email": "jane.smith@example.com",
                "phone": "15551234567",  # Without + sign, 11 digits
                "date_of_birth": "1985-03-20"
            }
        },
        {
            "name": "Test Case 3: US phone number 10 digits (without country code)",
            "data": {
                "first_name": "Bob",
                "last_name": "Johnson",
                "email": "bob.johnson@example.com",
                "phone": "5859572782",  # 10 digits, no country code
                "date_of_birth": "1992-11-30"
            }
        },
        {
            "name": "Test Case 4: With plus sign (original format from docs)",
            "data": {
                "first_name": "Alice",
                "last_name": "Williams",
                "email": "alice.williams@example.com",
                "phone": "+15551234567",  # With + sign as per original docs
                "date_of_birth": "1988-07-10"
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{test_case['name']}")
        print(f"Request URL: {url}")
        print(f"Request Headers: {json.dumps(headers, indent=2)}")
        print(f"Request Body: {json.dumps(test_case['data'], indent=2)}")
        
        try:
            response = requests.post(url, headers=headers, json=test_case['data'], timeout=30)
            
            print(f"\nResponse Status Code: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            
            try:
                response_json = response.json()
                print(f"Response Body (JSON):")
                print(json.dumps(response_json, indent=2))
                
                if response.status_code in [200, 201] and response_json.get("success"):
                    print(f"\n✅ SUCCESS! passenger_id: {response_json.get('passenger_id')}")
                    return response_json.get('passenger_id')  # Return for use in next tests
                else:
                    print(f"\n❌ FAILED: {response_json.get('error', response_json.get('message', 'Unknown error'))}")
                    
            except json.JSONDecodeError:
                print(f"Response Body (Raw): {response.text}")
                print(f"\n❌ FAILED: Invalid JSON response")
                
        except requests.exceptions.RequestException as e:
            print(f"\n❌ NETWORK ERROR: {str(e)}")
        except Exception as e:
            print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
        
        print_separator()
    
    return None

def test_search_flight(origin="JFK", destination="LAX", departure_date="2025-11-15", passengers=1):
    """Test the search_flight endpoint"""
    print_separator()
    print("TEST 2: search_flight")
    print_separator()
    
    url = f"{API_BASE_URL}/api/search_flight"
    
    headers = {
        "X-API-Key": FLIGHT_API_KEY,
        "Content-Type": "application/json"
    }
    
    request_data = {
        "origin": origin,
        "destination": destination,
        "departure_date": departure_date,
        "passengers": passengers
    }
    
    print(f"Request URL: {url}")
    print(f"Request Headers: {json.dumps(headers, indent=2)}")
    print(f"Request Body: {json.dumps(request_data, indent=2)}")
    
    try:
        response = requests.post(url, headers=headers, json=request_data, timeout=30)
        
        print(f"\nResponse Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            response_json = response.json()
            print(f"Response Body (JSON):")
            print(json.dumps(response_json, indent=2))
            
            if response.status_code in [200, 201] and response_json.get("success"):
                flights = response_json.get("flights", [])
                if flights:
                    print(f"\n✅ SUCCESS! Found {len(flights)} flight(s)")
                    print(f"First flight_id: {flights[0].get('flight_id')}")
                    return flights[0].get('flight_id')  # Return first flight_id for booking
                else:
                    print(f"\n⚠️  SUCCESS but no flights found")
            else:
                print(f"\n❌ FAILED: {response_json.get('error', response_json.get('message', 'Unknown error'))}")
                
        except json.JSONDecodeError:
            print(f"Response Body (Raw): {response.text}")
            print(f"\n❌ FAILED: Invalid JSON response")
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ NETWORK ERROR: {str(e)}")
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
    
    print_separator()
    return None

def test_book_flight(passenger_id, flight_id, seat_preference="window"):
    """Test the book_flight endpoint"""
    print_separator()
    print("TEST 3: book_flight")
    print_separator()
    
    if not passenger_id or not flight_id:
        print("❌ SKIPPED: Missing passenger_id or flight_id from previous tests")
        return None
    
    url = f"{API_BASE_URL}/api/book_flight"
    
    headers = {
        "X-API-Key": FLIGHT_API_KEY,
        "Content-Type": "application/json"
    }
    
    request_data = {
        "passenger_id": passenger_id,
        "flight_id": flight_id,
        "seat_preference": seat_preference
    }
    
    print(f"Request URL: {url}")
    print(f"Request Headers: {json.dumps(headers, indent=2)}")
    print(f"Request Body: {json.dumps(request_data, indent=2)}")
    
    try:
        response = requests.post(url, headers=headers, json=request_data, timeout=30)
        
        print(f"\nResponse Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            response_json = response.json()
            print(f"Response Body (JSON):")
            print(json.dumps(response_json, indent=2))
            
            if response.status_code in [200, 201] and response_json.get("success"):
                confirmation_code = response_json.get("confirmation_code")
                print(f"\n✅ SUCCESS! confirmation_code: {confirmation_code}")
                return confirmation_code
            else:
                print(f"\n❌ FAILED: {response_json.get('error', response_json.get('message', 'Unknown error'))}")
                
        except json.JSONDecodeError:
            print(f"Response Body (Raw): {response.text}")
            print(f"\n❌ FAILED: Invalid JSON response")
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ NETWORK ERROR: {str(e)}")
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
    
    print_separator()
    return None

def main():
    """Run all tests sequentially"""
    print("="*80)
    print("FLIGHT BOOKING API TEST SUITE")
    print("="*80)
    
    # Check API key
    if not FLIGHT_API_KEY:
        print("\n❌ ERROR: FLIGHT_API_KEY not found in environment variables!")
        print("Please set FLIGHT_API_KEY in your .env file or environment.")
        return
    
    print(f"\nAPI Base URL: {API_BASE_URL}")
    print(f"API Key: {FLIGHT_API_KEY[:10]}..." if len(FLIGHT_API_KEY) > 10 else "API Key: [NOT SET]")
    
    # Test 1: Save passenger information
    passenger_id = test_save_passenger_information()
    
    if passenger_id:
        # Test 2: Search flights
        flight_id = test_search_flight()
        
        if flight_id:
            # Test 3: Book flight
            confirmation_code = test_book_flight(passenger_id, flight_id)
            
            if confirmation_code:
                print_separator()
                print("🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
                print(f"   Passenger ID: {passenger_id}")
                print(f"   Flight ID: {flight_id}")
                print(f"   Confirmation Code: {confirmation_code}")
                print_separator()
    else:
        print("\n⚠️  Cannot proceed to flight search and booking tests")
        print("   Please fix the save_passenger_information endpoint first")

if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
Test script for Flight API integration
Tests the three main Flight API endpoints with actual API calls
"""

import os
import json
from dotenv import load_dotenv

load_dotenv()

# Import from airlineCustomerService
from airlineCustomerService import (
    save_passenger_information,
    search_flight_api,
    book_flight_api,
    FLIGHT_API_KEY,
    FLIGHT_API_BASE_URL
)

def print_separator():
    print("\n" + "="*80 + "\n")

def test_save_passenger():
    """Test save_passenger_information endpoint"""
    print_separator()
    print("TEST 1: save_passenger_information")
    print_separator()
    
    if not FLIGHT_API_KEY:
        print("❌ ERROR: FLIGHT_API_KEY not set in .env file")
        return None
    
    if not FLIGHT_API_BASE_URL:
        print("❌ ERROR: FLIGHT_API_BASE_URL not set in .env file")
        return None
    
    print(f"Base URL: {FLIGHT_API_BASE_URL}")
    print(f"API Key: {FLIGHT_API_KEY[:10]}...\n")
    
    # Test data
    test_data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "phone": "15859572782",  # Without + sign
        "date_of_birth": "1990-05-15"
    }
    
    print("Request Data:")
    print(json.dumps(test_data, indent=2))
    print("\nCalling API...")
    
    try:
        result_str = save_passenger_information(**test_data)
        result = json.loads(result_str)
        
        print("\nResponse:")
        print(json.dumps(result, indent=2))
        
        if result.get("success") and result.get("passenger_id"):
            print(f"\n✅ SUCCESS! passenger_id: {result.get('passenger_id')}")
            return result.get("passenger_id")
        else:
            print(f"\n❌ FAILED: {result.get('error', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_search_flight():
    """Test search_flight endpoint"""
    print_separator()
    print("TEST 2: search_flight")
    print_separator()
    
    test_data = {
        "origin": "JFK",
        "destination": "LAX",
        "departure_date": "2025-12-15",
        "passengers": 1
    }
    
    print("Request Data:")
    print(json.dumps(test_data, indent=2))
    print("\nCalling API...")
    
    try:
        result_str = search_flight_api(**test_data)
        result = json.loads(result_str)
        
        print("\nResponse:")
        print(json.dumps(result, indent=2))
        
        if result.get("success") and result.get("flights"):
            flights = result.get("flights", [])
            if flights:
                print(f"\n✅ SUCCESS! Found {len(flights)} flight(s)")
                print(f"First flight_id: {flights[0].get('flight_id')}")
                return flights[0].get("flight_id")
            else:
                print("\n⚠️  No flights found")
                return None
        else:
            print(f"\n❌ FAILED: {result.get('error', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_book_flight(passenger_id, flight_id):
    """Test book_flight endpoint"""
    print_separator()
    print("TEST 3: book_flight")
    print_separator()
    
    if not passenger_id or not flight_id:
        print("❌ SKIPPED: Missing passenger_id or flight_id from previous tests")
        return None
    
    test_data = {
        "passenger_id": passenger_id,
        "flight_id": flight_id,
        "seat_preference": "window"
    }
    
    print("Request Data:")
    print(json.dumps(test_data, indent=2))
    print("\nCalling API...")
    
    try:
        result_str = book_flight_api(**test_data)
        result = json.loads(result_str)
        
        print("\nResponse:")
        print(json.dumps(result, indent=2))
        
        if result.get("success") and result.get("confirmation_code"):
            print(f"\n✅ SUCCESS! confirmation_code: {result.get('confirmation_code')}")
            return result.get("confirmation_code")
        else:
            print(f"\n❌ FAILED: {result.get('error', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Run all tests"""
    print("="*80)
    print("FLIGHT API INTEGRATION TEST")
    print("="*80)
    
    # Check configuration
    if not FLIGHT_API_KEY:
        print("\n❌ ERROR: FLIGHT_API_KEY not set in .env file")
        print("Please set FLIGHT_API_KEY in your .env file")
        return
    
    if not FLIGHT_API_BASE_URL:
        print("\n❌ ERROR: FLIGHT_API_BASE_URL not set in .env file")
        print("Please set FLIGHT_API_BASE_URL in your .env file")
        return
    
    print(f"\nConfiguration:")
    print(f"  Base URL: {FLIGHT_API_BASE_URL}")
    print(f"  API Key: {FLIGHT_API_KEY[:10]}...")
    
    # Test 1: Save passenger
    passenger_id = test_save_passenger()
    
    # Test 2: Search flights
    flight_id = test_search_flight()
    
    # Test 3: Book flight (if we have both IDs)
    if passenger_id and flight_id:
        confirmation_code = test_book_flight(passenger_id, flight_id)
        
        if confirmation_code:
            print_separator()
            print("🎉 ALL TESTS PASSED!")
            print(f"   Passenger ID: {passenger_id}")
            print(f"   Flight ID: {flight_id}")
            print(f"   Confirmation Code: {confirmation_code}")
            print_separator()
    else:
        print_separator()
        print("⚠️  Some tests failed - cannot complete full booking flow")
        print_separator()

if __name__ == "__main__":
    main()


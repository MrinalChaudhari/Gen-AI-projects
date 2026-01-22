"""
Inspect API Calls - Shows detailed request/response for Unified.to API calls
This script demonstrates what's being sent to and received from Unified.to API
"""

import os
import json
import requests
from dotenv import load_dotenv
from hrSupportAgent import (
    get_employee, list_employees, search_employee_by_name,
    get_time_off_balance, get_benefits, get_compensation
)

load_dotenv()

UNIFIED_API_KEY = os.getenv("UNIFIED_API_KEY", "")
UNIFIED_WORKSPACE_ID = os.getenv("UNIFIED_WORKSPACE_ID", "")
UNIFIED_API_BASE_URL = os.getenv("UNIFIED_API_BASE_URL", "https://api.unified.to")

def print_api_call(title, url, method="GET", headers=None, params=None, payload=None, response=None):
    """Print formatted API call information"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)
    
    print("\n📤 REQUEST:")
    print(f"  Method: {method}")
    print(f"  URL: {url}")
    
    if headers:
        # Mask API key in headers
        safe_headers = headers.copy()
        if "Authorization" in safe_headers:
            safe_headers["Authorization"] = "Bearer [REDACTED]"
        print(f"  Headers: {json.dumps(safe_headers, indent=2)}")
    
    if params:
        print(f"  Query Parameters: {json.dumps(params, indent=2)}")
    
    if payload:
        print(f"  Payload: {json.dumps(payload, indent=2)}")
    
    if response:
        print("\n📥 RESPONSE:")
        print(f"  Status Code: {response.status_code}")
        try:
            data = response.json()
            print(f"  Response Body:")
            print(json.dumps(data, indent=2, default=str))
        except:
            print(f"  Response Text: {response.text[:500]}")
    print()

def inspect_list_employees():
    """Inspect list_employees API call"""
    print_api_call(
        "List Employees API Call",
        f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees",
        method="GET",
        headers={
            "Authorization": f"Bearer {UNIFIED_API_KEY}",
            "Content-Type": "application/json"
        },
        params={"limit": 10}
    )
    
    # Make actual call
    result = list_employees(limit=10)
    data = json.loads(result)
    
    print("📊 Parsed Result:")
    if data.get("success"):
        print(f"  Success: {data.get('success')}")
        print(f"  Count: {data.get('count')}")
        if data.get("employees"):
            print(f"  Sample Employee (first one):")
            print(json.dumps(data["employees"][0] if data["employees"] else {}, indent=2))
    else:
        print(f"  Error: {data.get('error')}")
        print(f"  Message: {data.get('message')}")

def inspect_get_employee(employee_id=None):
    """Inspect get_employee API call"""
    # Get a real employee ID if not provided
    if not employee_id:
        print("\n⚠️  No employee ID provided. Getting first available employee...")
        list_result = list_employees(limit=1)
        list_data = json.loads(list_result)
        if list_data.get("success") and list_data.get("employees"):
            employee_id = list_data["employees"][0].get("id")
            print(f"✓ Using employee ID: {employee_id}")
        else:
            print("❌ Could not get employee ID. Please provide one manually.")
            return
    
    url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees/{employee_id}"
    headers = {
        "Authorization": f"Bearer {UNIFIED_API_KEY}",
        "Content-Type": "application/json"
    }
    
    print_api_call(
        "Get Employee by ID API Call",
        url,
        method="GET",
        headers=headers
    )
    
    # Make actual call
    result = get_employee(employee_id=employee_id)
    data = json.loads(result)
    
    print("📊 Parsed Result:")
    if data.get("success"):
        print(f"  Success: {data.get('success')}")
        print(f"  Employee Data:")
        print(json.dumps(data.get("employee", {}), indent=2, default=str))
    else:
        print(f"  Error: {data.get('error')}")
        print(f"  Message: {data.get('message')}")

def inspect_search_by_name():
    """Inspect search_employee_by_name API call"""
    name = ""
    
    url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees"
    headers = {
        "Authorization": f"Bearer {UNIFIED_API_KEY}",
        "Content-Type": "application/json"
    }
    params = {"name": name, "limit": 10}
    
    print_api_call(
        "Search Employee by Name API Call",
        url,
        method="GET",
        headers=headers,
        params=params
    )
    
    # Make actual call
    result = search_employee_by_name(name, limit=10)
    data = json.loads(result)
    
    print("📊 Parsed Result:")
    if data.get("success"):
        print(f"  Success: {data.get('success')}")
        print(f"  Count: {data.get('count')}")
        if data.get("employees"):
            print(f"  Employees Found:")
            for emp in data["employees"][:3]:  # Show first 3
                print(f"    - {emp.get('name')} (ID: {emp.get('id')}, Email: {emp.get('email')})")
    else:
        print(f"  Error: {data.get('error')}")
        print(f"  Message: {data.get('message')}")

def inspect_time_off_balance(employee_id=None):
    """Inspect get_time_off_balance API call"""
    # Get a real employee ID if not provided
    if not employee_id:
        print("\n⚠️  No employee ID provided. Getting first available employee...")
        list_result = list_employees(limit=1)
        list_data = json.loads(list_result)
        if list_data.get("success") and list_data.get("employees"):
            employee_id = list_data["employees"][0].get("id")
            print(f"✓ Using employee ID: {employee_id}")
        else:
            print("❌ Could not get employee ID. Please provide one manually.")
            return
    
    url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/time-off-balances"
    headers = {
        "Authorization": f"Bearer {UNIFIED_API_KEY}",
        "Content-Type": "application/json"
    }
    params = {"employee_id": employee_id}
    
    print_api_call(
        "Get Time Off Balance API Call",
        url,
        method="GET",
        headers=headers,
        params=params
    )
    
    # Make actual call
    result = get_time_off_balance(employee_id)
    data = json.loads(result)
    
    print("📊 Parsed Result:")
    if data.get("success"):
        print(f"  Success: {data.get('success')}")
        print(f"  Balances: {json.dumps(data.get('balances', []), indent=2, default=str)}")
    else:
        print(f"  Error: {data.get('error')}")
        print(f"  Message: {data.get('message')}")

def inspect_get_benefits(employee_id=None):
    """Inspect get_benefits API call"""
    # Get a real employee ID if not provided
    if not employee_id:
        print("\n⚠️  No employee ID provided. Getting first available employee...")
        list_result = list_employees(limit=1)
        list_data = json.loads(list_result)
        if list_data.get("success") and list_data.get("employees"):
            employee_id = list_data["employees"][0].get("id")
            print(f"✓ Using employee ID: {employee_id}")
        else:
            print("❌ Could not get employee ID. Please provide one manually.")
            return
    
    url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/benefits"
    headers = {
        "Authorization": f"Bearer {UNIFIED_API_KEY}",
        "Content-Type": "application/json"
    }
    params = {"employee_id": employee_id}
    
    print_api_call(
        "Get Benefits API Call",
        url,
        method="GET",
        headers=headers,
        params=params
    )
    
    # Make actual call
    result = get_benefits(employee_id=employee_id)
    data = json.loads(result)
    
    print("📊 Parsed Result:")
    if data.get("success"):
        print(f"  Success: {data.get('success')}")
        print(f"  Benefits Count: {data.get('count', len(data.get('benefits', [])))}")
        if data.get("benefits"):
            print(f"  Sample Benefit (first one):")
            print(json.dumps(data["benefits"][0] if data["benefits"] else {}, indent=2, default=str))
    else:
        print(f"  Error: {data.get('error')}")
        print(f"  Message: {data.get('message')}")

def inspect_get_compensation(employee_id=None):
    """Inspect get_compensation API call"""
    # Get a real employee ID if not provided
    if not employee_id:
        print("\n⚠️  No employee ID provided. Getting first available employee...")
        list_result = list_employees(limit=1)
        list_data = json.loads(list_result)
        if list_data.get("success") and list_data.get("employees"):
            employee_id = list_data["employees"][0].get("id")
            print(f"✓ Using employee ID: {employee_id}")
        else:
            print("❌ Could not get employee ID. Please provide one manually.")
            return
    
    url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees/{employee_id}"
    headers = {
        "Authorization": f"Bearer {UNIFIED_API_KEY}",
        "Content-Type": "application/json"
    }
    
    print_api_call(
        "Get Compensation API Call",
        url,
        method="GET",
        headers=headers
    )
    
    # Make actual call
    result = get_compensation(employee_id)
    data = json.loads(result)
    
    print("📊 Parsed Result:")
    if data.get("success"):
        print(f"  Success: {data.get('success')}")
        print(f"  Compensation Data:")
        print(json.dumps(data.get("compensation", {}), indent=2, default=str))
    else:
        print(f"  Error: {data.get('error')}")
        print(f"  Message: {data.get('message')}")

def show_api_configuration():
    """Show API configuration"""
    print("\n" + "="*80)
    print("  API Configuration")
    print("="*80)
    print(f"\n  Base URL: {UNIFIED_API_BASE_URL}")
    print(f"  Workspace ID: {UNIFIED_WORKSPACE_ID}")
    print(f"  API Key: {'✓ Set' if UNIFIED_API_KEY else '❌ Not Set'}")
    print(f"  API Key (first 10 chars): {UNIFIED_API_KEY[:10]}..." if UNIFIED_API_KEY else "  API Key: Not set")
    print()

if __name__ == "__main__":
    print("\n" + "="*80)
    print("  Unified.to API Call Inspector")
    print("="*80)
    print("\nThis script shows the actual API calls being made to Unified.to")
    print("and the responses received.\n")
    
    show_api_configuration()
    
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        print("❌ Error: UNIFIED_API_KEY and UNIFIED_WORKSPACE_ID must be set in .env")
        print("See SETUP_ENV.md for instructions")
    else:
        try:
            # First, get a real employee ID to use for testing
            print("\n" + "="*80)
            print("  Step 1: Getting Real Employee ID")
            print("="*80)
            list_result = list_employees(limit=5)
            list_data = json.loads(list_result)
            
            real_employee_id = None
            if list_data.get("success") and list_data.get("employees"):
                real_employee_id = list_data["employees"][0].get("id")
                print(f"\n✓ Found employee ID: {real_employee_id}")
                print(f"  Employee: {list_data['employees'][0].get('name')}")
                print(f"  Email: {list_data['employees'][0].get('email')}")
                print("\n  Available employees:")
                for emp in list_data["employees"]:
                    print(f"    - {emp.get('name')} (ID: {emp.get('id')}, Email: {emp.get('email')})")
            else:
                print("\n⚠️  Could not get employee IDs. Some tests will be skipped.")
                print(f"  Error: {list_data.get('error', 'Unknown error')}")
            
            # Now run all inspections
            print("\n" + "="*80)
            print("  Step 2: Running API Inspections")
            print("="*80)
            
            inspect_list_employees()
            inspect_search_by_name()
            
            # Only run employee-specific tests if we have a real employee ID
            if real_employee_id:
                print("\n" + "="*80)
                print("  Step 3: Employee-Specific API Calls")
                print("="*80)
                print(f"Using employee ID: {real_employee_id}\n")
                
                inspect_get_employee(employee_id=real_employee_id)
                inspect_time_off_balance(employee_id=real_employee_id)
                inspect_get_benefits(employee_id=real_employee_id)
                inspect_get_compensation(employee_id=real_employee_id)
            else:
                print("\n" + "="*80)
                print("  Step 3: Employee-Specific API Calls (Skipped)")
                print("="*80)
                print("\n⚠️  Skipping employee-specific tests because no employee ID was found.")
                print("   Make sure your Unified.to workspace has employees configured.")
            
            print("\n" + "="*80)
            print("  Inspection Complete")
            print("="*80)
            print("\n✓ All available API inspections completed!")
            if not real_employee_id:
                print("\nNote: To test employee-specific functions, make sure:")
                print("  1. Your Unified.to workspace has employees")
                print("  2. Your API key has proper permissions")
                print("  3. The connection to your HRIS is active")
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()


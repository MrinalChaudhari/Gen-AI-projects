"""
Example: How to Find Employee ID or Email using Unified.to API

This script demonstrates different ways to find employee IDs or emails
when using the Unified.to HRIS API integration.
"""

import os
import json
from dotenv import load_dotenv
from hrSupportAgent import list_employees, search_employee_by_name, search_employee_by_email, get_employee

# Load environment variables
load_dotenv()

def example_list_all_employees():
    """Example 1: List all employees to see their IDs and emails"""
    print("="*80)
    print("Example 1: List All Employees")
    print("="*80)
    
    result = list_employees(limit=10)
    data = json.loads(result)
    
    if data.get("success"):
        print(f"\nFound {data['count']} employees:\n")
        for emp in data["employees"]:
            print(f"  ID: {emp.get('id')}")
            print(f"  Name: {emp.get('name')}")
            print(f"  Email: {emp.get('email')}")
            print(f"  Status: {emp.get('status')}")
            print("-" * 40)
    else:
        print(f"Error: {data.get('error')}")
        print(f"Message: {data.get('message')}")

def example_search_by_name():
    """Example 2: Search for an employee by name"""
    print("\n" + "="*80)
    print("Example 2: Search Employee by Name")
    print("="*80)
    
    # Search for an employee named "John"
    result = search_employee_by_name("John", limit=5)
    data = json.loads(result)
    
    if data.get("success"):
        print(f"\nFound {data['count']} employee(s) named 'John':\n")
        for emp in data["employees"]:
            print(f"  ID: {emp.get('id')}")
            print(f"  Name: {emp.get('name')}")
            print(f"  Email: {emp.get('email')}")
            print("-" * 40)
    else:
        print(f"Error: {data.get('error')}")
        print(f"Message: {data.get('message')}")

def example_search_by_email():
    """Example 3: Search for an employee by email"""
    print("\n" + "="*80)
    print("Example 3: Search Employee by Email")
    print("="*80)
    
    # Replace with an actual email from your system
    email = "john.doe@example.com"
    result = search_employee_by_email(email)
    data = json.loads(result)
    
    if data.get("success"):
        print(f"\nFound employee with email '{email}':\n")
        for emp in data["employees"]:
            print(f"  ID: {emp.get('id')}")
            print(f"  Name: {emp.get('name')}")
            print(f"  Email: {emp.get('email')}")
            print("-" * 40)
    else:
        print(f"Error: {data.get('error')}")
        print(f"Message: {data.get('message')}")

def example_workflow_find_and_get_profile():
    """Example 4: Complete workflow - Find employee then get full profile"""
    print("\n" + "="*80)
    print("Example 4: Complete Workflow - Find Employee Then Get Profile")
    print("="*80)
    
    # Step 1: Search for employee by name
    print("\nStep 1: Searching for employee by name...")
    search_result = search_employee_by_name("John", limit=1)
    search_data = json.loads(search_result)
    
    if search_data.get("success") and search_data.get("employees"):
        employee = search_data["employees"][0]
        employee_id = employee.get("id")
        employee_email = employee.get("email")
        
        print(f"Found: {employee.get('name')} (ID: {employee_id}, Email: {employee_email})")
        
        # Step 2: Get full employee profile using the ID
        print("\nStep 2: Retrieving full employee profile...")
        profile_result = get_employee(employee_id=employee_id)
        profile_data = json.loads(profile_result)
        
        if profile_data.get("success"):
            print("\nFull Employee Profile:")
            print(json.dumps(profile_data.get("employee"), indent=2, default=str))
        else:
            print(f"Error getting profile: {profile_data.get('error')}")
    else:
        print("No employee found with that name")

def example_using_email_to_get_profile():
    """Example 5: Use email to get employee profile"""
    print("\n" + "="*80)
    print("Example 5: Get Employee Profile Using Email")
    print("="*80)
    
    # If you have the email, you can directly get the profile
    email = "john.doe@example.com"
    result = get_employee(email=email)
    data = json.loads(result)
    
    if data.get("success"):
        print(f"\nEmployee Profile (found by email '{email}'):")
        print(json.dumps(data.get("employee"), indent=2, default=str))
    else:
        print(f"Error: {data.get('error')}")
        print(f"Message: {data.get('message')}")

def example_list_with_filters():
    """Example 6: List employees with filters"""
    print("\n" + "="*80)
    print("Example 6: List Employees with Name Filter")
    print("="*80)
    
    # List employees filtered by name
    result = list_employees(limit=20, name="John")
    data = json.loads(result)
    
    if data.get("success"):
        print(f"\nFound {data['count']} employee(s) matching 'John':\n")
        for emp in data["employees"]:
            print(f"  {emp.get('name')} - {emp.get('email')} (ID: {emp.get('id')})")
    else:
        print(f"Error: {data.get('error')}")

if __name__ == "__main__":
    print("\n" + "="*80)
    print("Finding Employee IDs and Emails with Unified.to API")
    print("="*80)
    print("\nThis script demonstrates different ways to find employee IDs or emails")
    print("when using the Unified.to HRIS API integration.\n")
    print("Make sure you have set up your .env file with:")
    print("  - UNIFIED_API_KEY")
    print("  - UNIFIED_WORKSPACE_ID")
    print("\n" + "="*80 + "\n")
    
    try:
        # Run examples
        example_list_all_employees()
        example_search_by_name()
        # example_search_by_email()  # Uncomment and add a real email
        example_workflow_find_and_get_profile()
        # example_using_email_to_get_profile()  # Uncomment and add a real email
        example_list_with_filters()
        
        print("\n" + "="*80)
        print("✓ Examples completed!")
        print("="*80)
        print("\nTips:")
        print("1. Use list_employees() to see all employees and their IDs")
        print("2. Use search_employee_by_name() to find employees by name")
        print("3. Use search_employee_by_email() to find by email")
        print("4. Once you have an ID or email, use get_employee() for full profile")
        print("5. The agent automatically uses these functions when needed")
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()


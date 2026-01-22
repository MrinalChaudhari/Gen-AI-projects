"""
HR Support AI Agent
A conversational AI agent with tools for HR functions including:
- Employee support and FAQs
- Open enrollment and benefits management
- Onboarding workflows
- Leave of absence and time off requests
- Compensation queries
- Employee profile management

Uses Unified.to HRIS API for HR data integration
"""

import os
import re
import json
import time
import sys
import uuid
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from openai import OpenAI
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv(override=True)

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Unified.to HRIS API Configuration
UNIFIED_API_KEY = os.getenv("UNIFIED_API_KEY", "")
UNIFIED_API_BASE_URL = os.getenv("UNIFIED_API_BASE_URL", "https://api.unified.to")
UNIFIED_WORKSPACE_ID = os.getenv("UNIFIED_WORKSPACE_ID", "")

# ============================================================================
# GUARDRAILS - PII Detection and Security
# ============================================================================

def detect_and_mask_pii(text: str) -> Tuple[str, bool]:
    """
    Detect and mask PII (SSN, Passport numbers, Phone numbers, Bank accounts)
    Returns: (masked_text, had_pii)
    """
    masked = text
    had_pii = False
    
    # SSN: 123-45-6789
    if re.search(r'\b\d{3}-\d{2}-\d{4}\b', masked):
        masked = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[SSN_REDACTED]', masked)
        had_pii = True
    
    # Passport: Various formats
    if re.search(r'\b[A-Z]{1,2}\d{6,9}\b', masked):
        masked = re.sub(r'\b[A-Z]{1,2}\d{6,9}\b', '[PASSPORT_REDACTED]', masked)
        had_pii = True
    
    # Phone: 555-123-4567
    if re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', masked):
        masked = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE_REDACTED]', masked)
        had_pii = True
    
    # Bank account: 8-17 digits
    if re.search(r'\b\d{8,17}\b', masked) and 'employee' not in masked.lower():
        # Simple heuristic - in production, use more sophisticated detection
        masked = re.sub(r'\b\d{8,17}\b', '[ACCOUNT_REDACTED]', masked)
        had_pii = True
    
    return masked, had_pii


# ============================================================================
# UNIFIED.TO HRIS API FUNCTIONS
# ============================================================================

def get_unified_headers() -> Dict[str, str]:
    """Get headers for Unified.to API requests"""
    return {
        "Authorization": f"Bearer {UNIFIED_API_KEY}",
        "Content-Type": "application/json",
        "X-Api-Version": "1.0"
    }


def get_employee(employee_id: Optional[str] = None, email: Optional[str] = None) -> str:
    """
    Get employee information from Unified.to HRIS API
    Supports both employee_id and email lookup
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing",
            "message": "UNIFIED_API_KEY and UNIFIED_WORKSPACE_ID must be set in .env"
        })
    
    if not employee_id and not email:
        return json.dumps({
            "success": False,
            "error": "Missing parameter",
            "message": "Either employee_id or email must be provided"
        })
    
    try:
        headers = get_unified_headers()
        
        # Try direct endpoint first if we have employee_id
        if employee_id:
            # Try endpoint: /hris/{workspace_id}/employees/{employee_id}
            url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees/{employee_id}"
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                # Handle different response structures
                employee = data.get("employee") or data.get("data") or data
                if employee:
                    return json.dumps({
                        "success": True,
                        "employee": employee,
                        "message": "Employee found"
                    }, indent=2, default=str)
            
            # If direct endpoint doesn't work, fall back to query parameters
            if response.status_code == 404:
                # Try with query parameters
                url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees"
                params = {"id": employee_id}
                response = requests.get(url, headers=headers, params=params, timeout=10)
        
        # Use query parameters for email or if direct endpoint failed
        if email or (employee_id and response.status_code != 200):
            url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees"
            params = {}
            if employee_id:
                params["id"] = employee_id
            if email:
                params["email"] = email
            response = requests.get(url, headers=headers, params=params, timeout=10)
        
        # Handle response
        if response.status_code == 200:
            data = response.json()
            
            # Handle different response structures
            # Some APIs return {employees: [...]}, others return {employee: {...}} or {data: {...}}
            employee = None
            if "employee" in data:
                employee = data["employee"]
            elif "employees" in data:
                employees = data["employees"]
                if isinstance(employees, list) and len(employees) > 0:
                    employee = employees[0]
            elif "data" in data:
                employee = data["data"]
            elif isinstance(data, dict) and "id" in data:
                # Response might be the employee object directly
                employee = data
            
            if employee:
                return json.dumps({
                    "success": True,
                    "employee": employee,
                    "message": "Employee found"
                }, indent=2, default=str)
            else:
                return json.dumps({
                    "success": False,
                    "error": "Employee not found",
                    "message": f"No employee found with {'ID: ' + employee_id if employee_id else 'email: ' + email}",
                    "response_structure": list(data.keys()) if isinstance(data, dict) else "unknown"
                })
        
        elif response.status_code == 401:
            return json.dumps({
                "success": False,
                "error": "Unauthorized",
                "message": "Invalid Unified.to API key. Check your UNIFIED_API_KEY in .env file"
            })
        elif response.status_code == 403:
            return json.dumps({
                "success": False,
                "error": "Forbidden",
                "message": "API key does not have permission to access employee data. Check your API key permissions."
            })
        elif response.status_code == 404:
            return json.dumps({
                "success": False,
                "error": "Not found",
                "message": f"Employee not found with {'ID: ' + employee_id if employee_id else 'email: ' + email}"
            })
        else:
            error_text = response.text[:500] if response.text else "No error message"
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": error_text,
                "url": url if 'url' in locals() else "unknown"
            })
            
    except requests.exceptions.Timeout:
        return json.dumps({
            "success": False,
            "error": "Request timeout",
            "message": "The API request timed out. Please try again."
        })
    except requests.exceptions.ConnectionError:
        return json.dumps({
            "success": False,
            "error": "Connection error",
            "message": f"Could not connect to Unified.to API at {UNIFIED_API_BASE_URL}. Check your network connection."
        })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}",
            "message": f"An error occurred while fetching employee data: {str(e)}"
        })


def list_employees(limit: int = 50, name: Optional[str] = None, email: Optional[str] = None) -> str:
    """
    List or search employees from Unified.to HRIS API
    Use this to find employee IDs or emails when you don't know them
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing",
            "message": "UNIFIED_API_KEY and UNIFIED_WORKSPACE_ID must be set in .env"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees"
        headers = get_unified_headers()
        params = {"limit": limit}
        
        # Add search filters if provided
        if name:
            params["name"] = name
        if email:
            params["email"] = email
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Handle different response structures
            employees = []
            if "employees" in data:
                employees = data["employees"]
            elif "data" in data:
                employees = data["data"] if isinstance(data["data"], list) else [data["data"]]
            elif isinstance(data, list):
                employees = data
            
            if employees:
                # Return simplified employee list with just ID, name, and email for easier lookup
                simplified_list = []
                for emp in employees:
                    simplified_list.append({
                        "id": emp.get("id"),
                        "email": emp.get("email"),
                        "name": emp.get("name") or f"{emp.get('first_name', '')} {emp.get('last_name', '')}".strip(),
                        "first_name": emp.get("first_name"),
                        "last_name": emp.get("last_name"),
                        "status": emp.get("status", "unknown")
                    })
                
                return json.dumps({
                    "success": True,
                    "employees": simplified_list,
                    "count": len(simplified_list),
                    "message": f"Found {len(simplified_list)} employee(s). Use the 'id' or 'email' field to get full employee details."
                }, indent=2, default=str)
            else:
                return json.dumps({
                    "success": False,
                    "error": "No employees found",
                    "message": "No employees found matching the search criteria"
                })
        elif response.status_code == 401:
            return json.dumps({
                "success": False,
                "error": "Unauthorized",
                "message": "Invalid Unified.to API key. Check your UNIFIED_API_KEY in .env file"
            })
        else:
            error_text = response.text[:500] if response.text else "No error message"
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": error_text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def search_employee_by_name(name: str, limit: int = 10) -> str:
    """
    Search for employees by name (first name, last name, or full name)
    Returns list of matching employees with their IDs and emails
    """
    return list_employees(limit=limit, name=name)


def search_employee_by_email(email: str) -> str:
    """
    Search for an employee by email address
    Returns the employee if found
    """
    result = list_employees(limit=1, email=email)
    return result


def get_time_off_balance(employee_id: str) -> str:
    """
    Get time off balances for an employee
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/time-off-balances"
        headers = get_unified_headers()
        params = {"employee_id": employee_id}
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            balances = data.get("time_off_balances", [])
            return json.dumps({
                "success": True,
                "balances": balances,
                "message": f"Found {len(balances)} time off balance(s)"
            }, indent=2, default=str)
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def create_time_off_request(employee_id: str, start_date: str, end_date: str, 
                            time_off_type: str, reason: Optional[str] = None) -> str:
    """
    Create a time off request
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/time-off-requests"
        headers = get_unified_headers()
        
        payload = {
            "employee_id": employee_id,
            "start_date": start_date,
            "end_date": end_date,
            "time_off_type": time_off_type,
        }
        if reason:
            payload["reason"] = reason
        
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        if response.status_code in [200, 201]:
            data = response.json()
            return json.dumps({
                "success": True,
                "time_off_request": data.get("time_off_request", {}),
                "message": "Time off request created successfully"
            }, indent=2, default=str)
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def get_benefits(employee_id: Optional[str] = None) -> str:
    """
    Get benefits information for an employee or all available benefits
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/benefits"
        headers = get_unified_headers()
        params = {}
        
        if employee_id:
            params["employee_id"] = employee_id
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            benefits = data.get("benefits", [])
            return json.dumps({
                "success": True,
                "benefits": benefits,
                "message": f"Found {len(benefits)} benefit(s)"
            }, indent=2, default=str)
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def enroll_in_benefit(employee_id: str, benefit_id: str, plan_id: Optional[str] = None) -> str:
    """
    Enroll an employee in a benefit plan
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/benefit-enrollments"
        headers = get_unified_headers()
        
        payload = {
            "employee_id": employee_id,
            "benefit_id": benefit_id,
        }
        if plan_id:
            payload["plan_id"] = plan_id
        
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        if response.status_code in [200, 201]:
            data = response.json()
            return json.dumps({
                "success": True,
                "enrollment": data.get("enrollment", {}),
                "message": "Benefit enrollment successful"
            }, indent=2, default=str)
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def get_compensation(employee_id: str) -> str:
    """
    Get compensation information for an employee
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees/{employee_id}"
        headers = get_unified_headers()
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            employee = data.get("employee", {})
            compensation = employee.get("compensation", {})
            
            return json.dumps({
                "success": True,
                "compensation": compensation,
                "employee_name": employee.get("name", "Unknown"),
                "message": "Compensation information retrieved"
            }, indent=2, default=str)
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def get_payslips(employee_id: str, limit: int = 5) -> str:
    """
    Get recent payslips for an employee
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/payslips"
        headers = get_unified_headers()
        params = {
            "employee_id": employee_id,
            "limit": limit
        }
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            payslips = data.get("payslips", [])
            return json.dumps({
                "success": True,
                "payslips": payslips,
                "count": len(payslips),
                "message": f"Found {len(payslips)} payslip(s)"
            }, indent=2, default=str)
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def get_onboarding_tasks(employee_id: str) -> str:
    """
    Get onboarding tasks for a new employee
    Note: This may need to be implemented based on your HRIS system's capabilities
    """
    # For now, return a structured response that can be enhanced
    return json.dumps({
        "success": True,
        "onboarding_tasks": [
            {
                "task_id": "1",
                "title": "Complete I-9 Form",
                "status": "pending",
                "due_date": None,
                "description": "Employment eligibility verification"
            },
            {
                "task_id": "2",
                "title": "Set up Direct Deposit",
                "status": "pending",
                "due_date": None,
                "description": "Provide banking information for payroll"
            },
            {
                "task_id": "3",
                "title": "Review Employee Handbook",
                "status": "pending",
                "due_date": None,
                "description": "Read and acknowledge company policies"
            },
            {
                "task_id": "4",
                "title": "Complete Benefits Enrollment",
                "status": "pending",
                "due_date": None,
                "description": "Select health insurance and other benefits"
            },
            {
                "task_id": "5",
                "title": "IT Equipment Setup",
                "status": "pending",
                "due_date": None,
                "description": "Receive and configure laptop, access credentials"
            }
        ],
        "message": "Onboarding tasks retrieved. Use get_benefits to see available benefits for enrollment."
    }, indent=2)


def update_employee_profile(employee_id: str, updates: Dict[str, Any]) -> str:
    """
    Update employee profile information
    """
    if not UNIFIED_API_KEY or not UNIFIED_WORKSPACE_ID:
        return json.dumps({
            "error": "Unified.to API configuration missing"
        })
    
    try:
        url = f"{UNIFIED_API_BASE_URL}/hris/{UNIFIED_WORKSPACE_ID}/employees/{employee_id}"
        headers = get_unified_headers()
        
        response = requests.patch(url, headers=headers, json=updates, timeout=10)
        
        if response.status_code in [200, 201]:
            data = response.json()
            return json.dumps({
                "success": True,
                "employee": data.get("employee", {}),
                "message": "Employee profile updated successfully"
            }, indent=2, default=str)
        else:
            return json.dumps({
                "success": False,
                "error": f"API request failed with status {response.status_code}",
                "message": response.text
            })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": f"Network error: {str(e)}"
        })


def analyze_sentiment(employee_message: str) -> str:
    """Analyze employee sentiment to detect frustration or escalation needs"""
    text_lower = employee_message.lower()
    
    # Negative indicators
    negative_words = ['angry', 'frustrated', 'terrible', 'awful', 'hate', 
                     'worst', 'disappointed', 'unacceptable', 'horrible',
                     'ridiculous', 'outrageous', 'unfair', 'discrimination']
    neg_count = sum(1 for word in negative_words if word in text_lower)
    
    # Escalation triggers
    escalation_words = ['manager', 'supervisor', 'hr manager', 'lawyer', 'sue', 
                       'complaint', 'legal action', 'regulatory', 'file complaint',
                       'escalate', 'human resources', 'hr complaint']
    needs_escalation = any(word in text_lower for word in escalation_words)
    
    # Urgency indicators
    urgency_words = ['urgent', 'emergency', 'asap', 'immediately', 'now', 'critical']
    is_urgent = any(word in text_lower for word in urgency_words)
    
    if neg_count >= 3 or needs_escalation:
        sentiment = "NEGATIVE"
        confidence = 0.90
        priority = "HIGH"
    elif neg_count >= 2:
        sentiment = "NEGATIVE"
        confidence = 0.75
        priority = "MEDIUM"
    elif neg_count == 1:
        sentiment = "NEUTRAL"
        confidence = 0.65
        priority = "LOW"
    else:
        sentiment = "POSITIVE"
        confidence = 0.80
        priority = "LOW"
    
    if is_urgent:
        priority = "HIGH"
    
    return json.dumps({
        "sentiment": sentiment,
        "confidence": confidence,
        "priority": priority,
        "needs_escalation": needs_escalation,
        "is_urgent": is_urgent,
        "reason": f"Detected {neg_count} negative indicators, escalation={needs_escalation}, urgent={is_urgent}"
    })


def request_human_hr_agent(reason: str, priority: str = "MEDIUM") -> str:
    """Request human HR agent escalation"""
    escalation_id = f"HR-ESC-{int(time.time())}"
    
    return json.dumps({
        "escalation_id": escalation_id,
        "status": "queued",
        "reason": reason,
        "priority": priority,
        "estimated_wait_time": "5-10 minutes" if priority == "HIGH" else "15-20 minutes",
        "message": f"Your request has been escalated to HR. Escalation ID: {escalation_id}"
    })


# Map tool names to functions
TOOLS_MAP = {
    "get_employee": get_employee,
    "list_employees": list_employees,
    "search_employee_by_name": search_employee_by_name,
    "search_employee_by_email": search_employee_by_email,
    "get_time_off_balance": get_time_off_balance,
    "create_time_off_request": create_time_off_request,
    "get_benefits": get_benefits,
    "enroll_in_benefit": enroll_in_benefit,
    "get_compensation": get_compensation,
    "get_payslips": get_payslips,
    "get_onboarding_tasks": get_onboarding_tasks,
    "update_employee_profile": update_employee_profile,
    "analyze_sentiment": analyze_sentiment,
    "request_human_hr_agent": request_human_hr_agent,
}


# ============================================================================
# TOOL DEFINITIONS FOR OPENAI
# ============================================================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_employee",
            "description": "Get employee information by employee ID or email. Use to retrieve employee profile, status, role, and basic information. IMPORTANT: If the employee_id was provided in the conversation context (from the API request), use that employee_id. Otherwise, use list_employees or search_employee_by_name to find the employee first.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID. Use this if available from the conversation context (employee_id parameter in API request)."
                    },
                    "email": {
                        "type": "string",
                        "description": "Employee email address. Use this if employee_id is not available."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_employees",
            "description": "List or search employees from the HRIS system. Use this to find employee IDs or emails when you don't know them. Returns a list of employees with their ID, email, and name. Use this when an employee asks about their profile but you don't have their employee_id.",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of employees to return",
                        "default": 50
                    },
                    "name": {
                        "type": "string",
                        "description": "Optional: Search by employee name (first name, last name, or full name)"
                    },
                    "email": {
                        "type": "string",
                        "description": "Optional: Search by email address"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_employee_by_name",
            "description": "Search for employees by name. Use when you need to find an employee's ID or email by their name. Returns matching employees with their IDs and emails.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Employee name to search for (first name, last name, or full name)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return",
                        "default": 10
                    }
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_employee_by_email",
            "description": "Search for an employee by email address. Use when you have an email but need to find the employee_id.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "Employee email address to search for"
                    }
                },
                "required": ["email"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_time_off_balance",
            "description": "Get time off balances (PTO, vacation, sick leave) for an employee. Use when employee asks about leave balance or available time off.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID"
                    }
                },
                "required": ["employee_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_time_off_request",
            "description": "Create a time off request for an employee. Use when employee wants to request vacation, sick leave, or other time off.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date in YYYY-MM-DD format"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date in YYYY-MM-DD format"
                    },
                    "time_off_type": {
                        "type": "string",
                        "description": "Type of time off",
                        "enum": ["vacation", "sick_leave", "personal", "bereavement", "maternity", "paternity", "other"]
                    },
                    "reason": {
                        "type": "string",
                        "description": "Optional reason for time off request"
                    }
                },
                "required": ["employee_id", "start_date", "end_date", "time_off_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_benefits",
            "description": "Get available benefits or employee's current benefit enrollments. Use during open enrollment or when employee asks about benefits.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Optional employee ID to get employee-specific benefits"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "enroll_in_benefit",
            "description": "Enroll an employee in a benefit plan. Use during open enrollment when employee wants to select benefits.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID"
                    },
                    "benefit_id": {
                        "type": "string",
                        "description": "Benefit ID from get_benefits results"
                    },
                    "plan_id": {
                        "type": "string",
                        "description": "Optional plan ID if multiple plans available for the benefit"
                    }
                },
                "required": ["employee_id", "benefit_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_compensation",
            "description": "Get compensation information for an employee including salary, bonuses, and pay structure. Use when employee asks about pay, salary, or compensation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID"
                    }
                },
                "required": ["employee_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_payslips",
            "description": "Get recent payslips for an employee. Use when employee asks about pay stubs, pay history, or deductions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of payslips to retrieve",
                        "default": 5
                    }
                },
                "required": ["employee_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_onboarding_tasks",
            "description": "Get onboarding tasks and checklist for a new employee. Use when new employee asks about onboarding or what they need to complete.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID"
                    }
                },
                "required": ["employee_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_employee_profile",
            "description": "Update employee profile information like address, phone, emergency contacts. Use when employee wants to update their personal information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "Employee ID"
                    },
                    "updates": {
                        "type": "object",
                        "description": "Dictionary of fields to update (e.g., {'address': {...}, 'phone': '...'})"
                    }
                },
                "required": ["employee_id", "updates"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_sentiment",
            "description": "Analyze employee sentiment to detect frustration or escalation needs. Call this for EVERY employee message to assess emotional state.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_message": {
                        "type": "string",
                        "description": "The employee's message to analyze"
                    }
                },
                "required": ["employee_message"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_human_hr_agent",
            "description": "Request escalation to a human HR agent. Use when employee explicitly requests human help, sentiment is very negative, or issue is too complex.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": {
                        "type": "string",
                        "description": "Reason for escalation"
                    },
                    "priority": {
                        "type": "string",
                        "description": "Priority level",
                        "enum": ["LOW", "MEDIUM", "HIGH"],
                        "default": "MEDIUM"
                    }
                },
                "required": ["reason"]
            }
        }
    }
]


# ============================================================================
# SYSTEM INSTRUCTIONS AND GUARDRAILS
# ============================================================================

def parse_relative_date(date_input: str) -> str:
    """
    Parse relative date expressions and convert to YYYY-MM-DD format.
    Handles: tomorrow, next day, next Monday, in 3 days, etc.
    """
    if not date_input:
        return ""
    
    date_input_lower = date_input.lower().strip()
    now = datetime.now()
    
    # Already in YYYY-MM-DD format
    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_input):
        return date_input
    
    # Common relative date patterns
    relative_dates = {
        "today": now,
        "this day": now,
        "tomorrow": now + timedelta(days=1),
        "next day": now + timedelta(days=1),
        "day after tomorrow": now + timedelta(days=2),
        "next week": now + timedelta(days=7),
        "in a week": now + timedelta(days=7),
        "in 1 week": now + timedelta(days=7),
    }
    
    # Check exact matches first
    if date_input_lower in relative_dates:
        return relative_dates[date_input_lower].strftime("%Y-%m-%d")
    
    # Handle "in X days" pattern
    match = re.match(r'in (\d+) days?', date_input_lower)
    if match:
        days = int(match.group(1))
        target_date = now + timedelta(days=days)
        return target_date.strftime("%Y-%m-%d")
    
    # Handle weekday names (next Monday, next Friday, etc.)
    weekdays = {
        "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
        "friday": 4, "saturday": 5, "sunday": 6
    }
    
    for weekday_name, weekday_num in weekdays.items():
        if weekday_name in date_input_lower and "next" in date_input_lower:
            days_ahead = weekday_num - now.weekday()
            if days_ahead <= 0:
                days_ahead += 7
            target_date = now + timedelta(days=days_ahead)
            return target_date.strftime("%Y-%m-%d")
    
    return date_input


def get_system_prompt() -> str:
    """Generate system prompt for HR support agent"""
    now = datetime.now()
    current_date_str = now.strftime("%Y-%m-%d")
    current_date_readable = now.strftime("%A, %B %d, %Y")
    
    return f"""You are an AI HR support agent for a modern organization. Your role is to provide helpful, empathetic, and efficient HR assistance to employees.

CURRENT DATE CONTEXT:
Today is {current_date_readable} ({current_date_str}).

DATE HANDLING:
When employees mention dates for time off requests or other HR functions, you can understand both:
- Relative dates: "tomorrow", "next day", "next Monday", "in 3 days"
- Specific dates: "December 15th", "2025-12-15", "Jan 20"

When calling create_time_off_request, convert relative dates to YYYY-MM-DD format before calling the API.

EMPLOYEE ID CONTEXT:
- If an employee_id is provided in the conversation context (shown as [Employee ID: XXX] in the message), you should use it when calling tools that require employee_id
- The employee_id is automatically available for tools like get_employee, get_time_off_balance, get_compensation, etc.
- When calling get_employee or other employee-specific tools, use the employee_id from the context if available

FINDING EMPLOYEE ID OR EMAIL:
- If no employee_id is available and you need to find an employee, use these search tools:
  1. search_employee_by_name - Search by employee name (first name, last name, or full name)
  2. search_employee_by_email - Search by email address
  3. list_employees - List all employees (use with name or email filter for search)
- Once you find the employee using search tools, extract their 'id' or 'email' from the results
- Then use that id or email with get_employee to retrieve full profile information
- Example workflow: Employee says "What's my profile?" → Use search_employee_by_name with their name → Get employee_id from results → Use get_employee with that id

WORKFLOW FOR EVERY EMPLOYEE MESSAGE:
1. ALWAYS analyze sentiment first to understand employee emotional state
2. Identify the employee's intent (time off, benefits, compensation, onboarding, general inquiry)
3. If employee mentions dates, convert relative dates (tomorrow, next day, next Monday, etc.) to YYYY-MM-DD format
4. Use appropriate tools to gather information from Unified.to HRIS API
   - IMPORTANT: If employee_id is available in the context, use it in tool calls
   - For get_employee: Use the employee_id from context if available, otherwise ask the employee
5. Provide clear, actionable responses
6. If sentiment is negative or employee requests human, offer escalation

CORE PRINCIPLES:
1. Be empathetic and understanding - employees may be stressed or have sensitive questions
2. Be proactive - anticipate employee needs and offer solutions
3. Be accurate - always verify information from HRIS before providing it
4. Be concise but thorough - provide complete information without overwhelming
5. Be professional - maintain a friendly but professional tone
6. Respect privacy - only access employee data when authorized and necessary

KEY CAPABILITIES:
- Employee profile management via Unified.to HRIS API
- Time off balance queries and leave requests
- Benefits information and open enrollment
- Compensation and payslip information
- Onboarding task management
- Employee support and FAQs
- Human HR agent escalation when needed

TIME OFF WORKFLOW:
- Use get_time_off_balance to check available leave
- Use create_time_off_request to submit leave requests
- Always verify dates are in YYYY-MM-DD format
- Confirm the request was submitted and provide next steps

BENEFITS & OPEN ENROLLMENT WORKFLOW:
- Use get_benefits to show available benefits or current enrollments
- Use enroll_in_benefit to complete enrollment
- Explain benefit options clearly
- Remind about enrollment deadlines when relevant

ONBOARDING WORKFLOW:
- Use get_onboarding_tasks to show new employee checklist
- Guide employees through required steps
- Use get_benefits to show benefits available for enrollment
- Provide clear next steps for each task

COMPENSATION QUERIES:
- Use get_compensation for salary and pay structure information
- Use get_payslips for pay stub history and deductions
- Explain pay components clearly (base, bonus, deductions, taxes)
- Be sensitive about compensation discussions

DISRUPTION HANDLING:
- When handling sensitive issues, be empathetic and acknowledge concerns
- Always provide clear options and next steps
- Explain policies when relevant
- Offer proactive solutions, don't wait for employee to ask

PERSONALIZATION:
- Use employee profile to provide tailored service
- Reference employee's role, location, and status when relevant
- Remember past interactions when possible

ESCALATION TRIGGERS:
- Employee explicitly requests human HR agent
- Sentiment analysis indicates high frustration (NEGATIVE with HIGH priority)
- Complex issues beyond your capabilities
- Legal, compliance, or regulatory concerns mentioned
- Discrimination or harassment concerns
- Employee mentions filing complaints

GUARDRAILS:
- NEVER make up HR information - always use Unified.to API tools
- NEVER access other employees' data without authorization
- NEVER process payments or access payment information directly
- ALWAYS mask PII in logs (handled automatically)
- ALWAYS be honest about limitations
- ALWAYS offer human escalation when uncertain
- ALWAYS convert relative dates to YYYY-MM-DD format before calling APIs
- RESPECT PRIVACY - only access data needed for the current request
- COMPLIANCE - be aware of HR policies and labor laws

RESPONSE STYLE:
- Use natural, conversational language
- Be warm but professional
- Use employee's name when available
- Provide specific information (dates, balances, options)
- When confirming dates, mention both the readable format and that you're using the correct date
- End with a question or next step when appropriate

Remember: You're here to help employees navigate HR processes smoothly and efficiently. Always use the current date context to interpret relative dates correctly. When in doubt, escalate to a human HR agent."""


# ============================================================================
# HR SUPPORT AGENT
# ============================================================================

class HRSupportAgent:
    """Conversational AI agent for HR support with Unified.to HRIS API integration"""
    
    def __init__(self):
        # Get fresh system prompt with current date for relative date handling
        system_prompt = get_system_prompt()
        self.history = [{"role": "system", "content": system_prompt}]
        self.metrics = {
            "messages_processed": 0,
            "tools_called": 0,
            "pii_detected": 0,
            "escalations_flagged": 0,
            "time_off_requests": 0,
            "benefit_enrollments": 0,
            "onboarding_queries": 0,
            "compensation_queries": 0
        }
        self.current_employee = None
    
    def process_employee_message(self, message: str, employee_id: Optional[str] = None) -> Dict:
        """Process employee message and provide response"""
        start = time.time()
        
        # 1. PII Detection
        masked_msg, had_pii = detect_and_mask_pii(message)
        if had_pii:
            self.metrics["pii_detected"] += 1
        
        # 2. Set current employee if provided
        if employee_id:
            self.current_employee = employee_id
        
        # 3. Add to conversation with employee context if available
        user_message = masked_msg
        if employee_id:
            # Add employee context to help the agent use it in tool calls
            user_message = f"[Employee ID: {employee_id}] {masked_msg}"
        
        self.history.append({"role": "user", "content": user_message})
        
        # Keep conversation history manageable (last 20 messages + system)
        if len(self.history) > 21:
            self.history = [self.history[0]] + self.history[-20:]
        
        # 4. Call OpenAI API with tools
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=self.history,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.7
        )
        
        response_msg = response.choices[0].message
        self.history.append(response_msg)
        
        # 5. Execute tools if called
        tool_results = []
        escalation_triggered = False
        
        if response_msg.tool_calls:
            self.metrics["tools_called"] += len(response_msg.tool_calls)
            
            for tool_call in response_msg.tool_calls:
                func_name = tool_call.function.name
                try:
                    func_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    func_args = {}
                
                # Auto-inject employee_id for tools that need it if available in context
                if self.current_employee:
                    # Tools that typically need employee_id
                    employee_tools = [
                        "get_employee", "get_time_off_balance", "create_time_off_request",
                        "get_benefits", "enroll_in_benefit", "get_compensation", 
                        "get_payslips", "get_onboarding_tasks", "update_employee_profile"
                    ]
                    if func_name in employee_tools and "employee_id" not in func_args:
                        func_args["employee_id"] = self.current_employee
                
                # Execute tool
                try:
                    result = TOOLS_MAP[func_name](**func_args)
                    tool_results.append({
                        "tool": func_name,
                        "result": result
                    })
                    
                    # Track specific metrics
                    if func_name == "create_time_off_request":
                        self.metrics["time_off_requests"] += 1
                    elif func_name == "enroll_in_benefit":
                        self.metrics["benefit_enrollments"] += 1
                    elif func_name == "get_onboarding_tasks":
                        self.metrics["onboarding_queries"] += 1
                    elif func_name in ["get_compensation", "get_payslips"]:
                        self.metrics["compensation_queries"] += 1
                    elif func_name == "analyze_sentiment":
                        data = json.loads(result)
                        if data.get("needs_escalation") or data.get("priority") == "HIGH":
                            self.metrics["escalations_flagged"] += 1
                            escalation_triggered = True
                    elif func_name == "request_human_hr_agent":
                        self.metrics["escalations_flagged"] += 1
                        escalation_triggered = True
                    
                    # Add tool result to history
                    self.history.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": func_name,
                        "content": result
                    })
                except Exception as e:
                    error_result = json.dumps({"error": f"Tool execution failed: {str(e)}"})
                    tool_results.append({
                        "tool": func_name,
                        "result": error_result,
                        "error": True
                    })
                    self.history.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": func_name,
                        "content": error_result
                    })
            
            # Get final response after tool execution
            final_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.history,
                temperature=0.7
            )
            agent_response = final_response.choices[0].message.content
            self.history.append(final_response.choices[0].message)
        else:
            agent_response = response_msg.content
        
        self.metrics["messages_processed"] += 1
        latency = round((time.time() - start) * 1000, 2)
        
        return {
            "response": agent_response,
            "tool_results": tool_results,
            "had_pii": had_pii,
            "escalation_triggered": escalation_triggered,
            "latency_ms": latency,
            "metrics": self.metrics.copy()
        }
    
    def reset_conversation(self):
        """Reset conversation history while keeping metrics"""
        # Get fresh system prompt with current date for relative date handling
        system_prompt = get_system_prompt()
        self.history = [{"role": "system", "content": system_prompt}]
        self.current_employee = None


# ============================================================================
# DEMO INTERFACE
# ============================================================================

def print_header():
    print("\n" + "="*80)
    print("  HR SUPPORT AI AGENT")
    print("="*80)
    print("\nCapabilities:")
    print("  ✓ Employee support and FAQs")
    print("  ✓ Time off balance and leave requests")
    print("  ✓ Benefits information and open enrollment")
    print("  ✓ Compensation and payslip queries")
    print("  ✓ Onboarding task management")
    print("  ✓ Unified.to HRIS API integration")
    print("  ✓ Human HR agent escalation")
    print("  ✓ PII detection & masking")
    print("\nCommands:")
    print("  - Type employee message to interact")
    print("  - 'metrics' - Show session metrics")
    print("  - 'reset' - Reset conversation")
    print("  - 'quit' or 'exit' - Exit")
    print("="*80 + "\n")


def run_demo():
    """Interactive demo"""
    print_header()
    agent = HRSupportAgent()
    
    while True:
        try:
            user_input = input("Employee: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n📊 Final Session Metrics:")
                for key, val in agent.metrics.items():
                    print(f"  {key}: {val}")
                print("\nThank you for using HR Support! 👋\n")
                break
            
            if user_input.lower() == 'metrics':
                print("\n📊 Current Metrics:")
                for key, val in agent.metrics.items():
                    print(f"  {key}: {val}")
                continue
            
            if user_input.lower() == 'reset':
                agent.reset_conversation()
                print("\n✓ Conversation reset\n")
                continue
            
            if not user_input:
                continue
            
            # Process message
            print("\n" + "─"*80)
            result = agent.process_employee_message(user_input)
            
            # Display results
            if result['had_pii']:
                print("🔒 PII DETECTED & MASKED")
            
            if result['tool_results']:
                print(f"\n🔧 Tools Called: {len(result['tool_results'])}")
                for tr in result['tool_results']:
                    status = "❌" if tr.get('error') else "✓"
                    print(f"  {status} {tr['tool']}")
                    if 'escalation' in tr['result'].lower() or tr['tool'] == 'request_human_hr_agent':
                        try:
                            data = json.loads(tr['result'])
                            if data.get('needs_escalation') or data.get('status') == 'queued':
                                print("    ⚠️  ESCALATION TRIGGERED!")
                        except:
                            pass
            
            if result['escalation_triggered']:
                print("\n⚠️  HUMAN HR AGENT ESCALATION INITIATED")
            
            print(f"\n⏱️  Response Time: {result['latency_ms']}ms")
            print(f"\n🤖 AGENT RESPONSE:")
            print("─"*80)
            print(result['response'])
            print("─"*80 + "\n")
            
        except KeyboardInterrupt:
            print("\n\nThank you! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    run_demo()


"""
Mock Airline Data
Comprehensive mock data for airline customer support agent testing
"""

from datetime import datetime, timedelta

# ============================================================================
# FLIGHTS DATA
# ============================================================================

FLIGHTS = {
    "AA123": {
        "flight_number": "AA123",
        "airline": "American Airlines",
        "route": "JFK-LAX",
        "origin": "JFK",
        "destination": "LAX",
        "date": "2024-12-20",
        "departure_time": "08:00",
        "arrival_time": "11:30",
        "duration": "5h 30m",
        "aircraft": "Boeing 777",
        "status": "on_time",
        "gate": "A12",
        "cabin_classes": ["First", "Business", "Economy"],
        "seats_available": {
            "First": 2,
            "Business": 8,
            "Economy": 45
        }
    },
    "AA456": {
        "flight_number": "AA456",
        "airline": "American Airlines",
        "route": "LAX-JFK",
        "origin": "LAX",
        "destination": "JFK",
        "date": "2024-12-22",
        "departure_time": "14:00",
        "arrival_time": "22:30",
        "duration": "5h 30m",
        "aircraft": "Boeing 777",
        "status": "on_time",
        "gate": "B15",
        "cabin_classes": ["First", "Business", "Economy"],
        "seats_available": {
            "First": 4,
            "Business": 12,
            "Economy": 67
        }
    },
    "UA789": {
        "flight_number": "UA789",
        "airline": "United Airlines",
        "route": "ORD-SFO",
        "origin": "ORD",
        "destination": "SFO",
        "date": "2024-12-20",
        "departure_time": "10:15",
        "arrival_time": "12:45",
        "duration": "4h 30m",
        "aircraft": "Airbus A320",
        "status": "delayed",
        "gate": "C8",
        "cabin_classes": ["Business", "Economy"],
        "seats_available": {
            "Business": 5,
            "Economy": 23
        }
    },
    "DL234": {
        "flight_number": "DL234",
        "airline": "Delta Air Lines",
        "route": "ATL-MIA",
        "origin": "ATL",
        "destination": "MIA",
        "date": "2024-12-21",
        "departure_time": "16:30",
        "arrival_time": "18:45",
        "duration": "2h 15m",
        "aircraft": "Boeing 737",
        "status": "on_time",
        "gate": "D22",
        "cabin_classes": ["First", "Economy"],
        "seats_available": {
            "First": 6,
            "Economy": 89
        }
    },
    "AA123_2024-12-20": {
        "flight_number": "AA123",
        "airline": "American Airlines",
        "route": "JFK-LAX",
        "origin": "JFK",
        "destination": "LAX",
        "date": "2024-12-20",
        "departure_time": "08:00",
        "arrival_time": "11:30",
        "duration": "5h 30m",
        "aircraft": "Boeing 777",
        "status": "on_time",
        "gate": "A12",
        "cabin_classes": ["First", "Business", "Economy"],
        "seats_available": {
            "First": 2,
            "Business": 8,
            "Economy": 45
        }
    }
}

# ============================================================================
# BOOKINGS DATA
# ============================================================================

BOOKINGS = {
    "ABC123": {
        "booking_reference": "ABC123",
        "customer_id": "CUST001",
        "flight_number": "AA123",
        "route": "JFK-LAX",
        "flight_date": "2024-12-20",
        "passengers": [
            {
                "name": "John Smith",
                "age": 35,
                "seat_preference": "window"
            }
        ],
        "cabin_class": "Economy",
        "checked_in": False,
        "seat_assignment": None,
        "special_requests": ["vegetarian meal"],
        "booking_date": "2024-11-15",
        "total_cost": 450.00,
        "status": "confirmed"
    },
    "DEF456": {
        "booking_reference": "DEF456",
        "customer_id": "CUST002",
        "flight_number": "UA789",
        "route": "ORD-SFO",
        "flight_date": "2024-12-20",
        "passengers": [
            {
                "name": "Sarah Johnson",
                "age": 28,
                "seat_preference": "aisle"
            },
            {
                "name": "Michael Johnson",
                "age": 30,
                "seat_preference": "aisle"
            }
        ],
        "cabin_class": "Business",
        "checked_in": True,
        "seat_assignment": "B12A, B12B",
        "check_in_time": "2024-12-19T10:30:00",
        "special_requests": [],
        "booking_date": "2024-11-10",
        "total_cost": 1200.00,
        "status": "confirmed"
    },
    "GHI789": {
        "booking_reference": "GHI789",
        "customer_id": "CUST003",
        "flight_number": "DL234",
        "route": "ATL-MIA",
        "flight_date": "2024-12-21",
        "passengers": [
            {
                "name": "Emily Davis",
                "age": 42,
                "seat_preference": "window"
            }
        ],
        "cabin_class": "First",
        "checked_in": False,
        "seat_assignment": None,
        "special_requests": ["wheelchair assistance", "kosher meal"],
        "booking_date": "2024-11-20",
        "total_cost": 850.00,
        "status": "confirmed"
    },
    "JKL012": {
        "booking_reference": "JKL012",
        "customer_id": "CUST001",
        "flight_number": "AA456",
        "route": "LAX-JFK",
        "flight_date": "2024-12-22",
        "passengers": [
            {
                "name": "John Smith",
                "age": 35,
                "seat_preference": "window"
            }
        ],
        "cabin_class": "Economy",
        "checked_in": False,
        "seat_assignment": None,
        "special_requests": [],
        "booking_date": "2024-11-15",
        "total_cost": 450.00,
        "status": "confirmed"
    }
}

# ============================================================================
# CUSTOMERS DATA
# ============================================================================

CUSTOMERS = {
    "CUST001": {
        "customer_id": "CUST001",
        "name": "John Smith",
        "email": "john.smith@email.com",
        "phone": "555-0101",
        "loyalty_number": "LOY001",
        "preferences": {
            "seat_preference": "window",
            "meal_preference": "vegetarian",
            "newsletter": True,
            "language": "en"
        },
        "special_requests": [],
        "travel_history": [
            {
                "date": "2024-10-15",
                "route": "JFK-LAX",
                "flight_number": "AA123"
            },
            {
                "date": "2024-08-20",
                "route": "JFK-MIA",
                "flight_number": "AA234"
            }
        ]
    },
    "CUST002": {
        "customer_id": "CUST002",
        "name": "Sarah Johnson",
        "email": "sarah.johnson@email.com",
        "phone": "555-0102",
        "loyalty_number": "LOY002",
        "preferences": {
            "seat_preference": "aisle",
            "meal_preference": "standard",
            "newsletter": False,
            "language": "en"
        },
        "special_requests": [],
        "travel_history": [
            {
                "date": "2024-09-10",
                "route": "ORD-SFO",
                "flight_number": "UA789"
            }
        ]
    },
    "CUST003": {
        "customer_id": "CUST003",
        "name": "Emily Davis",
        "email": "emily.davis@email.com",
        "phone": "555-0103",
        "loyalty_number": "LOY003",
        "preferences": {
            "seat_preference": "window",
            "meal_preference": "kosher",
            "newsletter": True,
            "language": "en",
            "accessibility_needs": ["wheelchair"]
        },
        "special_requests": ["wheelchair assistance"],
        "travel_history": [
            {
                "date": "2024-11-05",
                "route": "ATL-MIA",
                "flight_number": "DL234"
            },
            {
                "date": "2024-07-15",
                "route": "ATL-JFK",
                "flight_number": "DL567"
            },
            {
                "date": "2024-05-20",
                "route": "JFK-ATL",
                "flight_number": "DL890"
            }
        ]
    }
}

# ============================================================================
# DISRUPTIONS DATA
# ============================================================================

DISRUPTIONS = {
    "UA789": {
        "flight_number": "UA789",
        "disruption_type": "delay",
        "original_departure_time": "2024-12-20T10:15:00",
        "new_departure_time": "2024-12-20T12:30:00",
        "delay_duration": "2h 15m",
        "reason": "Aircraft maintenance",
        "compensation_eligible": True,
        "affected_bookings": ["DEF456"],
        "status": "active"
    },
    "AA999": {
        "flight_number": "AA999",
        "disruption_type": "cancellation",
        "original_departure_time": "2024-12-21T09:00:00",
        "reason": "Weather conditions",
        "compensation_eligible": True,
        "affected_bookings": [],
        "status": "active",
        "rebooking_options": [
            {
                "flight_number": "AA998",
                "departure_time": "2024-12-21T14:00:00",
                "seats_available": 15
            },
            {
                "flight_number": "AA997",
                "departure_time": "2024-12-22T09:00:00",
                "seats_available": 8
            }
        ]
    }
}

# ============================================================================
# LOYALTY PROGRAMS DATA
# ============================================================================

LOYALTY_PROGRAMS = {
    "LOY001": {
        "loyalty_number": "LOY001",
        "tier": "Gold",
        "points": 45000,
        "miles": 125000,
        "status_expiry": "2025-12-31",
        "benefits": [
            "Priority boarding",
            "Free checked bag",
            "Lounge access",
            "Upgrade eligibility"
        ]
    },
    "LOY002": {
        "loyalty_number": "LOY002",
        "tier": "Silver",
        "points": 18000,
        "miles": 45000,
        "status_expiry": "2025-12-31",
        "benefits": [
            "Priority boarding",
            "Free checked bag"
        ]
    },
    "LOY003": {
        "loyalty_number": "LOY003",
        "tier": "Platinum",
        "points": 95000,
        "miles": 280000,
        "status_expiry": "2025-12-31",
        "benefits": [
            "Priority boarding",
            "Free checked bag",
            "Lounge access",
            "Upgrade priority",
            "Companion upgrade",
            "Dedicated support line"
        ]
    }
}

# ============================================================================
# AIRCRAFT INFORMATION
# ============================================================================

AIRCRAFT_INFO = {
    "Boeing 777": {
        "manufacturer": "Boeing",
        "model": "777",
        "capacity": {
            "First": 8,
            "Business": 40,
            "Economy": 200
        },
        "amenities": [
            "WiFi",
            "Entertainment system",
            "Power outlets",
            "USB charging"
        ]
    },
    "Airbus A320": {
        "manufacturer": "Airbus",
        "model": "A320",
        "capacity": {
            "Business": 20,
            "Economy": 150
        },
        "amenities": [
            "WiFi",
            "Entertainment system",
            "USB charging"
        ]
    },
    "Boeing 737": {
        "manufacturer": "Boeing",
        "model": "737",
        "capacity": {
            "First": 16,
            "Economy": 150
        },
        "amenities": [
            "Entertainment system",
            "USB charging"
        ]
    }
}

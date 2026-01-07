"""
Mock Weather Data
Comprehensive weather mock data for airline customer support agent testing
Used when OpenWeatherMap API is not available or for testing purposes
"""

# ============================================================================
# WEATHER MOCK DATA BY CITY
# ============================================================================

WEATHER_MOCK_DATA = {
    "New York": {
        "temperature": "45°F",
        "condition": "Rain",
        "description": "light rain",
        "wind_speed": "15 mph",
        "visibility": "8.0 km",
        "humidity": "75%",
        "flight_impact": {
            "level": "MODERATE",
            "delay_likely": False,
            "reasons": ["Light rain may cause minor delays"],
            "recommendation": "Flight should operate normally with possible minor delays"
        }
    },
    "Los Angeles": {
        "temperature": "72°F",
        "condition": "Clear",
        "description": "clear sky",
        "wind_speed": "8 mph",
        "visibility": "16.0 km",
        "humidity": "45%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Excellent weather conditions - no delays expected"
        }
    },
    "Chicago": {
        "temperature": "28°F",
        "condition": "Snow",
        "description": "light snow",
        "wind_speed": "22 mph",
        "visibility": "3.0 km",
        "humidity": "85%",
        "flight_impact": {
            "level": "HIGH",
            "delay_likely": True,
            "reasons": [
                "Snow conditions can cause significant delays or cancellations",
                "Moderate winds (22 mph) may cause minor delays",
                "Reduced visibility may cause minor delays"
            ],
            "recommendation": "Monitor flight status closely - delays or cancellations possible"
        }
    },
    "Miami": {
        "temperature": "82°F",
        "condition": "Thunderstorm",
        "description": "thunderstorm with heavy rain",
        "wind_speed": "35 mph",
        "visibility": "2.0 km",
        "humidity": "90%",
        "flight_impact": {
            "level": "HIGH",
            "delay_likely": True,
            "reasons": [
                "Thunderstorm conditions can cause significant delays or cancellations",
                "High winds (35 mph) may cause delays or cancellations",
                "Very low visibility may cause significant delays"
            ],
            "recommendation": "Monitor flight status closely - significant delays or cancellations likely"
        }
    },
    "San Francisco": {
        "temperature": "58°F",
        "condition": "Fog",
        "description": "foggy",
        "wind_speed": "10 mph",
        "visibility": "1.5 km",
        "humidity": "88%",
        "flight_impact": {
            "level": "MODERATE",
            "delay_likely": True,
            "reasons": [
                "Fog may cause minor delays",
                "Reduced visibility may cause minor delays"
            ],
            "recommendation": "Flight should operate normally with possible minor delays"
        }
    },
    "Atlanta": {
        "temperature": "55°F",
        "condition": "Clouds",
        "description": "overcast clouds",
        "wind_speed": "12 mph",
        "visibility": "10.0 km",
        "humidity": "65%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Normal weather conditions - no delays expected"
        }
    },
    "Dallas": {
        "temperature": "68°F",
        "condition": "Clear",
        "description": "clear sky",
        "wind_speed": "14 mph",
        "visibility": "16.0 km",
        "humidity": "50%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Excellent weather conditions - no delays expected"
        }
    },
    "Denver": {
        "temperature": "35°F",
        "condition": "Snow",
        "description": "moderate snow",
        "wind_speed": "18 mph",
        "visibility": "2.5 km",
        "humidity": "80%",
        "flight_impact": {
            "level": "HIGH",
            "delay_likely": True,
            "reasons": [
                "Snow conditions can cause significant delays or cancellations",
                "Reduced visibility may cause minor delays"
            ],
            "recommendation": "Monitor flight status closely - delays or cancellations possible"
        }
    },
    "Seattle": {
        "temperature": "48°F",
        "condition": "Rain",
        "description": "moderate rain",
        "wind_speed": "16 mph",
        "visibility": "6.0 km",
        "humidity": "82%",
        "flight_impact": {
            "level": "MODERATE",
            "delay_likely": False,
            "reasons": ["Moderate rain may cause minor delays"],
            "recommendation": "Flight should operate normally with possible minor delays"
        }
    },
    "Boston": {
        "temperature": "38°F",
        "condition": "Clouds",
        "description": "broken clouds",
        "wind_speed": "20 mph",
        "visibility": "12.0 km",
        "humidity": "70%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Normal weather conditions - no delays expected"
        }
    },
    "Houston": {
        "temperature": "75°F",
        "condition": "Rain",
        "description": "heavy rain",
        "wind_speed": "25 mph",
        "visibility": "4.0 km",
        "humidity": "85%",
        "flight_impact": {
            "level": "HIGH",
            "delay_likely": True,
            "reasons": [
                "Heavy rain conditions can cause significant delays or cancellations",
                "Moderate winds (25 mph) may cause minor delays",
                "Reduced visibility may cause minor delays"
            ],
            "recommendation": "Monitor flight status closely - delays or cancellations possible"
        }
    },
    "Phoenix": {
        "temperature": "85°F",
        "condition": "Clear",
        "description": "clear sky",
        "wind_speed": "6 mph",
        "visibility": "16.0 km",
        "humidity": "25%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Excellent weather conditions - no delays expected"
        }
    },
    "Las Vegas": {
        "temperature": "78°F",
        "condition": "Clear",
        "description": "clear sky",
        "wind_speed": "9 mph",
        "visibility": "16.0 km",
        "humidity": "20%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Excellent weather conditions - no delays expected"
        }
    },
    "Orlando": {
        "temperature": "80°F",
        "condition": "Thunderstorm",
        "description": "scattered thunderstorms",
        "wind_speed": "18 mph",
        "visibility": "8.0 km",
        "humidity": "75%",
        "flight_impact": {
            "level": "MODERATE",
            "delay_likely": True,
            "reasons": [
                "Thunderstorm conditions can cause significant delays or cancellations",
                "Reduced visibility may cause minor delays"
            ],
            "recommendation": "Monitor flight status closely - possible delays"
        }
    },
    "Charlotte": {
        "temperature": "62°F",
        "condition": "Clouds",
        "description": "scattered clouds",
        "wind_speed": "11 mph",
        "visibility": "14.0 km",
        "humidity": "58%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Normal weather conditions - no delays expected"
        }
    },
    "Newark": {
        "temperature": "42°F",
        "condition": "Rain",
        "description": "light rain",
        "wind_speed": "17 mph",
        "visibility": "9.0 km",
        "humidity": "78%",
        "flight_impact": {
            "level": "MODERATE",
            "delay_likely": False,
            "reasons": ["Light rain may cause minor delays"],
            "recommendation": "Flight should operate normally with possible minor delays"
        }
    },
    "Detroit": {
        "temperature": "32°F",
        "condition": "Snow",
        "description": "light snow",
        "wind_speed": "15 mph",
        "visibility": "5.0 km",
        "humidity": "82%",
        "flight_impact": {
            "level": "MODERATE",
            "delay_likely": True,
            "reasons": [
                "Snow conditions can cause significant delays or cancellations",
                "Reduced visibility may cause minor delays"
            ],
            "recommendation": "Monitor flight status closely - possible delays"
        }
    },
    "Philadelphia": {
        "temperature": "50°F",
        "condition": "Clouds",
        "description": "few clouds",
        "wind_speed": "13 mph",
        "visibility": "15.0 km",
        "humidity": "60%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Normal weather conditions - no delays expected"
        }
    },
    "Baltimore": {
        "temperature": "52°F",
        "condition": "Clouds",
        "description": "partly cloudy",
        "wind_speed": "14 mph",
        "visibility": "13.0 km",
        "humidity": "65%",
        "flight_impact": {
            "level": "NONE",
            "delay_likely": False,
            "reasons": [],
            "recommendation": "Normal weather conditions - no delays expected"
        }
    }
}

# ============================================================================
# DEFAULT WEATHER DATA (fallback)
# ============================================================================

DEFAULT_WEATHER = {
    "temperature": "65°F",
    "condition": "Clouds",
    "description": "partly cloudy",
    "wind_speed": "12 mph",
    "visibility": "10.0 km",
    "humidity": "60%",
    "flight_impact": {
        "level": "NONE",
        "delay_likely": False,
        "reasons": [],
        "recommendation": "Normal weather conditions - no delays expected"
    }
}

# ============================================================================
# AIRPORT CODE TO CITY MAPPING
# ============================================================================

AIRPORT_TO_CITY = {
    "JFK": "New York",
    "LAX": "Los Angeles",
    "ORD": "Chicago",
    "SFO": "San Francisco",
    "ATL": "Atlanta",
    "MIA": "Miami",
    "DFW": "Dallas",
    "DEN": "Denver",
    "SEA": "Seattle",
    "BOS": "Boston",
    "IAH": "Houston",
    "PHX": "Phoenix",
    "LAS": "Las Vegas",
    "MCO": "Orlando",
    "CLT": "Charlotte",
    "EWR": "Newark",
    "DTW": "Detroit",
    "PHL": "Philadelphia",
    "LGA": "New York",
    "BWI": "Baltimore"
}

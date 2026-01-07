"""
Mock Data Package for Airline Customer Support Agent
"""

from .airline_data import (
    FLIGHTS,
    BOOKINGS,
    CUSTOMERS,
    DISRUPTIONS,
    LOYALTY_PROGRAMS,
    AIRCRAFT_INFO
)

from .weather_data import (
    WEATHER_MOCK_DATA,
    DEFAULT_WEATHER,
    AIRPORT_TO_CITY
)

__all__ = [
    'FLIGHTS',
    'BOOKINGS',
    'CUSTOMERS',
    'DISRUPTIONS',
    'LOYALTY_PROGRAMS',
    'AIRCRAFT_INFO',
    'WEATHER_MOCK_DATA',
    'DEFAULT_WEATHER',
    'AIRPORT_TO_CITY'
]

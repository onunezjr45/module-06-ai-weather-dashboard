"""Clearly labeled, synthetic data for classroom demos without Internet."""
from datetime import date, timedelta

CITIES = [
    {"id": 4699066, "name": "Houston", "region": "Texas", "country": "United States", "latitude": 29.7633, "longitude": -95.3633},
    {"id": 5128581, "name": "New York", "region": "New York", "country": "United States", "latitude": 40.7143, "longitude": -74.006},
    {"id": 5368361, "name": "Los Angeles", "region": "California", "country": "United States", "latitude": 34.0522, "longitude": -118.2437},
    {"id": 2643743, "name": "London", "region": "England", "country": "United Kingdom", "latitude": 51.5085, "longitude": -0.1257},
    {"id": 2988507, "name": "Paris", "region": "Île-de-France", "country": "France", "latitude": 48.8534, "longitude": 2.3488},
]

def sample_forecast(city):
    """Synthetic values in Fahrenheit and mph; never treat as live weather."""
    today = date.today()
    base = 64 if city["name"] == "Houston" else 54
    highs = [base+5,base+3,base,base+4,base+6]
    return {
        "source": "Offline sample (synthetic)", "timezone": "Sample local time",
        "current": {"time": today.isoformat()+"T12:00", "temperature_2m": base,
                    "apparent_temperature": base-2, "relative_humidity_2m": 65,
                    "wind_speed_10m": 11, "weather_code": 2},
        "daily": {"time": [(today+timedelta(days=i)).isoformat() for i in range(5)],
                  "temperature_2m_max": highs, "temperature_2m_min": [x-13 for x in highs],
                  "precipitation_probability_max": [15, 70, 55, 20, 5],
                  "weather_code": [2, 61, 51, 3, 0], "wind_speed_10m_max": [12,16,14,10,8]}
    }

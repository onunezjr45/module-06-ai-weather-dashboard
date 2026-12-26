"""Open-Meteo geocoding and forecast adapters."""
import httpx
from mock_data import CITIES, sample_forecast

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

class WeatherError(Exception):
    pass

def get_json(url, params):
    try:
        r = httpx.get(url, params=params, timeout=12.0)
        r.raise_for_status()
        return r.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise WeatherError("Weather service unavailable. Retry, or choose Offline sample for a demo.") from exc

def search_cities(query, offline=False):
    if offline:
        return [dict(c) for c in CITIES if query.casefold() in f"{c['name']} {c['region']} {c['country']}".casefold()]
    data = get_json(GEO_URL, {"name":query, "count":10, "language":"en", "format":"json"})
    try:
        return [{"id": c["id"], "name": c["name"], "region": c.get("admin1", ""),
                 "country": c.get("country", ""), "latitude": c["latitude"],
                 "longitude": c["longitude"]} for c in data.get("results", [])]
    except (KeyError, TypeError, AttributeError) as exc:
        raise WeatherError("Unexpected city search response.") from exc

def forecast(city, offline=False):
    if offline:
        return sample_forecast(city)
    current = "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code"
    daily = "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code,wind_speed_10m_max"
    data = get_json(FORECAST_URL, {"latitude": city["latitude"], "longitude":city["longitude"],
        "current":current, "daily":daily, "forecast_days":5, "timezone":"auto",
        "temperature_unit":"fahrenheit", "wind_speed_unit":"mph"})
    try:
        assert all(k in data["current"] for k in current.split(",") + ["time"])
        assert all(len(data["daily"][k]) == 5 for k in daily.split(",") + ["time"])
    except (AssertionError, KeyError, TypeError) as exc:
        raise WeatherError("Weather service returned incomplete forecast data.") from exc
    return {"source":"Open-Meteo", "timezone":data.get("timezone","Local time"),
            "current":data["current"], "daily":data["daily"]}

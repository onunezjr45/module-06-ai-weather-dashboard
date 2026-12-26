"""All frontend-to-backend HTTP calls in one place."""
import os
import httpx

API_URL = os.getenv("WEATHER_API_URL", "http://127.0.0.1:8000").rstrip("/")

class APIError(Exception):
    pass

class UnauthorizedError(APIError):
    pass

def request(method, path, token=None, **kwargs):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = httpx.request(method, API_URL+path, headers=headers, timeout=20.0, **kwargs)
    except httpx.RequestError as exc:
        raise APIError("Cannot reach FastAPI. Start backend.py using Uvicorn and retry.") from exc
    if response.status_code == 401:
        raise UnauthorizedError("Invalid credentials or expired session.")
    if not response.is_success:
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        raise APIError(detail if isinstance(detail, str) else f"API error (HTTP {response.status_code}).")
    try:
        return response.json()
    except ValueError as exc:
        raise APIError("The API returned invalid JSON.") from exc

def login(username,password):
    return request("POST","/auth/token",data={"username":username,"password":password})["access_token"]

def profile(token):
    return request("GET","/users/me",token)

def locations(token):
    return request("GET","/locations",token)

def search(token,q,offline):
    return request("GET","/search",token,params={"q":q,"offline":offline})

def forecast(token,city,offline):
    return request("POST","/forecast",token,params={"offline":offline},json=city)

def save(token,city):
    return request("POST","/locations",token,json=city)

def delete(token,city_id):
    return request("DELETE",f"/locations/{city_id}",token)

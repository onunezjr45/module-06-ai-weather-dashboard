"""Local classroom weather API with a single demo account."""
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from pathlib import Path
import sqlite3
from contextlib import closing
from mock_data import CITIES
from weather_service import search_cities, forecast, WeatherError

app = FastAPI(title="SkyWatch Weather API")
DB = os.environ.get("WEATHER_DB", str(Path(__file__).with_name("weather.db")))


def database():
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row
    connection.execute("CREATE TABLE IF NOT EXISTS locations (id INTEGER PRIMARY KEY, name TEXT, region TEXT, country TEXT, latitude REAL, longitude REAL)")
    connection.commit()
    return connection

# For local development only. A new key is generated at server restart unless
# WEATHER_JWT_SECRET is explicitly configured. Never use this demo account in production.
SECRET = os.environ.get("WEATHER_JWT_SECRET") or secrets.token_urlsafe(32)
DEMO_USERNAME = "student"
DEMO_PASSWORD = os.environ.get("WEATHER_DEMO_PASSWORD", "CodingTemple123")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

class Token(BaseModel):
    access_token: str
    token_type: str


class User(BaseModel):
    username: str


class City(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=150)
    region: str = Field(default="", max_length=150)
    country: str = Field(default="", max_length=150)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


def unauthorized(message="Invalid or expired token"):
    return HTTPException(
        status_code=401,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"], options={"require": ["exp", "sub"]})
        if payload["sub"] != DEMO_USERNAME:
            raise unauthorized()
    except jwt.InvalidTokenError:
        raise unauthorized()
    return User(username=DEMO_USERNAME)


@app.post("/auth/token", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends()):
    if not (
        secrets.compare_digest(form.username.encode(), DEMO_USERNAME.encode())
        and secrets.compare_digest(form.password.encode(), DEMO_PASSWORD.encode())
    ):
        raise unauthorized("Invalid username or password")
    token = jwt.encode(
        {"sub": DEMO_USERNAME, "exp": datetime.now(timezone.utc) + timedelta(minutes=30)},
        SECRET,
        algorithm="HS256",
    )
    return {"access_token": token, "token_type": "bearer"}


@app.get("/users/me", response_model=User)
def profile(user: User = Depends(current_user)):
    return user


@app.get("/locations")
def locations(user: User = Depends(current_user)):
    with closing(database()) as db:
        return [dict(row) for row in db.execute("SELECT * FROM locations ORDER BY name")]


@app.post("/locations", status_code=201)
def save_location(city: City, user: User = Depends(current_user)):
    values = city.model_dump()
    with closing(database()) as db:
        try:
            db.execute("INSERT INTO locations VALUES (:id,:name,:region,:country,:latitude,:longitude)", values)
            db.commit()
        except sqlite3.IntegrityError:
            raise HTTPException(409, "Location already saved")
    return values


@app.delete("/locations/{city_id}")
def delete_location(city_id: int, user: User = Depends(current_user)):
    with closing(database()) as db:
        result = db.execute("DELETE FROM locations WHERE id = ?", (city_id,))
        db.commit()
        if result.rowcount == 0:
            raise HTTPException(404, "Location not found")
    return {"deleted": city_id}


@app.get("/search")
def search(q: str, offline: bool=False, user: User = Depends(current_user)):
    if len(q.strip()) < 2 or len(q) > 100:
        raise HTTPException(422, "Enter a city name between 2 and 100 characters")
    try:
        return search_cities(q.strip(), offline)
    except WeatherError as exc:
        raise HTTPException(502, str(exc))


@app.post("/forecast")
def get_forecast(city: City, offline: bool=False, user: User = Depends(current_user)):
    try:
        return forecast(city.model_dump(), offline)
    except WeatherError as exc:
        raise HTTPException(502, str(exc))

# SkyWatch | AI Weather Dashboard
Coding Temple Module 6 — Web Essentials & Streamlit

A weather dashboard using Streamlit, FastAPI, SQLite, JWT authentication,
Open-Meteo city search and five-day forecasts, plus a streaming assistant.

## Windows setup
1. Extract the ZIP and open the extracted folder in VS Code (not the ZIP).
2. In its terminal, verify that `dir` shows app.py and backend.py.
3. Install dependencies: `python -m pip install -r requirements.txt`
4. Stop the old Module 6 servers if they are running. Start this backend:
   ```powershell
   python -m uvicorn backend:app --reload
   ```
5. Leave backend running. Open a second terminal in the same folder:
   ```powershell
   python -m streamlit run app.py
   ```
6. Open http://localhost:8501. API docs: http://127.0.0.1:8000/docs.
7. Log in: **student / CodingTemple123** (local demo only).

## Demo workflow
- Houston is the initial location. Search for another city and select a match.
- See four current metrics, five-day forecast, temperature and precipitation
  charts, and an interactive forecast table. Forecasts use local time.
- On Saved locations, click Save selected city. View or remove saved cities.
  Locations persist in the local SQLite database between backend restarts.
- In AI assistant, ask "What should I wear today?" or "Which day has the
  lowest precipitation probability?" Chat streams and persists across reruns.
- Logout clears the current session, including the token and chat history.

Live weather comes from Open-Meteo's public noncommercial API. No weather API
key is needed for the classroom project. If the Internet is unavailable, select
**Offline sample** explicitly. This uses synthetic examples and is not real
weather. Never use sample data for real-world decisions. Open-Meteo data
attribution: https://open-meteo.com/ (CC BY 4.0).
Forecast docs: https://open-meteo.com/en/docs
Geocoding docs: https://open-meteo.com/en/docs/geocoding-api

The default assistant is transparent, rule-based demo streaming; optional OpenAI
mode is available with your own key. Enter the key in the password field, set
OPENAI_API_KEY, or copy .streamlit/secrets.toml.example to secrets.toml.
Do not commit or submit real API keys. Real mode sends task context (weather
and chat) to OpenAI and can incur charges. Select a model available to your account.

## Architecture
Browser -> Streamlit app.py -> api_client.py -> FastAPI backend.py
-> weather_service.py -> Open-Meteo (live forecast or location search)
-> SQLite (saved cities).

The backend issues JWT via OAuth2 form login; the frontend stores it in
st.session_state and includes Bearer authorization for protected requests.
Invalid/expired JWTs cause logout and return to sign-in. A locally generated
signing key changes on backend restart unless WEATHER_JWT_SECRET is configured.
This single-account app is for teaching, not production deployment.

| Method / route | Purpose |
|---|---|
| POST /auth/token | Login using form username/password |
| GET /users/me | Verify JWT, return username |
| GET /search?q=Houston&offline=false | Search city coordinates |
| POST /forecast?offline=false | Request forecast for selected city JSON |
| GET /locations | Fetch stored favorites |
| POST /locations | Save selected city |
| DELETE /locations/{city_id} | Remove an existing city |

## Rubric coverage
- Auth: JWT, login, username sidebar, logout.
- Dashboard: 4 metrics, live dataframe, 2 charts.
- Data interaction: POST form to save a city, DELETE button.
- AI: streaming chat with stored history and forecast context (mock or real).
- Layout: wide page, sidebar, 3 tabs, error messages, loading spinners.
- Quality: modular API client, service layer, state initialization, requirements.

## Manual tests
1. Try wrong password and valid password.
2. Search and view a live forecast; check weather attribution and timestamp.
3. Save a city, then remove it; restart backend and check persistence.
4. Turn on Offline sample and confirm the visible warning.
5. Ask chat for a weather summary and confirm two messages remain on rerun.
6. Stop backend and verify error. Restart and sign in again.
7. Logout and verify the sign-in screen.

See PRESENTATION.md for a five-minute presentation guide.

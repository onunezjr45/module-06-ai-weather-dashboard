# Five-minute presentation — SkyWatch
## 0:00–2:00 Live demo
Start both servers before presenting. Sign in; show Houston's four metrics,
charts and table. Search for London; view forecast; save city and remove it.
Open AI assistant and ask "What should I wear today?" or "Which day has the
lowest precipitation probability?" Demonstrate streamed suggestions. Explain
whether you are in live or explicitly marked synthetic sample mode.

## 2:00–3:00 Architecture
Streamlit uses a centralized HTTP client to call FastAPI. FastAPI validates JWT
bearer tokens, sends city search and forecast requests to Open-Meteo, and stores
favorite cities in a SQLite database. The UI converts API JSON into pandas data
and charts. Session state preserves the login and chat history.

## 3:00–4:00 Challenge
Discuss the challenge you encountered during your own testing. One design
challenge is distinguishing API errors from successful empty responses and
making sure offline examples are never presented as actual weather. Show how
the app labels offline samples and catches request errors.

## 4:00–5:00 Improvements
I would add real multi-user accounts, saved preferences, automated UI tests,
forecast caching with visible freshness, and links to official weather alerts.
Finish by logging out and showing the login screen.

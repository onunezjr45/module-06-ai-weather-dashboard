"""SkyWatch — a weather dashboard for the Coding Temple Module 6 project."""
import os
import pandas as pd
import streamlit as st
import api_client as api
from assistant import condition, mock_stream, real_stream
from mock_data import CITIES

st.set_page_config(page_title="SkyWatch | Weather Dashboard",page_icon="🌤️",layout="wide",
                   initial_sidebar_state="expanded")

def initialize():
    for key,value in {"token":None,"username":None,"location":dict(CITIES[0]),
        "results":[],"weather":None,"weather_signature":None,"messages":[],
        "notice":"","auth_notice":""}.items():
        if key not in st.session_state:
            st.session_state[key]=value

def logout(expired=False):
    st.session_state.clear()
    if expired: st.session_state["auth_notice"]="Session expired. Please sign in again."
    st.rerun()

def show_error(exc):
    if isinstance(exc,api.UnauthorizedError): logout(True)
    st.error(str(exc))

def login():
    st.title("🌤️ SkyWatch")
    st.write("Your local weather, five-day outlook and personal weather assistant.")
    if st.session_state.auth_notice: st.warning(st.session_state.auth_notice)
    with st.form("login",clear_on_submit=True):
        user=st.text_input("Username")
        password=st.text_input("Password",type="password")
        submit=st.form_submit_button("Sign in",type="primary")
    if submit:
        try:
            with st.spinner("Signing in..."):
                token=api.login(user.strip(),password)
                profile=api.profile(token)
            st.session_state.token=token
            st.session_state.username=profile["username"]
            st.rerun()
        except api.UnauthorizedError:
            st.error("Invalid username or password.")
        except api.APIError as exc:
            st.error(str(exc))
    st.caption("Classroom account: student / CodingTemple123")

def city_label(city):
    return ", ".join(x for x in (city["name"],city["region"],city["country"]) if x)

def change_city(city):
    if city["id"] != st.session_state.location["id"]:
        st.session_state.weather=None
        st.session_state.weather_signature=None
        st.session_state.messages=[]
    st.session_state.location=dict(city)
    st.rerun()

def sidebar(saved):
    with st.sidebar:
        st.title("🌤️ SkyWatch")
        st.caption(f"Signed in as {st.session_state.username}")
        if st.button("Log out",use_container_width=True): logout()
        st.divider()
        mode=st.radio("Weather data",["Live forecasts","Offline sample"],key="weather_mode")
        offline=mode=="Offline sample"
        st.subheader("Find a city")
        with st.form("search"):
            query=st.text_input("City name",placeholder="Houston, New York, London…",max_chars=100)
            search=st.form_submit_button("Search",use_container_width=True)
        if search:
            if len(query.strip()) < 2:
                st.warning("Enter at least two characters.")
            else:
                try:
                    with st.spinner("Finding cities..."):
                        st.session_state.results=api.search(st.session_state.token,query.strip(),offline)
                    if not st.session_state.results: st.info("No matching cities.")
                except api.APIError as exc:
                    st.session_state.results=[]
                    show_error(exc)
        results=st.session_state.results
        if results:
            match=st.selectbox("Search results",results,format_func=city_label)
            if st.button("View selected city",use_container_width=True): change_city(match)
        if saved:
            selected=st.selectbox("Saved locations",saved,format_func=city_label)
            if st.button("View saved city",use_container_width=True): change_city(selected)
        refresh=st.button("Refresh forecast",use_container_width=True)
        st.divider()
        mode_ai=st.radio("Assistant mode",["Demo assistant","OpenAI (optional)"])
        if st.button("Clear chat",use_container_width=True): st.session_state.messages=[]
        st.caption("Forecast data: Open-Meteo • Local classroom project")
    return offline, refresh, mode_ai

def load_weather(offline,refresh):
    city=st.session_state.location
    signature=(city["id"],offline)
    if signature != st.session_state.weather_signature:
        st.session_state.weather=None
        st.session_state.messages=[]
    if refresh or st.session_state.weather is None:
        try:
            with st.spinner("Loading forecast..."):
                st.session_state.weather=api.forecast(st.session_state.token,city,offline)
                st.session_state.weather_signature=signature
        except api.APIError as exc:
            # Do not display stale weather as live after a request fails.
            st.session_state.weather=None
            show_error(exc)
    return st.session_state.weather

def fmt(value,unit):
    return "Unavailable" if value is None else f"{value:g}{unit}"

def forecast_view(weather):
    current,daily=weather["current"],weather["daily"]
    if weather["source"]!="Open-Meteo":
        st.warning("Offline sample: synthetic values for demonstration only, not live weather.")
    st.caption(f"Source: {weather['source']}  •  Local forecast time: {current['time']}  •  {weather['timezone']}")
    st.subheader(condition(current.get("weather_code")))
    cols=st.columns(4)
    cols[0].metric("Temperature",fmt(current.get("temperature_2m")," °F"))
    cols[1].metric("Feels like",fmt(current.get("apparent_temperature")," °F"))
    cols[2].metric("Humidity",fmt(current.get("relative_humidity_2m"),"%"))
    cols[3].metric("Wind",fmt(current.get("wind_speed_10m")," mph"))
    st.divider()
    st.subheader("Five-day outlook")
    df=pd.DataFrame({"Date":pd.to_datetime(daily["time"]),
         "High (°F)":daily["temperature_2m_max"],"Low (°F)":daily["temperature_2m_min"],
         "Precipitation probability (%)":daily["precipitation_probability_max"],
         "Wind max (mph)":daily["wind_speed_10m_max"],
         "Conditions":[condition(code) for code in daily["weather_code"]]})
    daycols=st.columns(5)
    for col,(_,row) in zip(daycols,df.iterrows()):
        with col:
            with st.container(border=True):
                st.markdown(f"**{row['Date'].strftime('%a, %b %d')}**")
                st.write(row["Conditions"])
                st.metric("High",fmt(None if pd.isna(row["High (°F)"]) else row["High (°F)"],"°F"))
                st.caption("Low "+fmt(None if pd.isna(row["Low (°F)"]) else row["Low (°F)"],"°F"))
                st.caption("Precip. "+fmt(None if pd.isna(row["Precipitation probability (%)"]) else row["Precipitation probability (%)"],"%"))
    left,right=st.columns(2)
    with left:
        st.subheader("Temperature trend")
        st.line_chart(df,x="Date",y=["High (°F)","Low (°F)"],color=["#E58A24","#2483C5"])
    with right:
        st.subheader("Precipitation probability")
        st.bar_chart(df,x="Date",y="Precipitation probability (%)",color="#2483C5")
    st.subheader("Forecast data")
    st.dataframe(df,hide_index=True,use_container_width=True,
                 column_config={"Date":st.column_config.DateColumn("Date",format="ddd, MMM D")})
    st.caption("Forecast attribution: Open-Meteo (https://open-meteo.com/).")

def manage_locations(saved):
    city=st.session_state.location
    st.subheader("Save a location")
    with st.form("save_city"):
        st.write(city_label(city))
        already=any(c["id"]==city["id"] for c in saved)
        submit=st.form_submit_button("Save selected city",disabled=already,type="primary")
    if already: st.caption("This city is already saved.")
    if submit:
        try:
            with st.spinner("Saving city..."): api.save(st.session_state.token,city)
            st.session_state.notice="Location saved."
            st.rerun()
        except api.APIError as exc: show_error(exc)
    st.divider()
    st.subheader("Your locations")
    if not saved: st.info("Search for a city, view its forecast, then save it here.")
    else:
        for entry in saved:
            label,view,delete=st.columns([4,1,1])
            label.write(city_label(entry))
            if view.button("View",key=f"view_{entry['id']}"): change_city(entry)
            if delete.button("Remove",key=f"delete_{entry['id']}"):
                try:
                    api.delete(st.session_state.token,entry["id"])
                    st.session_state.notice="Location removed."
                    st.rerun()
                except api.APIError as exc: show_error(exc)

def get_key():
    if os.getenv("OPENAI_API_KEY"): return os.getenv("OPENAI_API_KEY")
    try: return st.secrets.get("OPENAI_API_KEY","")
    except (FileNotFoundError,KeyError): return ""

def chat(weather,mode_ai):
    st.subheader("Weather assistant")
    st.caption("Ask about clothing, a five-day forecast or a suitable day for plans.")
    if weather is None:
        st.info("Load a forecast first to provide weather context.")
        return
    real=mode_ai=="OpenAI (optional)"
    key=""
    model="gpt-4o-mini"
    if real:
        key=st.text_input("OpenAI API key",type="password",key="openai_key") or get_key()
        model=st.text_input("Model",value=os.getenv("OPENAI_MODEL",model))
        st.info("OpenAI mode sends weather context and conversation history to OpenAI and may incur charges.")
        if not key: st.warning("Enter an API key or switch to Demo assistant.")
    else:
        st.info("Demo mode: rule-based responses from the selected forecast; no API key required.")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]): st.markdown(message["content"])
    prompt=st.chat_input("Ask about the forecast…",disabled=real and not bool(key and model.strip()))
    if prompt:
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"): st.write(prompt)
        with st.chat_message("assistant"):
            try:
                with st.spinner("Thinking..."):
                    stream=(real_stream(st.session_state.messages,st.session_state.location,weather,key,model.strip())
                        if real else mock_stream(prompt,st.session_state.location,weather))
                    answer=st.write_stream(stream)
                if not answer: raise ValueError("No response")
            except Exception:
                answer="Unable to generate a response. Check your key, model, or connection, or switch to Demo assistant."
                st.error(answer)
        st.session_state.messages.append({"role":"assistant","content":answer})

def main():
    initialize()
    if st.session_state.token is None:
        login()
        return
    try:
        with st.spinner("Loading saved locations..."): saved=api.locations(st.session_state.token)
    except api.APIError as exc:
        show_error(exc)
        if st.button("Log out"): logout()
        st.stop()
    offline,refresh,mode_ai=sidebar(saved)
    st.title(city_label(st.session_state.location))
    if st.session_state.notice:
        st.success(st.session_state.notice)
        st.session_state.notice=""
    weather=load_weather(offline,refresh)
    overview,locations,assistant=st.tabs(["Forecast","Saved locations","AI assistant"])
    with overview:
        if weather: forecast_view(weather)
        else: st.info("Try refreshing, choosing another city, or switching to Offline sample.")
    with locations: manage_locations(saved)
    with assistant: chat(weather,mode_ai)

if __name__=="__main__":
    main()

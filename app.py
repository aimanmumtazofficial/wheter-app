



import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import plotly.express as px
import os

# Page Configuration
st.set_page_config(page_title="WeatherPro | Global Dashboard", layout="wide")

#  Dark UI
st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: white; }
    
    /* Search Box Styling */
    .stTextInput > div > div > input {
        background-color: #1E2130;
        color: white;
        border: 1px solid #30333D;
        border-radius: 10px;
    }

    /* Main Card Styling */
    .metric-card {
        background-color: #1E2130;
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        border: 1px solid #30333D;
        transition: transform 0.3s;
    }
    .metric-card:hover { transform: scale(1.05); }
    
    /* Forecast Tile Styling */
    .forecast-tile {
        background-color: #262935;
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        margin: 5px;
        border-bottom: 3px solid #00d4ff;
    }

    .city-header {
        font-size: 45px;
        font-weight: bold;
        margin-bottom: 0px;
        color: #00d4ff;
    }
    
    .status-text {
        color: #888A94;
        font-size: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# API Key
API_KEY = "bd49d150bc2208fca606be68e6794736"

# --- SEARCH INTERFACE ---
st.title("Global Weather Dashboard")
city = st.text_input("", placeholder="Type city name here (e.g. Karachi, London, Tokyo)...")

with st.sidebar:
    st.header("Settings")
    unit = st.toggle("Fahrenheit Mode (°F)", value=False)
    u_label = "imperial" if unit else "metric"
    u_sym = "°F" if unit else "°C"

# --- DATA FETCHING FUNCTION ---
@st.cache_data(ttl=600)
def get_weather(city_name):
    try:
        # Get Lat/Lon
        geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit=1&appid={API_KEY}"
        geo_res = requests.get(geo_url).json()
        if not geo_res: return None, None
        
        lat, lon = geo_res[0]['lat'], geo_res[0]['lon']
        location_full = f"{geo_res[0]['name']}, {geo_res[0].get('state', '')} {geo_res[0]['country']}"
        
        # Get Forecast
        data_res = requests.get(f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units={u_label}").json()
        return data_res, location_full
    except Exception as e:
        return None, None

# --- UI LOGIC ---
if city:
    data, location = get_weather(city)

    if data and data.get("cod") == "200":
        current = data['list'][0]
        
        # --- HEADER ---
        st.markdown(f"<div class='city-header'>{location}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='status-text'>{current['weather'][0]['description'].capitalize()} | {datetime.now().strftime('%A, %I:%M %p')}</div>", unsafe_allow_html=True)
        st.markdown("---")

        # --- TOP METRICS GRID ---
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.markdown(f"""<div class='metric-card' style='border-top: 5px solid #007BFF;'>
                <p style='color:#007BFF; font-weight:bold;'>HUMIDITY</p>
                <h2>{current['main']['humidity']}%</h2>
            </div>""", unsafe_allow_html=True)
            
        with col2:
            st.markdown(f"""<div class='metric-card' style='border-top: 5px solid #FFC107;'>
                <p style='color:#FFC107; font-weight:bold;'>FEELS LIKE</p>
                <h2>{current['main']['feels_like']}{u_sym}</h2>
            </div>""", unsafe_allow_html=True)
            
        with col3:
            st.markdown(f"""<div class='metric-card' style='border-top: 5px solid #28A745;'>
                <p style='color:#28A745; font-weight:bold;'>WIND SPEED</p>
                <h2>{current['wind']['speed']} m/s</h2>
            </div>""", unsafe_allow_html=True)
            
        with col4:
            st.markdown(f"""<div class='metric-card' style='border-top: 5px solid #6F42C1;'>
                <p style='color:#6F42C1; font-weight:bold;'>PRESSURE</p>
                <h5>{current['main']['pressure']} hPa</h5>
            </div>""", unsafe_allow_html=True)
            
        with col5:
            st.markdown(f"""<div class='metric-card' style='border-top: 5px solid #DC3545;'>
                <p style='color:#DC3545; font-weight:bold;'>VISIBILITY</p>
                <h2>{current.get('visibility', 0)//1000} km</h2>
            </div>""", unsafe_allow_html=True)

        st.write("")

        # --- 24-HOUR FORECAST TILES ---
        st.subheader(" Next 24 Hours")
        forecast_cols = st.columns(8)
        for i, hour_data in enumerate(data['list'][:8]):
            with forecast_cols[i]:
                time_str = datetime.fromtimestamp(hour_data['dt']).strftime('%I %p')
                temp_val = hour_data['main']['temp']
                icon_code = hour_data['weather'][0]['icon']
                
                st.markdown(f"""
                    <div class='forecast-tile'>
                        <p style='font-size:14px; color:#888A94;'>{time_str}</p>
                        <img src="http://openweathermap.org/img/wn/{icon_code}@2x.png" width="50">
                        <p style='font-size:22px; font-weight:bold;'>{temp_val}°</p>
                    </div>
                """, unsafe_allow_html=True)

        st.markdown("---")
        
        # --- RAW DATA SECTION ---
        with st.expander(" Analysis: Raw Forecast Data Table"):
            raw_list = []
            for item in data['list']:
                raw_list.append({
                    "Date & Time": item['dt_txt'],
                    "Temp": item['main']['temp'],
                    "Feels Like": item['main']['feels_like'],
                    "Humidity": item['main']['humidity'],
                    "Conditions": item['weather'][0]['main'],
                    "Wind": item['wind']['speed']
                })
            st.table(pd.DataFrame(raw_list).head(10))

        # --- FOOTER INFO ---
        st.markdown(f"**Coordinates:** {data['city']['coord']['lat']}°N, {data['city']['coord']['lng' if 'lng' in data['city']['coord'] else 'lon']}°E | **Country:** {data['city']['country']}")

    else:
        st.error(" City not found. Please check the spelling and try again.")
else:
    st.info("Please enter a city name to see the weather magic!")
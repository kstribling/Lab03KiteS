import streamlit as st
import requests
import matplotlib.pyplot as plt
import google.generativeai as genai

# -----------------------
# API KEYS
# -----------------------

# ✅ Gemini key from Streamlit Secrets
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

# ✅ OpenWeatherMap API Key
WEATHER_API_KEY = "df2c02e8895f4513d3f2b7e4d807d347"


# -----------------------
# APP TITLE
# -----------------------

st.set_page_config(page_title="AI Weather App", page_icon="🌤")

st.title("🌤 AI Weather App")
st.write("Get real weather data + an AI-generated forecast summary!")

# -----------------------
# USER INPUT
# -----------------------

city = st.text_input("Enter a city:", "Atlanta")
st.write(f"📍 Selected city: **{city}**")


# -----------------------
# CURRENT WEATHER
# -----------------------

current_url = (
    f"https://api.openweathermap.org/data/2.5/weather?"
    f"q={city}&appid={WEATHER_API_KEY}&units=metric"
)

response = requests.get(current_url)
data = response.json()

if response.status_code != 200:
    st.error("❌ City not found or API error.")
    st.stop()

temp = data["main"]["temp"]
description = data["weather"][0]["description"].title()

col1, col2 = st.columns(2)
col1.metric("🌡 Temperature (°C)", f"{temp}")
col2.metric("☁ Weather", description)

# -----------------------
# USER DISPLAY OPTION
# -----------------------

option = st.selectbox(
    "Choose what to show:",
    ["Temperature", "Weather Description"]
)

if option == "Temperature":
    st.write(f"🌡 The temperature in **{city}** is **{temp}°C**")
else:
    st.write(f"☁ The weather in **{city}** is **{description}**")

# -----------------------
# AI OPTIONS
# -----------------------

summary_style = st.selectbox(
    "AI writing style:",
    ["Casual", "Professional", "Bullet Summary"]
)

summary_focus = st.selectbox(
    "AI focus:",
    ["General weather", "Travel advice", "Outdoor activities"]
)

# -----------------------
# 5-DAY FORECAST + CHART
# -----------------------

forecast_url = (
    f"https://api.openweathermap.org/data/2.5/forecast?"
    f"q={city}&appid={WEATHER_API_KEY}&units=metric"
)

forecast_response = requests.get(forecast_url)
forecast_data = forecast_response.json()

if forecast_response.status_code != 200:
    st.warning("⚠️ Could not load 5-day forecast.")
    st.stop()

dates = []
temps = []

for entry in forecast_data["list"]:
    day = entry["dt_txt"].split(" ")[0]
    temp_value = entry["main"]["temp"]

    if day not in dates:
        dates.append(day)
        temps.append(temp_value)
    else:
        i = dates.index(day)
        temps[i] = (temps[i] + temp_value) / 2


# -----------------------
# BUILD PROMPT
# -----------------------

prompt = f"""
Write a {summary_style} weather summary focused on {summary_focus}
for the city of {city} based on the following 5-day forecast data:
"""

for d, t in zip(dates, temps):
    prompt += f"Date: {d}, Avg Temp: {t:.1f}°C\n"

# -----------------------
# DISPLAY CHART
# -----------------------

plt.figure(figsize=(8, 4))
plt.plot(dates, temps, marker="o")
plt.title(f"5-Day Temperature Forecast for {city}")
plt.xlabel("Date")
plt.ylabel("Temperature (°C)")
plt.xticks(rotation=45)
plt.tight_layout()

st.pyplot(plt)


# -----------------------
# GEMINI AI SUMMARY
# -----------------------

model = genai.GenerativeModel("models/gemini-pro")

with st.spinner("🤖 Generating AI weather summary..."):
    ai_response = model.generate_content(prompt)

st.subheader("🤖 AI Weather Summary")
st.write(ai_response.text)

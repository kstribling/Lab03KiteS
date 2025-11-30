import google.generativeai as genai
import streamlit as st
import requests
import matplotlib.pyplot as plt

# --- Configure Gemini API Key ---
genai.configure(api_key="AIzaSyAC_iondGZke92Bn_HxWgGte4EqhJ37rHA")

# --- Page Title ---
st.title("🌤 Weather App")
st.write("Check the current weather for any city!")

# ==============================
# Container: User Input
# ==============================
with st.container():
    city = st.text_input("Enter a city name:", "Atlanta")
    st.write(f"Fetching weather for: **{city}**")

# ==============================
# Container: Current Weather
# ==============================
with st.container():
    weather_api_key = "c4845ede15da045c5798fad3028014bf"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api_key}&units=metric"
    response = requests.get(url)
    data = response.json()

    if response.status_code == 200:
        temp = data['main']['temp']
        weather_desc = data['weather'][0]['description']

        col1, col2 = st.columns(2)
        col1.metric("🌡 Temperature (°C)", f"{temp}")
        col2.metric("☁ Weather", weather_desc)
    else:
        st.error("City not found. Please enter a valid city.")
        st.stop()

# ==============================
# Container: User Choice Display
# ==============================
with st.container():
    option = st.selectbox("Choose data to display:", ["Temperature", "Weather Description"])
    if option == "Temperature":
        st.write(f"Temperature in {city}: {temp}°C")
    else:
        st.write(f"Weather in {city}: {weather_desc}")

# ==============================
# LLM User Inputs
# ==============================
summary_style = st.selectbox(
    "Choose AI summary style:",
    ["Casual", "Professional", "Bullet Summary"]
)

summary_focus = st.selectbox(
    "Choose AI focus:",
    ["General weather", "Travel advice", "Outdoor activities"]
)

# ==============================
# Container: 5-Day Forecast + Phase 3 Summary
# ==============================
with st.container():
    forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={weather_api_key}&units=metric"
    forecast_response = requests.get(forecast_url)
    forecast_data = forecast_response.json()

    if forecast_response.status_code == 200:
        dates, temps = [], []

        for item in forecast_data['list']:
            date_text = item['dt_txt'].split()[0]
            temp_val = item['main']['temp']

            if date_text not in dates:
                dates.append(date_text)
                temps.append(temp_val)
            else:
                index = dates.index(date_text)
                temps[index] = (temps[index] + temp_val) / 2

        # --- Phase 3: Build Gemini Prompt ---
        prompt = f"""
Write a {summary_style} weather summary focused on {summary_focus}
for the city of {city} using the following 5-day forecast data:
"""
        for d, t in zip(dates, temps):
            prompt += f"Date: {d}, Average Temp: {t:.1f}°C\n"

        # --- Plot Forecast Chart ---
        plt.figure(figsize=(8, 4))
        plt.plot(dates, temps, marker='o')
        plt.title(f"5-Day Temperature Forecast for {city}")
        plt.xlabel("Date")
        plt.ylabel("Temperature (°C)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(plt)

        # --- Phase 3: AI Summary ---
        model = genai.GenerativeModel("gemini-pro")
        response_ai = model.generate_content(prompt)

        st.subheader("🤖 AI Weather Summary")
        st.write(response_ai.text)

    else:
        st.warning("Could not fetch forecast data.")

# ==============================
# Phase 4: Chatbot
# ==============================
st.markdown("## 🤖 Weather Chatbot")

# Initialize chat history
if "chat" not in st.session_state:
    st.session_state.chat = []

# User question input
user_message = st.text_input("Ask a question about the weather:")

# Display chat messages
for msg in st.session_state.chat:
    st.markdown(f"**You:** {msg['user']}")
    st.markdown(f"**AI:** {msg['ai']}")
    st.markdown("---")

# Generate AI reply if user asked a question
if user_message:
    weather_context = f"""
Current city: {city}
Temperature: {temp}°C
Conditions: {weather_desc}
"""
    prompt_chat = f"""
You are a helpful weather assistant chatbot.

Weather data:
{weather_context}

User question:
{user_message}
"""

    try:
        model = genai.GenerativeModel("gemini-pro")
        response_chat = model.generate_content(prompt_chat)
        ai_reply = response_chat.text

    except Exception:
        ai_reply = "⚠️ Sorry, the AI service is currently unavailable. Please try again later."

    # Save chat history
    st.session_state.chat.append({
        "user": user_message,
        "ai": ai_reply
    })

    st.experimental_rerun()

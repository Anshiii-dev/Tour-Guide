import streamlit as st
import requests

st.set_page_config(page_title="Tour Guide Planner", page_icon="🌍", layout="centered")

st.title("🌍 AI Tour Guide Planner")
st.write("Plan your trip with hotel and itinerary recommendations powered by LangGraph + Groq + Tavily!")

# User inputs
From=st.text_input("Enter the city From where you want to go:")
To = st.text_input("Enter the city you want to visit:", "")
days = st.number_input("Enter number of days:", min_value=1, max_value=30, value=3)
plan_type=st.text_input('Enter your budget:')
if st.button("Generate Plan"):
    if not To or  not From:
        st.warning("⚠️ Please enter a city name first.")
    else:
        with st.spinner("Planning your trip... ⏳"):
            try:
                # Call FastAPI backend
                response = requests.post(
                    "http://127.0.0.1:8000/plan",
                    json={"From":From ,"To":To, "days": days,'plan_type':plan_type}
                )

                if response.status_code == 200:
                    data = response.json()
                    st.success("Here’s your personalized travel plan:")
                    st.markdown(data["plan"])
                else:
                    st.error(f"Error {response.status_code}: {response.text}")

            except Exception as e:
                st.error(f"❌ Could not connect to API: {e}")

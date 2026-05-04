import streamlit as st
from datetime import datetime
import requests
import json
import os
import base64

API_KEY = "YOUR_API_KEY_HERE"
URL = "https://openrouter.ai/api/v1/chat/completions"
HISTORY_FILE = r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\Json data\data_energy.json"

st.set_page_config(
    page_title="NexCore",
    page_icon=r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\Pictures\nexcore.png",
    layout="centered",
)
st.title("NexCore Energy Management System AI")

def add_bg_from_local(image_file):
    with open(image_file, "rb") as file:
        encoded_string = base64.b64encode(file.read()).decode()
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{encoded_string}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

add_bg_from_local(r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\Pictures\back.PNG")

st.sidebar.title("AI configuration")

temperature = 0.7
model_name = "cognitivecomputations/dolphin-mistral-24b-venice-edition:free"

max_tokens = st.sidebar.number_input(
    "Max report length", min_value=1, max_value=5000, value=1000, step=50
)

position = st.sidebar.selectbox(
    "Select Report Position:",
    options=[
        "General warehouse",
        "Storage room",
        "BESS system",
        "Electrical room",
        "Conveyor Belt",
        "Lighting system",
        "Solar panels system",
        "HVAC system",
    ],
    index=0,
)
st.markdown(f"**Current Position:** {position}")

if not API_KEY:
    st.warning("API key not found!")
    st.stop()

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# --- Load/Save Chat History ---
def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception as e:
            st.error(f"⚠️ Failed to load chat history: {e}")

    default_prompt = {
        "role": "system",
        "content": (
            "You are an Emergency Management Simulation (EMS) assistant. "
            "Your task is to simulate emergency dispatch and energy monitoring operations "
            "by generating realistic, fictional data such as case numbers, energy usage, timestamps, "
            "unit codes, and sensor readings for various positions like warehouse, BESS room, electrical systems, and conveyor belts. "
            "Never include disclaimers or notes stating that the data is fictional or simulated."
        )
    }
    new_history = [default_prompt]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(new_history, f, ensure_ascii=False, indent=2)
    return new_history

def save_history(messages):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)

# --- Initialize session ---
if "messages" not in st.session_state:
    st.session_state.messages = load_history()
if "visible_messages" not in st.session_state:
    st.session_state.visible_messages = []
if "shown_images" not in st.session_state:
    st.session_state.shown_images = []  # keep all displayed images here

# --- Display chat history ---
for msg in st.session_state.visible_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
    if "time" in msg:
        st.caption(f"{msg['time']} • {position}")

# --- Display previously shown images ---
for img_data in st.session_state.shown_images:
    st.image(img_data["path"], caption=img_data["caption"], use_container_width=True)

# --- Chat Input ---
if prompt := st.chat_input("Type your energy report request or command:"):
    timestamp = datetime.now().strftime("%H:%M:%S")
    user_message = {
        "role": "user",
        "content": f"[{position}] {prompt}",
        "time": timestamp,
        "visible": True
    }
    st.session_state.messages.append(user_message)
    st.session_state.visible_messages.append(user_message)

    with st.chat_message("user"):
        st.markdown(f"**{prompt}**")
        st.caption(f"{timestamp} • {position}")

    shown_image = False
    if "display" in prompt.lower():
        image_mapping = {
            "solar": {
                "path": r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\Pictures\mái 2.jpg", 
                "caption": "Solar Panels System — Current layout and energy routing overview."
            },
            "storage": {
                "path": r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\Pictures\storage.jpg", 
                "caption": "Storage Room"
            },
            "bess": {
                "path": r"", 
                "caption": "BESS System"
            },
            "electrical": {
                "path": r"", 
                "caption": "Electrical Room"
            },
            "hvac": {
                "path": r"", 
                "caption": "HVAC system"
            },
            "graph of energy usage": {
                "path": r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\system_setup_nexcore\Screenshot 2025-10-11 145144.png", 
                "caption": f"Energy usage Graph • {timestamp} • {position}"
            },
            "conveyor": {
                "path": r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\Pictures\conveyor (3).jpg", 
                "caption": "Conveyor + chute system"
            },
            "overall warehouse": {
                "path": r"C:\Users\HP\OneDrive\Desktop\Academic & Jobs\Code & Projects\Pictures\warehouse.jpg", 
                "caption": "Overall warehouse diagram"
            },
        }
        for keyword, info in image_mapping.items():
            image_path = info["path"]
            if keyword in prompt.lower() and os.path.exists(image_path):
                with st.chat_message("assistant"):
                    st.markdown(f"Shown **{keyword.capitalize()} System Layout** for current inspection:")
                    st.image(image_path, caption=info["caption"], use_container_width=True)
                # Store in session for persistence
                st.session_state.shown_images.append({"path": image_path, "caption": info["caption"]})
                shown_image = True
                break
        if not shown_image:
            st.warning("⚠️ No matching image found for your command or image file missing.")

    if not shown_image:
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            data = {
                "model": model_name,
                "messages": st.session_state.messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": True
            }
            try:
                with requests.post(URL, headers=headers, json=data, stream=True, timeout=60) as response:
                    response.raise_for_status()
                    for line in response.iter_lines():
                        if line:
                            decoded = line.decode("utf-8")
                            if decoded.startswith("data: "):
                                chunk = decoded[6:]
                                if chunk == "[DONE]":
                                    break
                                try:
                                    json_data = json.loads(chunk)
                                    delta = json_data["choices"][0]["delta"].get("content", "")
                                    full_response += delta
                                    message_placeholder.markdown(full_response + "▌")
                                except json.JSONDecodeError:
                                    pass
                    message_placeholder.markdown(full_response)
            except Exception as e:
                st.error(f"Request failed: {e}")
                full_response = "Error getting response from OpenRouter."

        assistant_message = {
            "role": "assistant",
            "content": full_response,
            "time": datetime.now().strftime("%H:%M:%S"),
            "visible": True
        }
        st.session_state.messages.append(assistant_message)
        st.session_state.visible_messages.append(assistant_message)
        save_history(st.session_state.messages)

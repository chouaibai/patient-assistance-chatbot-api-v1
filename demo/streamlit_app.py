from __future__ import annotations

import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000/api/analyze"
API_VOICE_URL = "http://127.0.0.1:8000/api/analyze-voice"

EXAMPLES = {
    "French": "avez-vous amoxicilline 500mg ?",
    "Darija": "bghit 2 boites doliprane",
    "Arabic": "بغيت دواء للسخانة",
}


st.set_page_config(
    page_title="Arabic/Darija Patient Assistance Chatbot",
    layout="centered",
)

st.title("Arabic/Darija Patient Assistance Chatbot API")
st.caption("Rule-based NLP demo for structuring medication-related requests.")

if "text" not in st.session_state:
    st.session_state.text = EXAMPLES["Darija"]

cols = st.columns(len(EXAMPLES))
for index, (label, example) in enumerate(EXAMPLES.items()):
    with cols[index]:
        if st.button(label, use_container_width=True):
            st.session_state.text = example

text = st.text_area(
    "Patient request",
    key="text",
    height=120,
    placeholder="Example: bghit 2 boites doliprane",
)

st.write("---")
st.write("### Or use Voice")
audio_file = st.file_uploader("Upload an audio file", type=["wav", "mp3", "m4a", "ogg", "flac"])
audio_record = st.audio_input("Or record directly")

audio_value = audio_file if audio_file is not None else audio_record

if st.button("Analyze request", type="primary", use_container_width=True):
    if audio_value is not None:
        try:
            files = {"file": (audio_value.name, audio_value.getvalue(), audio_value.type)}
            response = requests.post(API_VOICE_URL, files=files, timeout=30)
            if response.status_code == 501:
                st.error("Voice feature is not installed on the server. Please check requirements-voice.txt")
            elif not response.ok:
                st.error(f"API Error ({response.status_code}): {response.text}")
            else:
                result = response.json()
                st.subheader("Structured JSON (Voice)")
                st.json(result)
                st.info(result.get("safety_notice", "This system does not provide medical advice."))
        except requests.RequestException as exc:
            st.error(f"Could not reach the API at {API_VOICE_URL}. Start FastAPI first. Details: {exc}")
    elif not text.strip():
        st.warning("Please enter a request first or record audio.")
    else:
        try:
            response = requests.post(API_URL, json={"text": text}, timeout=10)
            if not response.ok:
                st.error(f"API Error ({response.status_code}): {response.text}")
            else:
                result = response.json()
                st.subheader("Structured JSON")
                st.json(result)
                st.info(result.get("safety_notice", "This system does not provide medical advice."))
        except requests.RequestException as exc:
            st.error(f"Could not reach the API at {API_URL}. Start FastAPI first. Details: {exc}")

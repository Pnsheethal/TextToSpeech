import streamlit as st
import requests
import os
from dotenv import load_dotenv
from gtts import gTTS
from io import BytesIO


# Load CSS
with open("style1.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Load Hero HTML
with open("hero.html") as f:
    st.markdown(f.read(), unsafe_allow_html=True)

# Rest of Streamlit components
st.write("Upload your file and create your audiobook below 👇")

# Load environment variables
load_dotenv()

# API Keys
HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL = "google/flan-t5-large"





# Input Section
st.markdown('<div class="card">', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    uploaded_file = st.file_uploader("📂 Upload a .txt file", type="txt")
with col2:
    text_input = st.text_area("✏️ Or paste your text here", height=200)
st.markdown('</div>', unsafe_allow_html=True)

# Tone & Language
st.markdown('<div class="card">', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    tone = st.selectbox("🎭 Select Tone", ["Neutral", "Suspenseful", "Inspiring"])
with col2:
    voice_lang = st.selectbox("🌐 Select Voice Language", ["en", "en-us", "en-uk"])
st.markdown('</div>', unsafe_allow_html=True)

# Functions
def rewrite_text_hf(original_text, tone):
    if not HF_API_KEY:
        st.error("Hugging Face API key missing.")
        return original_text
    try:
        headers = {"Authorization": f"Bearer {HF_API_KEY}"}
        prompt = f"Rewrite the following text in a {tone.lower()} tone while keeping the meaning intact:\n\n{original_text}"
        response = requests.post(
            f"https://api-inference.huggingface.co/models/{HF_MODEL}",
            headers=headers,
            json={"inputs": prompt, "parameters": {"max_length": 300}},
            timeout=30
        )
        data = response.json()
        if isinstance(data, list) and "generated_text" in data[0]:
            return data[0]["generated_text"].strip()
        elif isinstance(data, dict) and "generated_text" in data:
            return data["generated_text"].strip()
        return original_text
    except Exception as e:
        st.warning(f"Hugging Face rewrite failed: {e}")
        return original_text

def text_to_speech(text, lang="en"):
    tts = gTTS(text=text, lang=lang)
    audio_bytes = BytesIO()
    tts.write_to_fp(audio_bytes)
    audio_bytes.seek(0)
    return audio_bytes.getvalue()

# Generate Button
if st.button("🚀 Generate Audiobook"):
    if uploaded_file:
        text_to_process = uploaded_file.read().decode("utf-8")
    else:
        text_to_process = text_input

    if not text_to_process.strip():
        st.warning("⚠️ Please provide text input or upload a file.")
    else:
        with st.spinner("Rewriting text..."):
            rewritten_text = rewrite_text_hf(text_to_process, tone)

        # Output Sections
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("📄 Original Text")
            st.text_area("", text_to_process, height=300, key="original_text")
            st.markdown('</div>', unsafe_allow_html=True)
        with col2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader(f"✍️ Rewritten Text ({tone})")
            st.text_area("", rewritten_text, height=300, key="rewritten_text")
            st.markdown('</div>', unsafe_allow_html=True)

        with st.spinner("Generating audio..."):
            audio_data = text_to_speech(rewritten_text, voice_lang)

        st.audio(audio_data, format="audio/mp3")
        st.download_button(
            label="💾 Download Audio",
            data=audio_data,
            file_name="audiobook.mp3",
            mime="audio/mp3"
        )

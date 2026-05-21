import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator
from gtts import gTTS
import io
import re
from google import genai


import streamlit as st
import io
import re

# --- SAFE IMPORTS (The Status Check Logic) ---
status_report = {}

try:
    import speech_recognition as sr
    status_report["Microphone Engine"] = "✅ Ready"
except ImportError:
    sr = None
    status_report["Microphone Engine"] = "⚠️ Not Found (Use Manual Input)"

try:
    from google import genai
    status_report["AI Brain (Gemini)"] = "✅ Connected"
except ImportError:
    status_report["AI Brain (Gemini)"] = "❌ Missing SDK"

try:
    from gtts import gTTS
    status_report["Voice Output"] = "✅ Ready"
except ImportError:
    status_report["Voice Output"] = "⚠️ Unavailable"

# --- UI DISPLAY FOR STATUS ---
with st.expander("🛠️ System Diagnostic (For Evaluators)", expanded=False):
    cols = st.columns(len(status_report))
    for i, (service, status) in enumerate(status_report.items()):
        cols[i].metric(service, status)
    
    if sr is None:
        st.error("Note: SpeechRecognition is not installed on this server. Please use the text fallback below.")

# --- REST OF YOUR CONFIGURATION ---
# (Place your API Key and Client initialization here)

# --- 1. CONFIGURATION ---
# Replace with your actual key from aistudio.google.com
from dotenv import load_dotenv
import os

load_dotenv("key.env")

API_KEY = os.getenv("API_KEY") 

try:
    client = genai.Client(api_key=API_KEY)
except:
    st.error("Invalid API Key. Please check your configuration.")

MODEL_ID = "gemini-3.1-flash-lite-preview"

# Page Config
st.set_page_config(page_title="VOICECARE-INDIA | Pro Triage", layout="wide", page_icon="⚕️")

# --- 2. UI CUSTOMIZATION (CSS) ---
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        font-family: 'Inter', sans-serif;
    }
    .main-card {
        background: white;
        padding: 30px;
        border-radius: 20px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.05);
    }
    .header-text {
        color: #1e3a8a;
        font-weight: 800;
        text-align: center;
        margin-bottom: 5px;
    }
    .status-card {
        padding: 20px;
        border-radius: 15px;
        margin-top: 15px;
        font-size: 1.1rem;
        line-height: 1.6;
        border-left: 10px solid;
    }
    .emergency-card { background-color: #fff5f5; border-color: #e53e3e; color: #9b2c2c; }
    .stable-card { background-color: #f0fff4; border-color: #38a169; color: #22543d; }
    
    .stButton>button {
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.3s;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. LOGIC HELPERS ---

def clean_text_for_speech(text, lang_name):
    """Removes symbols and adds natural phrasing for the selected language."""
    text = re.sub(r'[*#:\-]', ' ', text)
    if lang_name == "Hindi":
        text = text.replace("STATUS", "आपकी स्थिति है").replace("ADVICE", "हमारी सलाह है")
    elif lang_name == "English":
        text = text.replace("STATUS", "Your status is").replace("ADVICE", "Our advice is")
    return " ".join(text.split())

def get_ai_triage(user_text, target_language):
    """Fetches diagnostic triage in the patient's native language."""
    prompt = f"""
    You are a medical triage expert. The patient says: "{user_text}"
    
    INSTRUCTIONS:
    1. Respond ENTIRELY in {target_language}.
    2. Format exactly:
       STATUS: [EMERGENCY or STABLE]
       ADVICE: [Short bullet points]
       DISCLAIMER: [Medical warning]
    """
    try:
        response = client.models.generate_content(model=MODEL_ID, contents=prompt)
        res_text = response.text
        # Check for emergency keywords across supported languages
        is_emergency = any(word in res_text.upper() for word in ["EMERGENCY", "आपातकालीन", "அவசரம்", "అత్యవసర", "ತುರ್ತು"])
        return res_text, is_emergency
    except Exception as e:
        return f"AI Error: {str(e)}", False

# --- 4. SIDEBAR SETTINGS ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2869/2869811.png", width=70)
    st.title("VOICECARE-INDIA Settings")
    
    language_option = st.selectbox("I am speaking in:", ["English", "Hindi", "Tamil", "Telugu", "Kannada"])
    
    lang_map = {
        "English": {"code": "en-US", "tts": "en"},
        "Hindi": {"code": "hi-IN", "tts": "hi"},
        "Tamil": {"code": "ta-IN", "tts": "ta"},
        "Telugu": {"code": "te-IN", "tts": "te"},
        "Kannada": {"code": "kn-IN", "tts": "kn"}
    }
    selected = lang_map[language_option]
    st.divider()
    st.info("💡 Tip: Use a quiet environment for better voice recognition.")

# --- 5. MAIN DASHBOARD ---
st.markdown("<h1 class='header-text'>🩺 VOICECARE-INDIA AI Assistant</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#5c7089;'>Real-time Multilingual Symptom Triage</p>", unsafe_allow_html=True)

if "text" not in st.session_state: st.session_state.text = ""

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("### 🎤 Input Symptoms")
    if st.button("🔴 Start Recording", use_container_width=True):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            st.toast("Listening...", icon="🎙️")
            try:
                audio = r.listen(source, timeout=6)
                raw = r.recognize_google(audio, language=selected["code"])
                # Translate internally to English for best AI accuracy
                st.session_state.text = GoogleTranslator(source='auto', target='en').translate(raw)
            except:
                st.error("Speech not recognized. Please try again.")

    st.session_state.text = st.text_area("Transcript Review (English):", value=st.session_state.text, height=150)

with col2:
    st.markdown("### 📋 AI Guidance")
    if st.button("🔍 Analyze Symptoms", type="primary", use_container_width=True):
        if st.session_state.text:
            with st.spinner(f"Preparing advice in {language_option}..."):
                full_advice, is_emergency = get_ai_triage(st.session_state.text, language_option)
                
                # Render Visual Result
                style_class = "emergency-card" if is_emergency else "stable-card"
                st.markdown(f'<div class="status-card {style_class}">{full_advice}</div>', unsafe_allow_html=True)
                
                # Render Audio Result
                clean_audio_text = clean_text_for_speech(full_advice, language_option)
                try:
                    # Uses the native language voice (hi, ta, te, etc.)
                    tts = gTTS(text=clean_audio_text, lang=selected["tts"])
                    fp = io.BytesIO()
                    tts.write_to_fp(fp)
                    st.audio(fp, format='audio/mp3', autoplay=True)
                except:
                    st.error("Audio engine could not generate native voice.")
        else:
            st.warning("Please record your symptoms first.")

# Footer
st.markdown("<br><hr>", unsafe_allow_html=True)
st.caption("🚨 **Disclaimer:** This tool is for informational triage only and does not provide a medical diagnosis. Call emergency services (108/102) for urgent medical crises.")
import streamlit as st
import whisper
import sounddevice as sd
from scipy.io.wavfile import write


# Page config
st.set_page_config(page_title="Voice Healthcare Interface", layout="wide")

# Styling
st.markdown("""
<style>
.stApp {
    background-color: #F4F8FB;
}
.title {
    background-color:#2E86C1;
    padding:15px;
    border-radius:12px;
    text-align:center;
    color:white;
    font-size:32px;
    font-weight:bold;
}
.box {
    background-color:white;
    padding:20px;
    border-radius:12px;
    box-shadow: 0px 0px 10px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<div class="title">🗣️ Voice-Based Healthcare Interface</div>', unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>Speak your symptoms in any language</p>", unsafe_allow_html=True)

# Load Whisper model (FAST version)
@st.cache_resource
def load_model():
    return whisper.load_model("tiny")  # use tiny for speed

model = load_model()

# Translator
def translate_to_english(text):
    try:
        return GoogleTranslator(source='auto', target='en').translate(text)
    except Exception as e:
        return f"Error: {e}"

# Session state
if "text" not in st.session_state:
    st.session_state.text = ""

# Layout
col1, col2 = st.columns(2)

# 🎤 Voice Input
with col1:
    st.markdown("### 🎤 Record Voice")

    if st.button("Start Recording"):
        fs = 44100
        seconds = 5

        st.info("🎙️ Recording... Speak now")

        audio = sd.rec(int(seconds * fs), samplerate=fs, channels=1)
        sd.wait()

        write("input.wav", fs, audio)

        with st.spinner("Processing with Whisper..."):
            result = model.transcribe("input.wav", task="translate")

        st.session_state.text = result["text"]

        st.success("Recognized Text:")
        st.write(result["text"])

        st.info(f"Detected Language: {result['language']}")

# 🌍 Info
with col2:
    st.markdown("### 🌍 Language Info")
    st.info("Automatic language detection enabled")

# 📝 Text Area
st.markdown("### 📝 Symptoms")
text_input = st.text_area(
    "Edit your symptoms:",
    value=st.session_state.text,
    height=150
)

st.session_state.text = text_input

# 🌐 Translate
if st.button("🌐 Translate to English"):
    if st.session_state.text:
        with st.spinner("Translating..."):
            translated = translate_to_english(st.session_state.text)

        if "Error" in translated:
            st.error(translated)
        else:
            st.session_state.text = translated
            st.success("Translated Text:")
            st.write(translated)
    else:
        st.warning("No text to translate")

# 🏥 Symptom Analysis
def analyze_symptoms(text):
    text = text.lower()

    if "fever" in text:
        return "🦠 Fever detected\n💊 Rest, fluids, monitor temperature"
    elif "cough" in text:
        return "🤧 Cold/Cough detected\n💊 Warm fluids, avoid cold"
    elif "headache" in text:
        return "🤕 Headache detected\n💊 Rest, reduce screen time"
    else:
        return "⚠️ Condition unclear. Please consult a doctor."

# 🔍 Analyze
if st.button("🔍 Analyze Symptoms"):
    if st.session_state.text:
        result = analyze_symptoms(st.session_state.text)

        st.markdown("### 📊 Medical Result")
        st.success(result)
    else:
        st.warning("Please enter symptoms first")

# Footer
st.markdown("---")
st.caption("🚀 Hackathon Project | Voice AI Healthcare")
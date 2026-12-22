import io
import serial
import streamlit as st
from gtts import gTTS

PORT = "COM3"  # change to your ESP32 port

@st.cache_data
def alert_audio():
    messages = [("Warning! Gas leak detected.", "en"),
                ("எச்சரிக்கை! எரிவாயு கசிவு.", "ta"),
                ("चेतावनी! गैस रिसाव हो रहा है।", "hi")]
    buf = io.BytesIO()
    for text, lang in messages:
        gTTS(text, lang=lang).write_to_fp(buf)
    return buf.getvalue()

st.title("Safe Home AI")

if st.button("Start monitoring"):
    audio = alert_audio()
    status, level, voice = st.empty(), st.empty(), st.empty()
    was_leak = False
    with serial.Serial(PORT, 115200, timeout=2) as esp:
        while True:
            parts = esp.readline().decode(errors="ignore").strip().split(",")
            if len(parts) != 2:
                continue
            gas, state = parts
            leak = state == "LEAK"
            level.metric("Gas reading (raw)", gas)
            if leak:
                status.error("Gas leak detected!")
                if not was_leak:
                    voice.audio(audio, format="audio/mp3", autoplay=True)
            else:
                status.success("Safe")
                voice.empty()
            was_leak = leak

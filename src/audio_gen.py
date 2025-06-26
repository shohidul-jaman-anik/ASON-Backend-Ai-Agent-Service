# audio_gen.py
from gtts import gTTS
from io import BytesIO

def generate_audio_with_gemini(prompt: str) -> bytes:
    tts = gTTS(text=prompt)
    audio_bytes = BytesIO()
    tts.write_to_fp(audio_bytes)
    return audio_bytes.getvalue()

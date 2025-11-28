# voice_of_doctor.py
import os
import time
import logging
from gtts import gTTS

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def text_to_speech_gtts(text: str, out_dir: str = "tts_outputs") -> str:
    """
    Convert text -> mp3 using gTTS. Returns the filepath or empty string on failure.
    """
    try:
        os.makedirs(out_dir, exist_ok=True)
        safe_text = (text or "").strip()
        if not safe_text:
            safe_text = "I am sorry, I have nothing to say."

        filename = f"doctor_voice_{int(time.time()*1000)}.mp3"
        filepath = os.path.join(out_dir, filename)
        tts = gTTS(text=safe_text, lang="en", slow=False)
        tts.save(filepath)
        logging.info("Saved TTS to %s", filepath)
        return filepath
    except Exception as e:
        logging.exception("TTS generation failed")
        return ""

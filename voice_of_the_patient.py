# voice_of_the_patient.py
import os
import logging
from groq import Groq

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def transcribe_with_groq(audio_filepath: str, stt_model: str = "whisper-large-v3", api_key: str | None = None) -> str:
    """
    Transcribes a local audio file using Groq Whisper model.
    Returns transcription text or an error message string.
    """
    key = api_key or os.getenv("GROQ_API_KEY")
    if not key:
        raise ValueError("GROQ_API_KEY missing in environment")

    try:
        client = Groq(api_key=key)
        with open(audio_filepath, "rb") as f:
            # Groq client expects file-like object — using same pattern you used earlier
            result = client.audio.transcriptions.create(
                model=stt_model,
                file=f,
                language="en"
            )
        # result.text is expected; guard fallback
        return getattr(result, "text", "") or ""
    except Exception as e:
        logging.exception("STT failed")
        return f"[Transcription error: {e}]"

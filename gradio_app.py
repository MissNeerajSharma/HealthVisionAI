# gradio_app.py
from dotenv import load_dotenv
load_dotenv()

import os
import io
import time
import logging
from typing import List, Tuple

import gradio as gr

from safety import detect_emergency, append_medical_disclaimer
from voice_of_the_patient import transcribe_with_groq
from brain_of_the_doctor import encode_image_path, encode_image_bytes, analyze_image_with_query
from voice_of_doctor import text_to_speech_gtts

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

MODEL = os.getenv("DEFAULT_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")
GROQ_KEY = os.getenv("GROQ_API_KEY")

# CSS injection for Gradio 5.2: inject via an HTML element early in the layout
CSS = """
/* simple clean styling */
body { font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; }
.gradio-container { background: linear-gradient(180deg,#f8fbff 0%,#ffffff 100%); padding: 16px; }
.card { background: white; border-radius: 12px; padding: 14px; box-shadow: 0 6px 18px rgba(12, 20, 40, 0.06); }
.small-muted { font-size: 12px; color: #666; }
"""

# ---------------------
# Helpers
# ---------------------
def safe_transcribe(audio_filepath: str) -> str:
    if not audio_filepath:
        return ""
    return transcribe_with_groq(audio_filepath=audio_filepath, stt_model="whisper-large-v3", api_key=GROQ_KEY)

def safe_analyze_image(prompt: str, image_input, model: str = MODEL) -> str:
    """
    Accepts either filepath (str) or PIL image object.
    """
    try:
        if image_input is None:
            return "[No image provided]"
        if isinstance(image_input, str):

            encoded = encode_image_path(image_input)
        else:
            # image_input is PIL Image — convert to JPEG bytes
            buf = io.BytesIO()
            image_input.save(buf, format="JPEG")
            encoded = encode_image_bytes(buf.getvalue())
        return analyze_image_with_query(query=prompt, encoded_image=encoded, model=model, api_key=GROQ_KEY)
    except Exception as e:
        logging.exception("safe_analyze_image failed")
        return f"[Image analysis error: {e}]"

def generate_tts_and_return_path(text: str) -> str:
    path = text_to_speech_gtts(text)
    return path  # may be "" on failure

# ---------------------
# Gradio Handlers
# ---------------------
def voice_only_handler(audio_path: str, history: List[Tuple[str,str]]):
    user_text = safe_transcribe(audio_path)
    if not user_text:
        bot_text = "Sorry, I couldn't transcribe your audio. Try again."
        history = (history or []) + [(user_text or "(no transcript)", bot_text)]
        return history, bot_text, ""
    is_emergency, message = detect_emergency(user_text)
    if is_emergency:
        return (history or []) + [(user_text, message)], message, ""
    raw_llm = analyze_image_with_query(query=user_text, encoded_img="", model=MODEL, api_key=GROQ_KEY)  # text-only via same endpoint (works with text content)
    final = append_medical_disclaimer(raw_llm)
    audio = generate_tts_and_return_path(final)
    history = (history or []) + [(user_text, final)]
    return history, final, audio

def image_handler(image_input, text_query: str, history: List[Tuple[str,str]]):
    prompt = (text_query or "").strip() or "Please review the image and provide a concise medical impression."
    is_emergency, _ = detect_emergency(prompt)
    if is_emergency:
        msg = "Emergency detected in the input. Please seek immediate care."
        return (history or []) + [(prompt, msg)], msg, ""
    raw = safe_analyze_image(prompt, image_input, model=MODEL)
    final = append_medical_disclaimer(raw)
    audio = generate_tts_and_return_path(final)
    history = (history or []) + [(prompt, final)]
    return history, final, audio

def combined_handler(audio_path, image_input, history: List[Tuple[str,str]]):
    user_text = safe_transcribe(audio_path) if audio_path else ""
    prompt = user_text or "Please analyze this image and provide a short impression."
    is_emergency, em_msg = detect_emergency(prompt)
    if is_emergency:
        return (history or []) + [(prompt, em_msg)], em_msg, ""
    if image_input:
        raw = safe_analyze_image(prompt, image_input, model=MODEL)
    else:
        raw = analyze_image_with_query(query=prompt, encoded_img="", model=MODEL, api_key=GROQ_KEY)

    final = append_medical_disclaimer(raw)
    audio = generate_tts_and_return_path(final)
    history = (history or []) + [(prompt, final)]
    return history, final, audio

# ---------------------
# Build UI (Gradio 5.2 compatible)
# ---------------------
with gr.Blocks() as app:
    # Inject CSS
    gr.HTML(f"<style>{CSS}</style>")

    gr.Markdown("# 👨‍⚕️ AI Doctor — Voice + Vision")
    gr.Markdown("Voice-only, Image diagnosis, and Combined workflows. For demo/educational use only.")

    with gr.Tabs():
        # Voice-only tab
        with gr.TabItem("Voice Chat"):
            with gr.Row():
                with gr.Column(scale=1):
                    voice_input = gr.Audio(
                        type="filepath",
                        label="Record your voice",

                    )

                    voice_send = gr.Button("Send Voice")
                    clear_voice = gr.Button("Clear History")
                with gr.Column(scale=1):
                    voice_chat = gr.Chatbot()
                    voice_last_text = gr.Textbox(label="Last AI Reply (text)", interactive=False)
                    voice_last_audio = gr.Audio(label="Last AI Reply (audio)", type="filepath")

            voice_state = gr.State([])
            voice_send.click(voice_only_handler, inputs=[voice_input, voice_state], outputs=[voice_chat, voice_last_text, voice_last_audio])
            clear_voice.click(lambda: [], [], [voice_chat, voice_state])

        # Image diagnosis tab
        with gr.TabItem("Image Diagnosis"):
            with gr.Row():
                with gr.Column(scale=1):
                    image_upload = gr.Image(type="filepath", label="Upload image (face, rash, wound)")
                    image_text = gr.Textbox(label="Optional description or question", placeholder="e.g. 'I've had this for 2 days'")
                    image_analyze = gr.Button("Analyze Image")
                    clear_image = gr.Button("Clear History")
                with gr.Column(scale=1):
                    image_chat = gr.Chatbot()
                    image_last_text = gr.Textbox(label="AI Diagnosis (text)", interactive=False)
                    image_last_audio = gr.Audio(label="AI Diagnosis (audio)", type="filepath")

            image_state = gr.State([])
            image_analyze.click(image_handler, inputs=[image_upload, image_text, image_state], outputs=[image_chat, image_last_text, image_last_audio])
            clear_image.click(lambda: [], [], [image_chat, image_state])

        # Combined tab
        with gr.TabItem("Combined (voice + image)"):
            with gr.Row():
                with gr.Column(scale=1):
                    comb_audio = gr.Audio( type="filepath", label="Optional: record your voice")
                    comb_image = gr.Image(type="filepath", label="Optional: upload image")
                    comb_run = gr.Button("Run Combined")
                    comb_clear = gr.Button("Clear History")
                with gr.Column(scale=1):
                    comb_chat = gr.Chatbot()
                    comb_last_text = gr.Textbox(label="AI Reply (text)", interactive=False)
                    comb_last_audio = gr.Audio(label="AI Reply (audio)", type="filepath")

            comb_state = gr.State([])
            comb_run.click(combined_handler, inputs=[comb_audio, comb_image, comb_state], outputs=[comb_chat, comb_last_text, comb_last_audio])
            comb_clear.click(lambda: [], [], [comb_chat, comb_state])

    gr.Markdown("---")
    gr.Markdown("**Notes:** This application is for demo/educational purposes only. It is not a replacement for professional medical care.")

# Launch
if __name__ == "__main__":
    # If you want to expose host/port, adjust launch() args
    app.launch(debug=True)

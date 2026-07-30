# VoiceImageChatbot

A Gradio-based multimodal medical demo that lets users interact with an AI assistant through voice, images, or both. The app transcribes spoken input, optionally analyzes uploaded images, and returns a text response with audio playback.

## Features

- Voice-only chat using speech-to-text and text-to-speech
- Image diagnosis workflow for uploaded medical-style images
- Combined voice + image analysis
- Basic emergency keyword detection and medical disclaimer injection
- Simple Gradio web interface with chat history and audio output

## Project Structure

- [gradio_app.py](gradio_app.py) – main Gradio UI and handlers
- [brain_of_the_doctor.py](brain_of_the_doctor.py) – image encoding and LLM-based image/text analysis
- [voice_of_the_patient.py](voice_of_the_patient.py) – speech transcription workflow
- [voice_of_doctor.py](voice_of_doctor.py) – text-to-speech generation
- [safety.py](safety.py) – emergency detection and disclaimer helpers
- [requirements.txt](requirements.txt) – Python dependencies

## Requirements

- Python 3.10+
- A Groq API key
- Optional: microphone access for voice input

## Installation

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd VoiceImageChatbot
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root with your API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   DEFAULT_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
   ```

## Running the App

Start the Gradio app:

```bash
python gradio_app.py
```

Then open the local URL shown in the terminal, typically:

```text
http://127.0.0.1:7860/
```

## Usage

- Open the Voice Chat tab to speak and receive an AI response.
- Use Image Diagnosis to upload an image and ask a question or provide context.
- Use Combined to analyze both voice and image inputs together.

## Notes

This project is intended for demo and educational purposes only. It is not a substitute for professional medical advice or diagnosis.

## License

This project does not currently include a license file. Add one if you plan to distribute or publish it publicly.

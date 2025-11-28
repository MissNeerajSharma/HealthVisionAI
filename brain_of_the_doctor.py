# brain_of_the_doctor.py
import os
import base64
import logging
from groq import Groq

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

import base64
import mimetypes
from groq import Groq

client = os.environ.get("GROQ_API_KEY")

def encode_image_path(image_path):
    mime, _ = mimetypes.guess_type(image_path)
    if mime is None:
        mime = "image/jpeg"

    with open(image_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")

    return f"data:{mime};base64,{data}"


def encode_image_bytes(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")

def analyze_image_with_query(query, encoded_image, model):
    try:
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": query},
                    {"type": "input_image", "image_url": encoded_image}
                ]
            }
        ]

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.2
        )

        return response.choices[0].message.content

    except Exception as e:
        print("ERROR - Image LLM call failed")
        print(e)
        return "Doctor faced an issue analyzing the image."

if __name__ == "__main__":
    image_path = "acne.jpg"
    query = "Is there something wrong with my face?"
    model = "meta-llama/llama-4-scout-17b-16e-instruct"

    encoded_img = encode_image_path(image_path)
    analyze_image_with_query(query, model, encoded_img)
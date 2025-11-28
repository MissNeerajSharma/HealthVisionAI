# safety.py
import re
from typing import Tuple

# Very basic emergency detection patterns
EMERGENCY_PATTERNS = [
    r"\b(suicide|kill myself|self[- ]harm|overdose)\b",
    r"\b(chest pain|shortness of breath|loss of consciousness|unconscious)\b",
    r"\b(severe bleeding|broken bone|fracture|stroke|heart attack)\b",
    r"\b(poisoning|ingested.*(poison|toxin))\b",
]

def detect_emergency(text: str) -> Tuple[bool, str]:
    """
    Returns (is_emergency: bool, message: str).
    If emergency detected returns (True, emergency_message).
    Otherwise returns (False, cleaned_text).
    """
    t = (text or "").lower()
    for p in EMERGENCY_PATTERNS:
        if re.search(p, t):
            return True, (
                "I detect an emergency in your message. "
                "If this is life-threatening or urgent, call your local emergency services or go to the nearest emergency department now."
            )
    return False, text

def append_medical_disclaimer(answer: str) -> str:
    disclaimer = (
        "\n\nDisclaimer: This information is for educational purposes only and is not a medical diagnosis. "
        "Consult a qualified healthcare professional for a definitive diagnosis and treatment."
    )
    if not answer:
        return "Sorry — I couldn't get an answer from the model right now." + disclaimer
    if "Disclaimer:" in answer or "not a medical" in answer:
        return answer
    return answer.strip() + disclaimer

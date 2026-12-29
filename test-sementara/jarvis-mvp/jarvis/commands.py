import re
from difflib import SequenceMatcher

from jarvis.gemini import api_key, ask_gemini

ME = {"gua", "gue", "gwa", "guwa", "gw", "saya", "aku"}
GREETINGS = {"halo", "hallo", "helo", "hello", "hai", "hei"}


def _is_jarvis(word: str) -> bool:
    # Whisper may spell the name as "jarfis" or "jervis".
    return SequenceMatcher(None, word, "jarvis").ratio() >= 0.8


def handle_command(text: str) -> str:
    words = re.sub(r"[^\w\s]", " ", text.casefold()).split()
    words = ["jarvis" if _is_jarvis(word) else word for word in words]
    pairs = list(zip(words, words[1:]))
    # "siapa gua" and "gua siapa" are the same question.
    asked = {b if a == "siapa" else a for a, b in pairs if "siapa" in (a, b)}
    if asked & ME:
        return "Anda adalah Ibnu, Master."
    if any(a in GREETINGS and b == "jarvis" for a, b in pairs):
        return "Halo Master, saya siap membantu."
    if asked & {"kamu", "jarvis"}:
        return "Saya Jarvis, asisten pribadi Anda."
    if words and api_key():
        return ask_gemini(text)
    return "Maaf Master, perintah belum dikenali."

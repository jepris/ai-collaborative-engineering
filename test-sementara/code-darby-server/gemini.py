"""Gemini answers for anything the fixed commands do not cover."""
import json
import os
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

# shortcut: Google retires models regularly, change this when requests start returning 404.
MODEL = "gemini-3.8-flash"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/"
PROMPT = (
    "Kamu Jarvis, asisten pribadi. Panggil pengguna Master. Jawab dalam Bahasa Indonesia, "
    "paling banyak tiga kalimat, teks biasa tanpa Markdown karena jawaban bisa dibacakan. "
    "Kamu tidak bisa membuka internet atau mengendalikan komputer; katakan jika tidak tahu. "
    "Waktu Master sekarang: "
)
# Servers usually run on UTC, so the clock given to Gemini names its zone.
TIMEZONE = ZoneInfo("Asia/Jakarta")


def api_key() -> str:
    return os.getenv("GEMINI_API_KEY", "").strip()


# shortcut: each question stands alone, add history when follow-up questions are needed.
def ask_gemini(text: str) -> str:
    body = {
        "systemInstruction": {"parts": [{"text": PROMPT + datetime.now(TIMEZONE).strftime("%Y-%m-%d %H:%M")}]},
        "contents": [{"role": "user", "parts": [{"text": text}]}],
    }
    request = urllib.request.Request(
        f"{API_URL}{MODEL}:generateContent",
        data=json.dumps(body).encode(),
        # Key goes in a header, not the URL, so it cannot end up in logged URLs.
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key()},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            return "Maaf Master, batas pemakaian Gemini tercapai. Coba lagi nanti."
        if exc.code in (400, 401, 403):
            return "Maaf Master, Gemini menolak permintaan. Periksa GEMINI_API_KEY di file .env."
        return f"Maaf Master, Gemini sedang bermasalah. Kode {exc.code}."
    except (OSError, ValueError):
        return "Maaf Master, Gemini tidak bisa dihubungi. Periksa koneksi internet."
    parts = ((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
    answer = "".join(part.get("text", "") for part in parts if not part.get("thought")).strip()
    return answer or "Maaf Master, Gemini tidak memberi jawaban."

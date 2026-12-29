"""Voice notes on a Linux server: Whisper for listening, espeak-ng and ffmpeg for speaking."""
import subprocess
from pathlib import Path

import numpy as np

MODEL_CACHE = Path(__file__).resolve().parent / "models"
_model = None


def _run(command: list, text: str = "") -> bytes:
    try:
        return subprocess.run([str(part) for part in command], input=text.encode(), check=True,
                              capture_output=True, timeout=90).stdout
    except FileNotFoundError as exc:
        raise RuntimeError(f"{command[0]} belum terpasang. Jalankan: sudo apt install ffmpeg espeak-ng") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"{command[0]} gagal: " + exc.stderr.decode(errors="replace")[-500:]) from exc


def transcribe_voice(source: Path) -> str:
    global _model
    if _model is None:
        # Loaded on the first voice note, so a text-only bot fits on a 1 GB server.
        from faster_whisper import WhisperModel
        _model = WhisperModel("small", device="cpu", compute_type="int8", download_root=str(MODEL_CACHE))
    # Decoded by ffmpeg: faster-whisper's own decoder breaks with newer PyAV releases.
    pcm = _run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", source,
                "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
    samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    segments, _ = _model.transcribe(samples, language="id", beam_size=3, vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments).strip()


def make_voice(text: str, wav_path: Path, ogg_path: Path) -> None:
    _run(["espeak-ng", "-v", "id", "-s", "150", "-w", wav_path, "--stdin"], text)
    _run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", wav_path,
          "-c:a", "libopus", "-b:a", "32k", "-application", "voip", ogg_path])

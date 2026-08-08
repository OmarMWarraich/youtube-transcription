"""Quick test of the audio + faster-whisper pipeline on a 5-minute clip."""

import os
import tempfile
from pathlib import Path

import yt_dlp
from faster_whisper import WhisperModel

URL = "https://www.youtube.com/watch?v=XMnRj4ooYz8"
SECTION = "*0:00:00-0:05:00"  # first 5 minutes
MODEL = "large-v3-turbo"

with tempfile.TemporaryDirectory() as tmpdir:
    outtmpl = Path(tmpdir) / "%(id)s.%(ext)s"
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": str(outtmpl),
        "download_sections": [SECTION],
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "128",
            }
        ],
        "quiet": False,
        "no_warnings": False,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(URL, download=True)
        video_id = info.get("id", "audio")
        audio_path = Path(tmpdir) / f"{video_id}.mp3"

    print(f"\nAudio path: {audio_path}")
    print(f"Audio exists: {audio_path.exists()}")
    print(f"Audio size: {audio_path.stat().st_size / 1024 / 1024:.2f} MB")

    print(f"\nLoading model: {MODEL}")
    model = WhisperModel(MODEL, device="cpu", compute_type="float16")

    print("Transcribing 5-minute clip...")
    segments, info_obj = model.transcribe(str(audio_path), beam_size=5, language="en")

    texts = []
    for seg in segments:
        texts.append(seg.text.strip())
        print(f"[{seg.start:.2f}s -> {seg.end:.2f}s] {seg.text.strip()}")

    print(f"\n--- Sample transcript (first 300 chars) ---")
    print(" ".join(texts)[:300])

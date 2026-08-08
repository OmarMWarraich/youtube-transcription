"""Audio download and extraction via yt-dlp."""

import os
import tempfile
from pathlib import Path
from typing import Optional

import yt_dlp


def download_audio(
    url: str,
    output_dir: Optional[Path] = None,
    quality: str = "128",
) -> Path:
    """
    Download the best audio stream for a YouTube URL and convert it to MP3.

    Returns the path to the resulting MP3 file.
    """
    if output_dir is None:
        # Use a persistent workspace directory rather than the system temp
        # directory so long-running transcriptions don't lose their audio
        # if the OS cleans up temp files mid-run.
        output_dir = Path.cwd() / "downloads"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    outtmpl = str(output_dir / "%(id)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": quality,
            }
        ],
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info.get("id", "audio")
        audio_path = output_dir / f"{video_id}.mp3"

    return Path(audio_path)

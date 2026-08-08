"""Automatic speech recognition with faster-whisper."""

import os
from pathlib import Path
from typing import Iterable, Optional

from faster_whisper import WhisperModel


def load_model(
    model_size: Optional[str] = None,
    device: Optional[str] = None,
    compute_type: Optional[str] = None,
) -> WhisperModel:
    """Load a faster-whisper model, using env vars for defaults."""
    model_size = model_size or os.getenv("WHISPER_MODEL", "large-v3-turbo")
    device = device or os.getenv("WHISPER_DEVICE", "cpu")
    # int8 is the safe default for CPU; float16 is not supported by the CPU backend.
    compute_type = compute_type or os.getenv("WHISPER_COMPUTE_TYPE", "int8")
    return WhisperModel(model_size, device=device, compute_type=compute_type)


def transcribe(
    audio_path: Path,
    model: Optional[WhisperModel] = None,
    language: Optional[str] = None,
    beam_size: int = 5,
    word_timestamps: bool = False,
) -> Iterable[dict]:
    """
    Transcribe an audio file with faster-whisper.

    Yields segment dicts with keys: text, start, end, confidence (avg logprob).
    """
    if model is None:
        model = load_model()

    if language is None:
        language = os.getenv("DEFAULT_LANGUAGE")

    segments, info = model.transcribe(
        str(audio_path),
        beam_size=beam_size,
        language=language or None,
        word_timestamps=word_timestamps,
    )

    for segment in segments:
        yield {
            "text": segment.text.strip(),
            "start": segment.start,
            "end": segment.end,
            "confidence": segment.avg_logprob,
        }

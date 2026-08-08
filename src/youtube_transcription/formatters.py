"""Output formatters for transcripts."""

from abc import ABC, abstractmethod
from typing import Iterable


class Formatter(ABC):
    """Abstract base for transcript formatters."""

    @abstractmethod
    def format(self, segments: Iterable[dict]) -> str:
        """Render segments as a string."""
        ...


class TextFormatter(Formatter):
    def format(self, segments: Iterable[dict]) -> str:
        return " ".join(seg["text"].strip() for seg in segments)


class SRTFormatter(Formatter):
    def format(self, segments: Iterable[dict]) -> str:
        lines = []
        for i, seg in enumerate(segments, start=1):
            lines.append(str(i))
            lines.append(f"{_srt_time(seg['start'])} --> {_srt_time(seg['end'])}")
            lines.append(seg["text"].strip())
            lines.append("")
        return "\n".join(lines).strip()


class WebVTTFormatter(Formatter):
    def format(self, segments: Iterable[dict]) -> str:
        lines = ["WEBVTT", ""]
        for seg in segments:
            lines.append(f"{_vtt_time(seg['start'])} --> {_vtt_time(seg['end'])}")
            lines.append(seg["text"].strip())
            lines.append("")
        return "\n".join(lines).strip()


class JSONFormatter(Formatter):
    def format(self, segments: Iterable[dict]) -> str:
        import json

        return json.dumps(list(segments), indent=2, ensure_ascii=False)


def _srt_time(seconds: float) -> str:
    ms = int(round((seconds % 1) * 1000))
    s = int(seconds) % 60
    m = (int(seconds) // 60) % 60
    h = int(seconds) // 3600
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _vtt_time(seconds: float) -> str:
    ms = int(round((seconds % 1) * 1000))
    s = int(seconds) % 60
    m = (int(seconds) // 60) % 60
    h = int(seconds) // 3600
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


FORMATTERS = {
    "txt": TextFormatter,
    "srt": SRTFormatter,
    "vtt": WebVTTFormatter,
    "json": JSONFormatter,
}

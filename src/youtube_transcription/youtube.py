"""YouTube URL parsing and metadata helpers."""

import re
from urllib.parse import parse_qs, urlparse
from typing import Optional


def extract_video_id(url_or_id: str) -> str:
    """Extract an 11-character YouTube video ID from a URL or raw ID."""
    raw = url_or_id.strip()

    # Already a video ID?
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", raw):
        return raw

    parsed = urlparse(raw)

    # youtu.be/<id>
    if parsed.netloc in ("youtu.be", "www.youtu.be"):
        return parsed.path.strip("/").split("/")[0]

    # youtube.com/watch?v=<id> or /embed/<id>
    if parsed.netloc in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        if parsed.path.startswith("/embed/"):
            return parsed.path.split("/")[2]
        qs = parse_qs(parsed.query)
        if "v" in qs:
            return qs["v"][0]

    raise ValueError(f"Could not extract YouTube video ID from: {url_or_id}")

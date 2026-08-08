"""Caption fetching via youtube-transcript-api."""

from typing import Optional

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, VideoUnavailable


def fetch_captions(
    video_id: str,
    languages: Optional[list[str]] = None,
) -> Optional[list[dict]]:
    """
    Fetch existing captions for a YouTube video.

    Returns a list of segment dicts with keys: text, start, end, duration.
    Returns None if captions are unavailable.
    """
    if languages is None:
        languages = ["en"]

    try:
        ytt = YouTubeTranscriptApi()
        transcript = ytt.fetch(video_id, languages=languages)
    except (TranscriptsDisabled, VideoUnavailable):
        return None

    return [
        {
            "text": snippet.text,
            "start": snippet.start,
            "end": snippet.start + snippet.duration,
            "duration": snippet.duration,
        }
        for snippet in transcript
    ]

"""Click-based CLI for youtube-transcription."""

import os
import sys
from pathlib import Path
from typing import Iterable

import click
from dotenv import load_dotenv

from .youtube import extract_video_id
from .captions import fetch_captions
from .audio import download_audio
from .asr import load_model, transcribe
from .formatters import FORMATTERS

load_dotenv()


@click.command()
@click.argument("input_url")
@click.option("-o", "--output", type=click.Path(), help="Output file (default: stdout)")
@click.option(
    "-f",
    "--format",
    "output_format",
    type=click.Choice(["txt", "srt", "vtt", "json"], case_sensitive=False),
    default="txt",
    show_default=True,
    help="Output format",
)
@click.option(
    "-m",
    "--mode",
    type=click.Choice(["auto", "captions", "audio"], case_sensitive=False),
    default="auto",
    show_default=True,
    help="Transcription strategy",
)
@click.option(
    "--model",
    "model_name",
    type=click.Choice(
        ["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo", "distil-large-v3"],
        case_sensitive=False,
    ),
    default=None,
    help="Whisper model size",
)
@click.option("--language", default=None, help="Force language; auto-detect if omitted")
@click.option("--keep-audio", is_flag=True, help="Do not delete downloaded audio")
@click.option(
    "--use-official-api",
    is_flag=True,
    help="[Future] Prefer YouTube Data API captions over unofficial API",
)
def main(
    input_url: str,
    output: str | None,
    output_format: str,
    mode: str,
    model_name: str | None,
    language: str | None,
    keep_audio: bool,
    use_official_api: bool,
):
    """Fetch or generate a transcript for a YouTube video."""
    try:
        video_id = extract_video_id(input_url)
    except ValueError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)

    url = f"https://www.youtube.com/watch?v={video_id}"
    segments: Iterable[dict] = []
    source = "unknown"

    # 1. Try captions first if auto or captions mode
    if mode in ("auto", "captions"):
        click.echo(f"Trying captions for {video_id}...", err=True)
        captions = fetch_captions(video_id, languages=[language] if language else ["en"])
        if captions:
            segments = captions
            source = "captions"
            click.echo("Captions found.", err=True)
        elif mode == "captions":
            click.echo("Error: captions not available and --mode captions was requested.", err=True)
            sys.exit(1)
        else:
            click.echo("No captions available; falling back to audio transcription.", err=True)

    # 2. Fallback to audio + ASR
    if source != "captions":
        click.echo("Downloading audio...", err=True)
        audio_path = download_audio(url)
        click.echo(f"Audio saved to {audio_path}", err=True)

        click.echo("Loading Whisper model...", err=True)
        model = load_model(model_size=model_name)

        click.echo("Transcribing audio...", err=True)
        # transcribe() returns a generator; it reads from the audio file only
        # when consumed, so we must not delete audio_path until formatting is
        # complete.
        segments = transcribe(
            audio_path,
            model=model,
            language=language,
        )
        source = "audio"

    # 3. Format and output
    formatter = FORMATTERS[output_format.lower()]()

    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if output_format.lower() == "txt":
            # Stream text output so long transcriptions save progress
            # incrementally instead of buffering everything in memory.
            click.echo(f"Streaming {source} transcript to {output}...", err=True)
            with output_path.open("w", encoding="utf-8") as f:
                for seg in segments:
                    f.write(seg["text"].strip())
                    f.write(" ")
                    f.flush()
        else:
            rendered = formatter.format(segments)
            output_path.write_text(rendered, encoding="utf-8")

        click.echo(f"Wrote {source} transcript to {output}", err=True)
    else:
        rendered = formatter.format(segments)
        click.echo(rendered)

    # Only delete the audio after the generator has been fully consumed.
    if source == "audio" and not keep_audio:
        try:
            audio_path.unlink()
            click.echo("Cleaned up downloaded audio.", err=True)
        except OSError:
            pass


if __name__ == "__main__":
    main()

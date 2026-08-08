# YouTube Transcription

A Python CLI tool that fetches or generates transcripts for YouTube videos. It tries the fast, free captions route first, then falls back to local Whisper speech recognition when captions are unavailable or insufficient.

---

## Features

- **Captions-first, audio fallback** — Uses `youtube-transcript-api` for existing captions; only downloads audio if needed.
- **Local ASR** — Transcribes audio with `faster-whisper` (CTranslate2 backend) — no external OpenAI API key required.
- **Multiple output formats** — Plain text, SRT, WebVTT, and JSON.
- **Configurable models** — Choose the Whisper model that fits your hardware and accuracy needs.
- **Environment-based config** — Keep model, device, and compute settings in a `.env` file.
- **Verbatim output** — Transcripts preserve the source wording; no summarization or rewriting.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Usage](#usage)
- [CLI options](#cli-options)
- [Output formats](#output-formats)
- [Configuration](#configuration)
- [Architecture](#architecture)
- [Model recommendations](#model-recommendations)
- [Troubleshooting](#troubleshooting)
- [Legal & ethical notes](#legal--ethical-notes)

---

## Prerequisites

- **Python 3.10+**
- **ffmpeg** — required by `yt-dlp` for audio extraction
- **deno** (recommended) — JavaScript runtime used by `yt-dlp` for robust YouTube extraction

On macOS with Homebrew:

```bash
brew install python ffmpeg deno
```

Verify:

```bash
python --version   # >= 3.10
ffmpeg -version
```

---

## Installation

1. Clone or open the project folder:

```bash
cd /Users/owa/code/youtube-transcription
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. (Optional) Copy the example environment file and edit as needed:

```bash
cp .env.example .env
```

---

## Quick start

Transcribe a video using the default `auto` mode (captions first, then audio):

```bash
python main.py "https://www.youtube.com/watch?v=XMnRj4ooYz8" \
  --output transcript.txt
```

Force local Whisper transcription:

```bash
python main.py "https://www.youtube.com/watch?v=XMnRj4ooYz8" \
  --mode audio \
  --model large-v3-turbo \
  --language en \
  --output transcript.txt
```

> **Note:** If you run `main.py` from the project root, set `PYTHONPATH=src` or install the package in editable mode. See [Running the CLI](#running-the-cli) below.

---

## Usage

### Running the CLI

The project layout keeps the source code under `src/youtube_transcription/` and the entry point in `main.py`. You can run it in either of these ways:

**Option A — set `PYTHONPATH`:**

```bash
source .venv/bin/activate
PYTHONPATH=src python main.py "https://www.youtube.com/watch?v=XMnRj4ooYz8"
```

**Option B — install in editable mode:**

```bash
source .venv/bin/activate
pip install -e .
python main.py "https://www.youtube.com/watch?v=XMnRj4ooYz8"
```

### Basic examples

```bash
# Captions-only mode
PYTHONPATH=src python main.py "XMnRj4ooYz8" --mode captions -o captions.txt

# Audio-only mode with a specific model
PYTHONPATH=src python main.py "XMnRj4ooYz8" \
  --mode audio \
  --model large-v3-turbo \
  --language en \
  -o audio_transcript.txt

# Subtitles (SRT) from captions
PYTHONPATH=src python main.py "XMnRj4ooYz8" --mode captions -f srt -o transcript.srt

# JSON output from audio
PYTHONPATH=src python main.py "XMnRj4ooYz8" --mode audio -f json -o transcript.json
```

---

## CLI options

```text
transcribe INPUT_URL [OPTIONS]

Options:
  -o, --output PATH              Output file (default: stdout)
  -f, --format {txt,srt,vtt,json}
                                 Output format (default: txt)
  -m, --mode {auto,captions,audio}
                                 Transcription strategy (default: auto)
  --model {tiny,base,small,medium,large-v3,large-v3-turbo,distil-large-v3}
                                 Whisper model size
  --language LANG                Force language; auto-detect if omitted
  --keep-audio                   Do not delete the downloaded audio file
  --use-official-api             [Future] Prefer YouTube Data API captions
  --help                         Show this message and exit.
```

| Option | Description |
|--------|-------------|
| `--mode auto` | Try captions first; fall back to audio + ASR if unavailable. |
| `--mode captions` | Only fetch captions; fail if none exist. |
| `--mode audio` | Always download audio and transcribe with Whisper. |
| `--model` | Whisper model to load. Defaults to the value in `.env` or `large-v3-turbo`. |
| `--language` | ISO language code, e.g. `en`, `es`, `de`. Auto-detected when omitted. |
| `--keep-audio` | Retain the downloaded MP3 in the `downloads/` directory. |

---

## Output formats

| Format | Extension | Best for |
|--------|-----------|----------|
| Plain text | `.txt` | Reading, LLM ingestion, full-text search |
| SRT | `.srt` | Video subtitles with timestamps |
| WebVTT | `.vtt` | HTML5 video captions |
| JSON | `.json` | Structured data: text, start, duration |

The text formatter streams output incrementally, which is useful for very long videos.

---

## Configuration

Create a `.env` file in the project root:

```bash
WHISPER_MODEL=large-v3-turbo
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
DEFAULT_LANGUAGE=en
YOUTUBE_PROXY_URL=
```

| Variable | Default | Description |
|----------|---------|-------------|
| `WHISPER_MODEL` | `large-v3-turbo` | Whisper model size. |
| `WHISPER_DEVICE` | `cpu` | Compute device: `cpu`, `cuda`, etc. |
| `WHISPER_COMPUTE_TYPE` | `int8` | Quantization: `int8` for CPU, `float16` for CUDA. |
| `DEFAULT_LANGUAGE` | `en` | Fallback language for captions and ASR. |
| `YOUTUBE_PROXY_URL` | (empty) | Optional proxy for YouTube requests. |

> **Important:** On CPU, use `WHISPER_COMPUTE_TYPE=int8`. `float16` is not supported by the CPU backend and will raise an error.

---

## Architecture

```text
src/youtube_transcription/
├── __init__.py      # Package version
├── cli.py           # Click CLI and orchestration
├── youtube.py       # YouTube URL parsing and metadata
├── captions.py      # Fetch existing captions
├── audio.py         # Download and convert audio with yt-dlp
├── asr.py           # faster-whisper model loading and transcription
└── formatters.py    # Text, SRT, WebVTT, and JSON formatters
```

Pipeline:

```text
User URL ──▶ parse video ID ──▶ captions API ──▶ found? ──▶ format & output
                                     │
                                     └──── not found ────▶ yt-dlp audio
                                                            │
                                                            ▼
                                                      faster-whisper ASR
                                                            │
                                                            ▼
                                                      format & output
```

---

## Model recommendations

Choose a Whisper model based on your hardware and quality needs:

| Model | Size | RAM | Speed | Best for |
|-------|------|-----|-------|----------|
| `tiny` | 39 M | ~1 GB | Fastest | Prototyping only |
| `base` | 74 M | ~1 GB | Very fast | Low-resource testing |
| `small` | 244 M | ~2 GB | Fast | Balanced speed/accuracy |
| `medium` | 769 M | ~5 GB | Moderate | Good accuracy |
| `large-v3` | 1.5 B | ~10 GB | Slow | Best multilingual accuracy |
| `large-v3-turbo` | 809 M | ~6 GB | Fast | Best speed/accuracy trade-off |
| `distil-large-v3` | 756 M | ~5 GB | Fast | English content |

For Apple Silicon Macs without a dedicated GPU, `large-v3-turbo` with `WHISPER_DEVICE=cpu` and `WHISPER_COMPUTE_TYPE=int8` is a practical default.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `No supported JavaScript runtime could be found` | `deno` or another JS runtime is missing. | `brew install deno` |
| `ffmpeg not found` | `ffmpeg` is not installed or not on `PATH`. | `brew install ffmpeg` |
| `Requested float16 compute type, but the target device or backend do not support...` | CPU does not support `float16`. | Set `WHISPER_COMPUTE_TYPE=int8` in `.env`. |
| `TranscriptsDisabled` / `VideoUnavailable` | Captions are disabled or the video is private. | Use `--mode audio` to fall back to ASR. |
| Very slow transcription | Large model on CPU or low memory. | Use a smaller model (`small`, `medium`, `distil-large-v3`) or enable GPU if available. |
| Download repeatedly stalls | YouTube rate limiting or temp-file cleanup. | The app now downloads to `downloads/` instead of system temp. Use `--keep-audio` to inspect the file. |

---

## Legal & ethical notes

- **YouTube Terms of Service:** Do not use this tool for bulk scraping, redistribution, or any purpose that violates YouTube's ToS.
- **Copyright:** Transcripts are derivative works of the original video. Do not publish them without permission.
- **Privacy:** Do not transcribe private or sensitive videos without consent.
- **Rate limits:** Add delays and use proxies if you plan to process many videos.

---

## Development

Run tests (when available):

```bash
pytest
```

Format and lint (when configured):

```bash
ruff check src tests
ruff format src tests
```

---

## License

This project is provided as a reference implementation. Ensure your usage complies with the licenses of `yt-dlp`, `youtube-transcript-api`, `faster-whisper`, and the videos you process.

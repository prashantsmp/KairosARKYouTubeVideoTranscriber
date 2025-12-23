# Kairos ARK YouTube Transcriber

A Streamlit app that fetches a YouTube video's transcript and summarizes it using a Kairos ARK agent with the Gemini connector.

## Features

- Extracts transcripts from YouTube videos
- Summarizes transcripts with Gemini via Kairos ARK
- Simple Streamlit UI with thumbnail preview

## Requirements

- Python 3.10+ (recommended)
- A Gemini API key

## Setup

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Add your API key in `.env`:

```bash
GEMINI_API_KEY=your_key_here
# Optional model override
GEMINI_MODEL=gemini-2.0-flash-lite
```

## Run

```bash
streamlit run app.py
```

## Notes

- If you hit quota limits, try a different model via `GEMINI_MODEL` or check your Gemini plan.
- If the transcript is unavailable for a video, the app will error on fetch.

## Project Structure

- `app.py` - Streamlit UI and Kairos ARK agent flow
- `requirements.txt` - Python dependencies
- `.env` - Local environment variables (not committed)

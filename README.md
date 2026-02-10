# Viral YouTube Clipper (Daily Autopilot)

This app runs once per day and:

1. Finds potentially viral YouTube videos by keyword and recency.
2. Downloads the best candidate.
3. Picks a short highlight window.
4. Creates a vertical clip with burned-in captions.
5. Uploads the clip to your YouTube channel.

> ⚠️ You must provide your own API credentials and ensure you have rights to reuse source videos.

## Features

- **Daily scheduling** (`run_daily.py`) with configurable run time.
- **Viral discovery** via YouTube Data API.
- **Download + subtitles** via `yt-dlp`.
- **Clip + captions** via `ffmpeg`.
- **Auto-upload** via YouTube API + OAuth.
- **State tracking** to avoid reposting the same source video.

## Requirements

- Python 3.10+
- `ffmpeg` available in PATH
- YouTube Data API key
- OAuth client credentials for YouTube uploads

Install:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Setup

Copy and edit env file:

```bash
cp .env.example .env
```

Required values:

- `YOUTUBE_API_KEY`: Data API key for searching videos.
- `YOUTUBE_CLIENT_SECRETS_FILE`: Path to OAuth client secret JSON.

Important optional knobs:

- `SEARCH_QUERY`: Query for viral sourcing.
- `CLIP_DURATION_SECONDS`: Length of output clip.
- `SCHEDULE_HOUR_UTC` / `SCHEDULE_MINUTE_UTC`: Daily runtime.
- `YOUTUBE_UPLOAD_PRIVACY`: `public`, `unlisted`, or `private`.
- `TOKEN_FILE`: where OAuth refresh token is persisted after first login.


## Quick start (do this exactly)

1. **Install system tools**
   - Ensure `ffmpeg` and `ffprobe` are installed and available in PATH.

2. **Create Python environment and install dependencies**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. **Create `.env`**

```bash
cp .env.example .env
```

Edit `.env` and set at minimum:
- `YOUTUBE_API_KEY`
- `YOUTUBE_CLIENT_SECRETS_FILE` (path to your OAuth client JSON)
- Optional: `YOUTUBE_UPLOAD_PRIVACY=private` for safe testing first.

4. **Run once to verify end-to-end**

```bash
python -m app.pipeline
```

On first upload, a browser OAuth consent flow opens and creates `TOKEN_FILE` (default: `data/token.json`).

5. **Run daily automation**

```bash
python run_daily.py
```

It runs immediately once at startup, then every day at `SCHEDULE_HOUR_UTC:SCHEDULE_MINUTE_UTC`.

6. **Keep it running continuously**
- Run this on a server/VPS or use a process manager (systemd, pm2, supervisord, docker restart policy).

## Run once (test)

```bash
python -m app.pipeline
```

## Run forever (daily)

```bash
python run_daily.py
```

## How highlighting works

The pipeline uses downloaded subtitle timings and picks the 45s window with the highest word density. If subtitles are unavailable, it falls back to the first 45 seconds.

## Legal / policy note

You are responsible for copyright/licensing compliance and YouTube policy compliance.

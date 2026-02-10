from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    youtube_api_key: str
    youtube_client_secrets_file: Path
    search_query: str
    search_lookback_days: int
    search_max_results: int
    clip_duration_seconds: int
    source_video_max_minutes: int
    youtube_upload_privacy: str
    schedule_hour_utc: int
    schedule_minute_utc: int
    work_dir: Path
    download_dir: Path
    output_dir: Path
    state_file: Path
    token_file: Path



def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    return int(raw) if raw is not None else default



def load_settings() -> Settings:
    work_dir = Path(os.getenv("WORK_DIR", "data"))
    download_dir = Path(os.getenv("DOWNLOAD_DIR", "downloads"))
    output_dir = Path(os.getenv("OUTPUT_DIR", "output"))
    state_file = Path(os.getenv("STATE_FILE", "data/state.json"))
    token_file = Path(os.getenv("TOKEN_FILE", "data/token.json"))

    return Settings(
        youtube_api_key=os.getenv("YOUTUBE_API_KEY", ""),
        youtube_client_secrets_file=Path(
            os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secret.json")
        ),
        search_query=os.getenv("SEARCH_QUERY", "gaming highlights"),
        search_lookback_days=_int_env("SEARCH_LOOKBACK_DAYS", 7),
        search_max_results=_int_env("SEARCH_MAX_RESULTS", 20),
        clip_duration_seconds=_int_env("CLIP_DURATION_SECONDS", 45),
        source_video_max_minutes=_int_env("SOURCE_VIDEO_MAX_MINUTES", 20),
        youtube_upload_privacy=os.getenv("YOUTUBE_UPLOAD_PRIVACY", "private"),
        schedule_hour_utc=_int_env("SCHEDULE_HOUR_UTC", 12),
        schedule_minute_utc=_int_env("SCHEDULE_MINUTE_UTC", 0),
        work_dir=work_dir,
        download_dir=download_dir,
        output_dir=output_dir,
        state_file=state_file,
        token_file=token_file,
    )

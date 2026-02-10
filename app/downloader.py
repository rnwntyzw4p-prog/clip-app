from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DownloadedVideo:
    video_file: Path
    subtitle_file: Path | None



def download_video_and_subtitles(video_id: str, output_dir: Path) -> DownloadedVideo:
    output_dir.mkdir(parents=True, exist_ok=True)
    base_path = output_dir / video_id

    cmd = [
        "yt-dlp",
        f"https://www.youtube.com/watch?v={video_id}",
        "-f",
        "mp4/bestvideo+bestaudio/best",
        "--merge-output-format",
        "mp4",
        "--write-auto-sub",
        "--sub-lang",
        "en.*",
        "--sub-format",
        "vtt",
        "-o",
        str(base_path) + ".%(ext)s",
    ]
    subprocess.run(cmd, check=True)

    videos = sorted(output_dir.glob(f"{video_id}*.mp4"))
    if not videos:
        raise FileNotFoundError(f"No downloaded video found for {video_id}")

    subtitles = sorted(output_dir.glob(f"{video_id}*.vtt"))
    subtitle = subtitles[0] if subtitles else None

    return DownloadedVideo(video_file=videos[0], subtitle_file=subtitle)

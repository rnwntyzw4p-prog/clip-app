from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path


TIMESTAMP_RE = re.compile(r"(\d\d):(\d\d):(\d\d\.\d\d\d)")


@dataclass
class CaptionSegment:
    start_seconds: float
    end_seconds: float
    text: str



def _to_seconds(ts: str) -> float:
    match = TIMESTAMP_RE.match(ts)
    if not match:
        raise ValueError(f"Unsupported timestamp: {ts}")
    hh, mm, ss = match.groups()
    return int(hh) * 3600 + int(mm) * 60 + float(ss)



def parse_vtt(vtt_file: Path) -> list[CaptionSegment]:
    segments: list[CaptionSegment] = []
    lines = vtt_file.read_text(errors="ignore").splitlines()

    idx = 0
    while idx < len(lines):
        line = lines[idx].strip()
        if "-->" not in line:
            idx += 1
            continue

        start_raw, end_raw = [p.strip() for p in line.split("-->")]
        start = _to_seconds(start_raw.split(" ")[0])
        end = _to_seconds(end_raw.split(" ")[0])

        idx += 1
        text_lines: list[str] = []
        while idx < len(lines) and lines[idx].strip():
            text_lines.append(lines[idx].strip())
            idx += 1

        text = " ".join(text_lines)
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            segments.append(CaptionSegment(start_seconds=start, end_seconds=end, text=text))

        idx += 1

    return segments



def choose_clip_window(
    segments: list[CaptionSegment],
    clip_duration_seconds: int,
    fallback_duration_seconds: int,
) -> tuple[int, int]:
    if not segments:
        return 0, fallback_duration_seconds

    max_end = max(s.end_seconds for s in segments)
    best_start = 0
    best_words = -1

    start = 0
    while start <= int(max_end):
        end = start + clip_duration_seconds
        words = sum(
            len(s.text.split())
            for s in segments
            if s.start_seconds < end and s.end_seconds > start
        )
        if words > best_words:
            best_words = words
            best_start = start
        start += 5

    return best_start, clip_duration_seconds



def get_video_duration_seconds(video_file: Path) -> int:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video_file),
    ]
    result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return max(int(float(result.stdout.strip() or "0")), 1)



def create_vertical_captioned_clip(
    input_video: Path,
    subtitle_file: Path | None,
    output_file: Path,
    start_seconds: int,
    duration_seconds: int,
) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)

    vf_parts = [
        "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)'",
        "scale=1080:1920",
    ]
    if subtitle_file:
        escaped = str(subtitle_file).replace("'", "\\'")
        vf_parts.append(f"subtitles='{escaped}'")

    vf = ",".join(vf_parts)

    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        str(start_seconds),
        "-i",
        str(input_video),
        "-t",
        str(duration_seconds),
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "23",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        str(output_file),
    ]
    subprocess.run(cmd, check=True)

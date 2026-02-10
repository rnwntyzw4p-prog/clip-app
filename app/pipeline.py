from __future__ import annotations

from app.clipping import (
    choose_clip_window,
    create_vertical_captioned_clip,
    get_video_duration_seconds,
    parse_vtt,
)
from app.config import load_settings
from app.downloader import download_video_and_subtitles
from app.state import load_state, save_state
from app.youtube_api import discover_viral_candidates, upload_video



def run_pipeline() -> None:
    settings = load_settings()

    settings.work_dir.mkdir(parents=True, exist_ok=True)
    settings.download_dir.mkdir(parents=True, exist_ok=True)
    settings.output_dir.mkdir(parents=True, exist_ok=True)

    if not settings.youtube_api_key:
        raise RuntimeError("YOUTUBE_API_KEY is required")

    state = load_state(settings.state_file)

    candidates = discover_viral_candidates(
        api_key=settings.youtube_api_key,
        query=settings.search_query,
        lookback_days=settings.search_lookback_days,
        max_results=settings.search_max_results,
    )

    candidate = next((c for c in candidates if c.video_id not in state.processed_video_ids), None)
    if not candidate:
        print("No fresh candidates found. Exiting.")
        return

    print(f"Selected source: {candidate.video_id} ({candidate.title})")

    downloaded = download_video_and_subtitles(candidate.video_id, settings.download_dir)
    total_duration = get_video_duration_seconds(downloaded.video_file)

    target_duration = min(
        settings.clip_duration_seconds,
        total_duration,
        settings.source_video_max_minutes * 60,
    )

    segments = parse_vtt(downloaded.subtitle_file) if downloaded.subtitle_file else []
    start_sec, _ = choose_clip_window(
        segments,
        clip_duration_seconds=target_duration,
        fallback_duration_seconds=target_duration,
    )

    output_file = settings.output_dir / f"{candidate.video_id}_short.mp4"
    create_vertical_captioned_clip(
        input_video=downloaded.video_file,
        subtitle_file=downloaded.subtitle_file,
        output_file=output_file,
        start_seconds=start_sec,
        duration_seconds=target_duration,
    )

    upload_response = upload_video(
        client_secrets_file=settings.youtube_client_secrets_file,
        token_file=settings.token_file,
        file_path=output_file,
        title=f"{candidate.title[:80]} #shorts",
        description=(
            f"Auto-generated short from: https://www.youtube.com/watch?v={candidate.video_id}\n"
            f"Source channel: {candidate.channel_title}"
        ),
        privacy_status=settings.youtube_upload_privacy,
    )

    uploaded_id = upload_response.get("id")
    print(f"Uploaded clip video id: {uploaded_id}")

    state.processed_video_ids.add(candidate.video_id)
    save_state(settings.state_file, state)


if __name__ == "__main__":
    run_pipeline()

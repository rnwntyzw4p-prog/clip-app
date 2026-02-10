from app.clipping import CaptionSegment, choose_clip_window


def test_choose_clip_window_prefers_dense_section() -> None:
    segments = [
        CaptionSegment(start_seconds=0, end_seconds=5, text="one two"),
        CaptionSegment(start_seconds=20, end_seconds=25, text="many words here now yes"),
        CaptionSegment(start_seconds=23, end_seconds=30, text="more words and more words"),
    ]

    start, duration = choose_clip_window(
        segments,
        clip_duration_seconds=10,
        fallback_duration_seconds=10,
    )

    assert 15 <= start <= 25
    assert duration == 10

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PipelineState:
    processed_video_ids: set[str]



def load_state(path: Path) -> PipelineState:
    if not path.exists():
        return PipelineState(processed_video_ids=set())

    payload = json.loads(path.read_text())
    return PipelineState(processed_video_ids=set(payload.get("processed_video_ids", [])))



def save_state(path: Path, state: PipelineState) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {"processed_video_ids": sorted(state.processed_video_ids)},
            indent=2,
        )
    )

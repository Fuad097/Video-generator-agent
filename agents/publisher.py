"""7. YouTube-a hazırla — metadata qur, təsdiqlə yüklə.

DİQQƏT: yükləmə insan təsdiqi (human-in-the-loop) tələb edir. Agent
heç vaxt istifadəçinin təsdiqi olmadan avtomatik publish etməməlidir.
"""
from __future__ import annotations

from core.state import VideoState


def publisher(state: VideoState) -> VideoState:
    title = state.get("title", "")

    # TODO: LLM ilə SEO başlıq/təsvir/teqlər + thumbnail yarat.
    metadata = {
        "title": title,
        "description": "",
        "tags": [],
        "thumbnail_path": "",
    }
    state["youtube_metadata"] = metadata

    # TODO: YouTube Data API v3 upload — YALNIZ istifadəçi təsdiqindən sonra.
    # Bu node default olaraq yalnız metadata hazırlayır, yükləmir.
    return state

"""7. YouTube-a hazırla — SEO metadata qur, təsdiqlə yüklə.

DİQQƏT: yükləmə insan təsdiqi (human-in-the-loop) tələb edir. Bu node
default olaraq YALNIZ metadata hazırlayır, heç nə yükləmir.
"""
from __future__ import annotations

from core.state import VideoState


def _tags_from(state: VideoState) -> list[str]:
    tags = []
    if state.get("genre"):
        tags.append(state["genre"])
    for scene in state.get("scenes", [])[:5]:
        first = (scene.get("narration", "").split() or [""])[0]
        if first:
            tags.append(first.lower().strip(".,!?"))
    return list(dict.fromkeys(tags))  # təkrarları at


def publisher(state: VideoState) -> VideoState:
    # TODO: SEO başlıq/təsvir üçün LLM çağır (llm_openai mövcud olduqda).
    description = (state.get("prompt", "") or "").strip()
    state["youtube_metadata"] = {
        "title": state.get("title", ""),
        "description": description,
        "tags": _tags_from(state),
        "thumbnail_path": "",
        "privacy_status": "private",  # təsdiqə qədər private
        "upload_pending_approval": True,
    }
    # TODO: YouTube Data API v3 upload — YALNIZ istifadəçi təsdiqindən sonra.
    return state

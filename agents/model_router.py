"""2. Ən uyğun modeli seç — səhnə analizinə görə model + xərc tier-i.

Moat + xərc nəzarəti: hərəkətli/dramatik açar səhnələr bahalı video modelinə
və "high" tier-ə, sakit təsviri səhnələr ucuz şəklə və "standard" tier-ə gedir.
"""
from __future__ import annotations

from core.analytics import get_video_threshold
from core.state import VideoState

# Hərəkət/dinamika siqnalları (AZ + EN) — video modeli üçün güclü işarə.
_MOTION = (
    "qaç", "uç", "düş", "hərəkət", "döyüş", "partla", "yıxıl", "sıçra",
    "run", "fly", "fall", "jump", "fight", "explode", "chase", "race",
)


def _motion_score(text: str) -> int:
    low = (text or "").lower()
    return sum(1 for w in _MOTION if w in low)


def _has_dialogue(text: str) -> bool:
    return any(q in (text or "") for q in ('"', "“", "«", "—"))


def _analyze(scene: dict, is_key: bool, video_threshold: int) -> tuple[str, str]:
    narration = scene.get("narration", "")
    score = _motion_score(narration)
    score += 1 if len(narration) > 160 else 0
    score += 1 if _has_dialogue(narration) else 0
    score += 1 if is_key else 0  # ilk/son səhnə həmişə vacibdir

    model = "video" if score >= video_threshold else "image"
    tier = "high" if (is_key or score >= 3) else "standard"
    return model, tier


def model_router(state: VideoState) -> VideoState:
    # Faza 4: kanalın retention datasından öyrənilmiş hədd (default 2).
    threshold = get_video_threshold(state.get("channel_id", ""))
    scenes = state.get("scenes", [])
    last = len(scenes) - 1
    for i, scene in enumerate(scenes):
        is_key = i == 0 or i == last
        scene["model"], scene["tier"] = _analyze(scene, is_key, threshold)
    return state

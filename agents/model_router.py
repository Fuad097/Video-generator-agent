"""2. Ən uyğun modeli seç — hər səhnə üçün keyfiyyət/xərc balansı.

Moat hissəsi: dramatik açar səhnələr bahalı video modelinə, sadə
keçidlər ucuz şəkil (Ken-Burns) yoluna yönəldilir.
"""
from __future__ import annotations

from core.state import VideoState


def _route(narration: str) -> str:
    # TODO: daha ağıllı siqnallar (uzunluq, hərəkət, dialoq, emosiya).
    # İlkin qayda: uzun/dramatik səhnə -> video modeli, qısa -> şəkil.
    return "video" if len(narration) > 160 else "image"


def model_router(state: VideoState) -> VideoState:
    for scene in state.get("scenes", []):
        scene["model"] = _route(scene.get("narration", ""))
    return state

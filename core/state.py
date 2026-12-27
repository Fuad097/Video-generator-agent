"""Mərkəzi pipeline vəziyyəti — bütün node-lar bunu oxuyur/yeniləyir."""
from __future__ import annotations

from typing import TypedDict


class Scene(TypedDict, total=False):
    index: int
    narration: str        # bu səhnənin danışıq mətni
    visual_prompt: str    # şəkil/video üçün prompt
    model: str            # model_router: "image" | "video"
    tier: str             # model_router: "standard" | "high" (xərc/keyfiyyət)
    characters: list[str]  # consistency: bu səhnədə görünən personajlar
    seed: int             # consistency: ardıcıllıq üçün sabit seed
    voice_id: str         # consistency: TTS səs identifikatoru
    image_path: str       # scene_generator çıxışı
    audio_path: str       # scene_generator çıxışı (TTS)
    clip_path: str        # assembler aralıq çıxışı


class VideoState(TypedDict, total=False):
    # --- giriş ---
    prompt: str
    channel_id: str
    job_id: str           # SaaS işi (CLI-də boş)

    # --- story_parser çıxışı ---
    title: str
    genre: str
    tone: str
    scenes: list[Scene]

    # --- assembler çıxışı ---
    final_video_path: str

    # --- publisher çıxışı ---
    youtube_metadata: dict  # {title, description, tags, thumbnail_path}

    # --- bookkeeping ---
    errors: list[str]


def new_state(prompt: str, channel_id: str) -> VideoState:
    return VideoState(
        prompt=prompt,
        channel_id=channel_id,
        scenes=[],
        errors=[],
    )

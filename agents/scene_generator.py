"""3. Səhnələri yarat — hər səhnə üçün vizual + səs."""
from __future__ import annotations

from core.state import VideoState


def scene_generator(state: VideoState) -> VideoState:
    # TODO: seçilmiş modelə görə core/providers çağır:
    #   - model == "image"  -> ImageProvider.generate(...)
    #   - model == "video"  -> VideoProvider.animate(...)
    #   - hər səhnə üçün TTSProvider.speak(narration, voice_id, ...)
    # Çıxış yollarını scene["image_path"] / ["clip_path"] / ["audio_path"]-a yaz.
    for scene in state.get("scenes", []):
        scene.setdefault("image_path", "")
        scene.setdefault("audio_path", "")
        scene.setdefault("clip_path", "")
    return state

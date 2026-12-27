"""3. Səhnələri yarat — hər səhnə üçün vizual (şəkil) + səs (TTS).

Provayderlər factory-dən gəlir: Faza 1-də açarsız placeholder-lər, sonra
pullu model provayderləri ilə əvəzlənir.
"""
from __future__ import annotations

from pathlib import Path

from core.config import settings
from core.state import VideoState
from core.providers.factory import get_image_provider, get_tts_provider


def scene_generator(state: VideoState) -> VideoState:
    channel = state.get("channel_id", "video")
    out_dir = Path(settings.output_dir) / channel / "scenes"
    out_dir.mkdir(parents=True, exist_ok=True)

    images = get_image_provider()
    tts = get_tts_provider()

    for scene in state.get("scenes", []):
        i = scene.get("index", 0)
        img_path = str(out_dir / f"scene_{i:03d}.png")
        aud_path = str(out_dir / f"scene_{i:03d}.wav")
        try:
            scene["image_path"] = images.generate(
                scene.get("visual_prompt", ""), scene.get("seed"), img_path
            )
            scene["audio_path"] = tts.speak(
                scene.get("narration", ""), scene.get("voice_id", ""), aud_path
            )
        except Exception as exc:
            state.setdefault("errors", []).append(f"scene {i} generation: {exc}")
    return state

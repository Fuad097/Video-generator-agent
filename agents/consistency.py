"""4. Personaj/stil ardıcıllığı — CharacterBible referanslarını tətbiq edir.

Layihənin əsas fərqləndiricisi. Hər vizual prompt-a kanalın stil
əlavəsi və personaj seed-ləri 'kilidlənir'.
"""
from __future__ import annotations

from pathlib import Path

from core.state import VideoState
from core.character_bible import CharacterBible


def _bible_path(channel_id: str) -> Path:
    return Path("channels") / channel_id / "bible.json"


def consistency(state: VideoState) -> VideoState:
    channel_id = state.get("channel_id", "")
    path = _bible_path(channel_id)
    if not path.exists():
        state.setdefault("errors", []).append(
            f"CharacterBible tapılmadı: {path}"
        )
        return state

    bible = CharacterBible.load(path)
    suffix = bible.style_suffix()
    seed = bible.characters[0].seed if bible.characters else None

    for scene in state.get("scenes", []):
        base = scene.get("visual_prompt", "")
        scene["visual_prompt"] = f"{base}. {suffix}".strip(". ")
        # TODO: seed-i generasiyaya ötür (scene_generator-dən əvvəl işləsə
        #       daha yaxşıdır — qraf sırasını buna uyğun qur).
    return state

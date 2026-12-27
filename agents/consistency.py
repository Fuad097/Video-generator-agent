"""4. Personaj/stil ardıcıllığı — CharacterBible referanslarını kilidləyir.

Layihənin əsas fərqləndiricisi. Hər səhnə üçün:
- görünən personajları aşkarla (ada görə),
- onların sabit təsvirini və seed-ini vizual prompt-a kilidlə,
- kanalın vizual stilini və TTS səsini tətbiq et.
Beləcə personaj və stil bütün epizodlarda ardıcıl qalır.
"""
from __future__ import annotations

from pathlib import Path

from core.state import VideoState
from core.character_bible import CharacterBible, Character


def _bible_path(channel_id: str) -> Path:
    return Path("channels") / channel_id / "bible.json"


def _name_tokens(name: str) -> list[str]:
    return [t.lower() for t in name.split() if len(t) > 2]


def _present(characters: list[Character], text: str) -> list[Character]:
    low = (text or "").lower()
    found = [c for c in characters if any(t in low for t in _name_tokens(c.name))]
    # Heç biri adla uyğun gəlmirsə, baş personajı default götür (ardıcıllıq üçün).
    return found or characters[:1]


def consistency(state: VideoState) -> VideoState:
    path = _bible_path(state.get("channel_id", ""))
    if not path.exists():
        state.setdefault("errors", []).append(f"CharacterBible tapılmadı: {path}")
        return state

    bible = CharacterBible.load(path)
    for scene in state.get("scenes", []):
        present = _present(bible.characters, scene.get("narration", ""))
        descriptions = "; ".join(f"{c.name}: {c.description}" for c in present)

        base = scene.get("visual_prompt", "")
        scene["visual_prompt"] = (
            f"{base}. {descriptions}. {bible.visual_style_prompt}".strip(". ")
        )
        scene["characters"] = [c.name for c in present]
        scene["voice_id"] = bible.voice_id
        if present and present[0].seed is not None:
            scene["seed"] = present[0].seed
    return state

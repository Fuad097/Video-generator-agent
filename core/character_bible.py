"""CharacterBible — kanalın 'DNA'sı: personajlar, səs, vizual stil.

Bu, layihənin əsas moat-udur: hər səhnə generasiyası bu referanslara
'kilidlənir' ki, personaj və stil bütün epizodlarda ardıcıl qalsın.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path


@dataclass
class Character:
    name: str
    description: str                      # sabit təsvir (yaş, görünüş, geyim)
    reference_image_paths: list[str] = field(default_factory=list)
    seed: int | None = None               # reproduksiya üçün sabit seed


@dataclass
class CharacterBible:
    channel_id: str
    genre: str                            # kids_tales | horror | reddit ...
    tone: str                             # "isti, nağılvari" və s.
    visual_style_prompt: str              # hər şəkil prompt-una əlavə olunur
    voice_id: str = ""                    # TTS provayderində səs identifikatoru
    aspect_ratio: str = "16:9"
    characters: list[Character] = field(default_factory=list)

    # ---- yüklə / saxla ----
    @classmethod
    def load(cls, path: str | Path) -> "CharacterBible":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        chars = [Character(**c) for c in data.pop("characters", [])]
        return cls(characters=chars, **data)

    def save(self, path: str | Path) -> None:
        Path(path).write_text(
            json.dumps(asdict(self), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def style_suffix(self) -> str:
        """Hər vizual prompt-un sonuna əlavə olunan ardıcıllıq əlavəsi."""
        names = ", ".join(c.name for c in self.characters)
        return f"{self.visual_style_prompt}. Personajlar: {names}".strip(". ")

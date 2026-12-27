"""Provayder abstraksiyaları — bir provayderə bağlı qalmamaq üçün.

Hər provayderi ayrıca modulda implement et (məs. openai_llm.py,
elevenlabs_tts.py) və bu protokolları yerinə yetir.
"""
from __future__ import annotations

from typing import Protocol


class LLMProvider(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class ImageProvider(Protocol):
    def generate(self, prompt: str, seed: int | None, out_path: str) -> str:
        """Şəkil yaradır, fayl yolunu qaytarır."""
        ...


class VideoProvider(Protocol):
    def animate(self, image_path: str, prompt: str, out_path: str) -> str:
        """Şəkli (və ya prompt-u) qısa kliplə canlandırır."""
        ...


class TTSProvider(Protocol):
    def speak(self, text: str, voice_id: str, out_path: str) -> str:
        """Mətni səsə çevirir, audio fayl yolunu qaytarır."""
        ...

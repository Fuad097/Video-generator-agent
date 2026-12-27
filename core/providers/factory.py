"""Provayder seçimi — bir API-yə bağlı qalmamaq üçün mərkəzi nöqtə.

Faza 1 default-u: placeholder şəkil + səssiz TTS (açarsız işləyir).
Pullu provayderlər əlavə olunduqca burada seçim genişləndirilir.
"""
from __future__ import annotations

from core.providers import image_placeholder, tts_silent


def get_image_provider():
    # TODO: VIDEO_API_KEY/IMAGE_API_KEY varsa real provayderi qaytar.
    return image_placeholder


def get_tts_provider():
    # TODO: TTS_API_KEY varsa real TTS provayderini qaytar.
    return tts_silent

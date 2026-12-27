"""Placeholder TTS provayderi — açar tələb etmir.

Mətnin uzunluğundan danışıq müddətini təxmin edir (~150 söz/dəqiqə) və həmin
müddətdə səssiz WAV yaradır. Bu, montajın (assembler) audio sinxronizasiyasını
real səs olmadan test etməyə imkan verir. Pullu TTS `TTSProvider` protokolunu
eyni imza ilə əvəz edəcək.
"""
from __future__ import annotations

import wave

SAMPLE_RATE = 24000
MIN_SECONDS = 1.5


def _estimate_seconds(text: str) -> float:
    words = max(1, len((text or "").split()))
    return max(MIN_SECONDS, words / 150 * 60)  # 150 söz/dəqiqə


def speak(text: str, voice_id: str, out_path: str) -> str:
    seconds = _estimate_seconds(text)
    frames = int(SAMPLE_RATE * seconds)
    with wave.open(out_path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)  # 16-bit
        w.setframerate(SAMPLE_RATE)
        w.writeframes(b"\x00\x00" * frames)  # səssizlik
    return out_path

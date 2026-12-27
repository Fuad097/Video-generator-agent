"""Placeholder şəkil provayderi (PIL) — açar tələb etmir.

Faza 0/1-də pipeline-ı uçtan-uca test etmək üçün: prompt mətnini və seed-ə
bağlı sabit fon rəngini olan 1280x720 kadr çəkir. Pullu model provayderi
`ImageProvider` protokolunu eyni imza ilə əvəz edəcək.
"""
from __future__ import annotations

import textwrap

from PIL import Image, ImageDraw


def _color_from_seed(seed: int | None) -> tuple[int, int, int]:
    s = 0 if seed is None else int(seed)
    r = 60 + (s * 37) % 120
    g = 60 + (s * 71) % 120
    b = 80 + (s * 103) % 120
    return (r, g, b)


def generate(prompt: str, seed: int | None, out_path: str) -> str:
    img = Image.new("RGB", (1280, 720), _color_from_seed(seed))
    draw = ImageDraw.Draw(img)
    wrapped = textwrap.fill(prompt or "", width=46)
    draw.multiline_text((80, 80), wrapped, fill=(245, 245, 245), spacing=10)
    img.save(out_path)
    return out_path

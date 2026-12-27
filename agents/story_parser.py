"""1. Hekayəni anla — prompt-u başlıq/janr/ton/səhnələrə bölür.

LLM mövcuddursa strukturlaşdırılmış JSON alır; yoxdursa cümlələrə görə
offline heuristikaya keçir ki, pipeline açarsız da işləsin.
"""
from __future__ import annotations

import json
import re

from core.state import VideoState, Scene
from core.providers import llm_openai

_SYSTEM = (
    "Sən hekayəni video səhnələrinə bölən köməkçisən. "
    "Yalnız JSON qaytar: "
    '{"title": str, "genre": str, "tone": str, '
    '"scenes": [{"narration": str, "visual_prompt": str}]}'
)


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", (text or "").strip())
    return [p for p in parts if p]


def _heuristic(prompt: str) -> VideoState:
    sentences = _split_sentences(prompt) or [prompt]
    scenes: list[Scene] = [
        Scene(index=i, narration=s, visual_prompt=s)
        for i, s in enumerate(sentences)
    ]
    return VideoState(
        title=prompt[:60],
        genre="",
        tone="",
        scenes=scenes,
    )


def _from_llm(prompt: str) -> VideoState:
    raw = llm_openai.complete(_SYSTEM, prompt)
    data = json.loads(raw)
    scenes = [
        Scene(index=i, narration=s.get("narration", ""),
              visual_prompt=s.get("visual_prompt", s.get("narration", "")))
        for i, s in enumerate(data.get("scenes", []))
    ]
    return VideoState(
        title=data.get("title", prompt[:60]),
        genre=data.get("genre", ""),
        tone=data.get("tone", ""),
        scenes=scenes,
    )


def story_parser(state: VideoState) -> VideoState:
    prompt = state.get("prompt", "")
    try:
        parsed = _from_llm(prompt) if llm_openai.is_available() else _heuristic(prompt)
    except Exception as exc:  # LLM xətası -> offline fallback
        state.setdefault("errors", []).append(f"story_parser LLM fallback: {exc}")
        parsed = _heuristic(prompt)

    state.update(parsed)
    return state

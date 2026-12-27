"""1. Hekayəni anla — prompt-u janr/ton/səhnələrə bölür."""
from __future__ import annotations

from core.state import VideoState, Scene


def story_parser(state: VideoState) -> VideoState:
    prompt = state.get("prompt", "")

    # TODO: LLM çağır (core/providers LLMProvider) və strukturlaşdırılmış
    # JSON al: {title, genre, tone, scenes:[{narration, visual_prompt}]}.
    # Aşağıdakı sadə stub, pipeline-ın axını üçün placeholder səhnələr qurur.
    scenes: list[Scene] = [
        Scene(index=0, narration=prompt, visual_prompt=prompt),
    ]

    state["title"] = state.get("title") or prompt[:60]
    state["genre"] = state.get("genre", "")
    state["tone"] = state.get("tone", "")
    state["scenes"] = scenes
    return state

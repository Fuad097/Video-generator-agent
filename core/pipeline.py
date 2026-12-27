"""Pipeline icraçısı — node-ları ardıcıl işlədir (LangGraph tələb etmir).

`graph.py` eyni axını LangGraph ilə qurur; worker-lər isə bu yüngül
icraçını istifadə edir ki, server əlavə asılılıq olmadan işləsin.
Node sırası graph.py ilə eynidir.
"""
from __future__ import annotations

from agents.story_parser import story_parser
from agents.model_router import model_router
from agents.consistency import consistency
from agents.scene_generator import scene_generator
from agents.assembler import assembler
from agents.publisher import publisher
from core.state import VideoState, new_state

PLAN_NODES = (story_parser, model_router, consistency)
RENDER_NODES = (scene_generator, assembler, publisher)


def plan(prompt: str, channel_id: str) -> VideoState:
    """Yalnız planlaşdırma: səhnələr + model/tier seçimi (ucuz, xərc hesabı üçün)."""
    state = new_state(prompt=prompt, channel_id=channel_id)
    for node in PLAN_NODES:
        state = node(state)
    return state


def render(state: VideoState) -> VideoState:
    """Planlaşdırılmış vəziyyəti videoya çevirir (bahalı hissə)."""
    for node in RENDER_NODES:
        state = node(state)
    return state

"""LangGraph pipeline — node-ları bir axında birləşdirir.

Qeyd: `consistency` `scene_generator`-dən ƏVVƏL qoyulub ki, personaj/stil
referansları vizual prompt-lara generasiyadan əvvəl 'kilidlənsin'.
"""
from __future__ import annotations

from langgraph.graph import StateGraph, START, END

from core.state import VideoState
from agents.story_parser import story_parser
from agents.model_router import model_router
from agents.consistency import consistency
from agents.scene_generator import scene_generator
from agents.assembler import assembler
from agents.publisher import publisher


def build_graph():
    g = StateGraph(VideoState)

    g.add_node("story_parser", story_parser)
    g.add_node("model_router", model_router)
    g.add_node("consistency", consistency)
    g.add_node("scene_generator", scene_generator)
    g.add_node("assembler", assembler)
    g.add_node("publisher", publisher)

    g.add_edge(START, "story_parser")
    g.add_edge("story_parser", "model_router")
    g.add_edge("model_router", "consistency")
    g.add_edge("consistency", "scene_generator")
    g.add_edge("scene_generator", "assembler")
    g.add_edge("assembler", "publisher")
    g.add_edge("publisher", END)

    return g.compile()

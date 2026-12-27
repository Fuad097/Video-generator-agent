"""Smoke test: qraf qurulur və stub node-lar axını keçir."""
from core.state import new_state


def test_state_shape():
    s = new_state(prompt="test hekayə", channel_id="demo")
    assert s["prompt"] == "test hekayə"
    assert s["channel_id"] == "demo"
    assert s["scenes"] == []


def test_story_parser_stub():
    from agents.story_parser import story_parser

    s = story_parser(new_state(prompt="balaca tülkü", channel_id="demo"))
    assert len(s["scenes"]) >= 1
    assert s["title"]

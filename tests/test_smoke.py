"""Smoke testlər — node-ların məntiqi (ffmpeg/model tələb etmir)."""
from core.state import new_state
from agents.story_parser import story_parser
from agents.model_router import model_router
from agents.publisher import publisher


def test_state_shape():
    s = new_state(prompt="test hekayə", channel_id="demo")
    assert s["prompt"] == "test hekayə"
    assert s["scenes"] == []


def test_parser_splits_sentences():
    s = story_parser(new_state("Birinci cümlə. İkinci cümlə. Üçüncü.", "demo"))
    assert len(s["scenes"]) == 3
    assert s["title"]


def test_router_assigns_model():
    s = model_router(story_parser(new_state("Qısa.", "demo")))
    assert s["scenes"][0]["model"] in ("image", "video")


def test_publisher_metadata():
    s = new_state("Balaca tülkü hekayəsi.", "demo")
    s = model_router(story_parser(s))
    s = publisher(s)
    meta = s["youtube_metadata"]
    assert meta["upload_pending_approval"] is True
    assert meta["privacy_status"] == "private"

"""Faza 2 testləri — ağıllı routing + personaj ardıcıllığı."""
from core.state import VideoState, Scene
from agents.model_router import model_router
from agents.consistency import consistency


def _state(*narrations: str) -> VideoState:
    return VideoState(
        channel_id="kids_tales",
        scenes=[Scene(index=i, narration=n, visual_prompt=n)
                for i, n in enumerate(narrations)],
        errors=[],
    )


def test_key_scenes_get_high_tier():
    s = model_router(_state("Giriş.", "Orta səhnə.", "Son səhnə."))
    assert s["scenes"][0]["tier"] == "high"
    assert s["scenes"][-1]["tier"] == "high"


def test_motion_scene_routes_to_video():
    long_motion = "Tülkü meşədə sürətlə qaçdı və uçan quşun arxasınca sıçradı " * 3
    s = model_router(_state("Sakit giriş.", long_motion, "Son."))
    assert s["scenes"][1]["model"] == "video"


def test_consistency_detects_character_and_locks_seed():
    s = consistency(_state("Balaca tülkü Nara ulduzu axtarır."))
    scene = s["scenes"][0]
    assert "Balaca tülkü Nara" in scene["characters"]
    assert scene["seed"] == 12345
    assert "akvarel" in scene["visual_prompt"]  # stil kilidləndi


def test_consistency_defaults_to_lead_character():
    s = consistency(_state("Göydə parlaq işıq göründü."))
    assert s["scenes"][0]["characters"] == ["Balaca tülkü Nara"]

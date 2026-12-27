"""Faza 4 testləri — retention datasından öyrənən data loop."""
import uuid

from fastapi.testclient import TestClient

from api.app import app
from core import analytics
from core.db import connect, init_db
from core.state import Scene, VideoState
from agents.model_router import model_router


def _seed(channel: str, video_scenes: int, retention: float) -> None:
    """Hazır iş + metrika əlavə edir (3 səhnəli video)."""
    init_db()
    job_id = uuid.uuid4().hex[:12]
    with connect() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, email, api_key, credits) VALUES (999, 'seed@t.az', 'seed', 0)"
        )
        conn.execute(
            "INSERT INTO jobs (id, user_id, channel_id, prompt, status, scene_count, video_scenes) "
            "VALUES (?, 999, ?, 'x', 'done', 3, ?)",
            (job_id, channel, video_scenes),
        )
    analytics.record_metrics(job_id, views=1000, avg_view_pct=retention, ctr=5.0)


def test_learns_more_video_when_video_heavy_retains_better():
    ch = "ch_" + uuid.uuid4().hex[:6]
    for _ in range(2):
        _seed(ch, video_scenes=2, retention=62.0)
        _seed(ch, video_scenes=0, retention=41.0)
    assert analytics.learn_threshold(ch) == analytics.MORE_VIDEO


def test_learns_less_video_when_images_retain_better():
    ch = "ch_" + uuid.uuid4().hex[:6]
    for _ in range(2):
        _seed(ch, video_scenes=3, retention=35.0)
        _seed(ch, video_scenes=0, retention=55.0)
    assert analytics.learn_threshold(ch) == analytics.LESS_VIDEO


def test_keeps_default_with_too_little_data():
    ch = "ch_" + uuid.uuid4().hex[:6]
    _seed(ch, video_scenes=2, retention=90.0)
    assert analytics.learn_threshold(ch) == analytics.DEFAULT_THRESHOLD


def test_router_follows_learned_threshold():
    ch = "ch_" + uuid.uuid4().hex[:6]
    for _ in range(2):
        _seed(ch, video_scenes=2, retention=70.0)
        _seed(ch, video_scenes=0, retention=40.0)
    analytics.learn_threshold(ch)

    state = VideoState(channel_id=ch, scenes=[
        Scene(index=0, narration="Giriş."),
        Scene(index=1, narration="Nara qaçdı."),  # skor 1: default-da şəkil olardı
        Scene(index=2, narration="Son."),
    ])
    assert model_router(state)["scenes"][1]["model"] == "video"


def test_metrics_endpoint_records_and_reports():
    with TestClient(app) as c:
        key = c.post("/users", json={"email": f"{uuid.uuid4().hex[:6]}@t.az",
                                     "invite_code": "BETA2027"}).json()["api_key"]
        h = {"X-API-Key": key}
        job = c.post("/jobs", json={"channel_id": "kids_tales",
                                    "prompt": "Nara ulduz axtarır. Ulduzu tapdı."}, headers=h).json()
        r = c.post(f"/jobs/{job['job_id']}/metrics",
                   json={"views": 500, "avg_view_pct": 48.5, "ctr": 6.1}, headers=h)
        assert r.status_code == 201
        report = c.get("/analytics/kids_tales", headers=h).json()
        total = sum(g["videos"] for g in report["groups"].values())
        assert total == 1 and "video_threshold" in report

"""FastAPI SaaS backend — video işlərini qəbul edir, statusu və nəticəni verir.

İşə salmaq:  uvicorn api.app:app --reload
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from api.auth import current_user, register
from core.db import connect, init_db
from core.pipeline import plan
from core import analytics, billing
from workers.jobs import create_job
from workers.queue import submit

@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Video Generator Agent", version="0.3.0", lifespan=lifespan)
WEB_DIR = Path(__file__).resolve().parent.parent / "web"


class SignupIn(BaseModel):
    email: str = Field(min_length=3)
    invite_code: str | None = None


class JobIn(BaseModel):
    channel_id: str = Field(min_length=1)
    prompt: str = Field(min_length=5, max_length=5000)


def _job_out(row) -> dict:
    return {k: row[k] for k in row.keys() if k != "user_id"}


@app.post("/users", status_code=201)
def signup(body: SignupIn):
    return register(body.email, body.invite_code)


@app.get("/me")
def me(user=Depends(current_user)):
    return {"email": user["email"], "credits": user["credits"], "beta": bool(user["is_beta"])}


@app.post("/estimate")
def estimate(body: JobIn, user=Depends(current_user)):
    """Render etmədən xərci göstərir (planlaşdırma ucuzdur)."""
    state = plan(body.prompt, body.channel_id)
    return {
        "cost": billing.estimate_cost(state),
        "scenes": [
            {"model": s.get("model"), "tier": s.get("tier")} for s in state["scenes"]
        ],
    }


@app.post("/jobs", status_code=202)
def submit_job(body: JobIn, user=Depends(current_user)):
    job_id = create_job(user["id"], body.channel_id, body.prompt)
    submit(job_id)
    return {"job_id": job_id, "status": "queued"}


@app.get("/jobs")
def list_jobs(user=Depends(current_user)):
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs WHERE user_id = ? ORDER BY created_at DESC LIMIT 50",
            (user["id"],),
        ).fetchall()
    return [_job_out(r) for r in rows]


def _own_job(job_id: str, user):
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM jobs WHERE id = ? AND user_id = ?", (job_id, user["id"])
        ).fetchone()
    if row is None:
        raise HTTPException(404, "İş tapılmadı")
    return row


@app.get("/jobs/{job_id}")
def get_job(job_id: str, user=Depends(current_user)):
    return _job_out(_own_job(job_id, user))


@app.get("/jobs/{job_id}/video")
def get_video(job_id: str, user=Depends(current_user)):
    row = _own_job(job_id, user)
    if row["status"] != "done" or not row["video_path"]:
        raise HTTPException(409, "Video hələ hazır deyil")
    return FileResponse(row["video_path"], media_type="video/mp4")


class MetricsIn(BaseModel):
    views: int = Field(ge=0)
    avg_view_pct: float = Field(ge=0, le=100)   # retention
    ctr: float | None = Field(default=None, ge=0, le=100)


@app.post("/jobs/{job_id}/metrics", status_code=201)
def post_metrics(job_id: str, body: MetricsIn, user=Depends(current_user)):
    """Faza 4: YouTube performansını qeyd et və kanalın routing-ini yenidən öyrən."""
    row = _own_job(job_id, user)
    if row["status"] != "done":
        raise HTTPException(409, "Metrika yalnız hazır video üçün qəbul olunur")
    analytics.record_metrics(job_id, body.views, body.avg_view_pct, body.ctr)
    threshold = analytics.learn_threshold(row["channel_id"])
    return {"recorded": True, "video_threshold": threshold}


@app.get("/analytics/{channel_id}")
def get_analytics(channel_id: str, user=Depends(current_user)):
    return {
        "channel_id": channel_id,
        "groups": analytics.summary(channel_id, user_id=user["id"]),
        "video_threshold": analytics.get_video_threshold(channel_id),
    }


@app.post("/billing/checkout")
def checkout(user=Depends(current_user)):
    # Stripe hələ bağlı deyil — NOTES.md, bənd 4.
    raise HTTPException(501, "Ödəniş (Stripe) hələ qoşulmayıb")


@app.get("/")
def web_ui():
    return FileResponse(WEB_DIR / "index.html")

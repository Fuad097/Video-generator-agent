"""İş (job) emalı — bir videonun SaaS-dakı tam həyat dövrü.

queued -> running -> done | failed
1. plan: səhnələr + model/tier (ucuz)
2. xərci hesabla və krediti ATOMİK çıx (yetərli deyilsə: failed)
3. render: şəkil/səs/montaj (bahalı)
4. xəta olarsa krediti geri qaytar
"""
from __future__ import annotations

import uuid

from core import billing
from core.db import connect
from core.pipeline import plan, render


def create_job(user_id: int, channel_id: str, prompt: str) -> str:
    job_id = uuid.uuid4().hex[:12]
    with connect() as conn:
        conn.execute(
            "INSERT INTO jobs (id, user_id, channel_id, prompt, status) "
            "VALUES (?, ?, ?, ?, 'queued')",
            (job_id, user_id, channel_id, prompt),
        )
    return job_id


def _update(job_id: str, **fields) -> None:
    cols = ", ".join(f"{k} = ?" for k in fields)
    with connect() as conn:
        conn.execute(f"UPDATE jobs SET {cols} WHERE id = ?", (*fields.values(), job_id))


def process_job(job_id: str) -> None:
    with connect() as conn:
        job = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if job is None:
        return

    state = plan(job["prompt"], job["channel_id"])
    state["job_id"] = job_id
    cost = billing.estimate_cost(state)
    try:
        billing.charge(job["user_id"], cost)
    except billing.InsufficientCredits as exc:
        _update(job_id, status="failed", error=str(exc))
        return

    _update(job_id, status="running", cost=cost)
    try:
        state = render(state)
        if not state.get("final_video_path"):
            raise RuntimeError("; ".join(state.get("errors", [])) or "video yaranmadı")
        scenes = state.get("scenes", [])
        _update(
            job_id,
            status="done",
            video_path=state["final_video_path"],
            scene_count=len(scenes),
            video_scenes=sum(1 for s in scenes if s.get("model") == "video"),
            high_scenes=sum(1 for s in scenes if s.get("tier") == "high"),
        )
    except Exception as exc:
        billing.refund(job["user_id"], cost)
        _update(job_id, status="failed", error=str(exc))

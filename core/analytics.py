"""Faza 4 — data loop: performans metrikalarından öyrənib routing-i tənzimləyir.

Məntiq: hər kanal üçün videolar "video-ağır" (səhnələrin ≥1/3-i video modeli)
və "şəkil-ağır" qruplara bölünür. Qrupların orta retention-u (avg_view_pct)
müqayisə olunur:
- video-ağır qrup aydın şəkildə daha yaxşıdırsa -> daha çox səhnə video olsun
- şəkil-ağır qrup yaxşıdırsa və ya fərq yoxdursa -> ucuz şəklə üstünlük
Nəticə `channel_prefs.video_threshold` kimi saxlanır və model_router onu oxuyur.
"""
from __future__ import annotations

import sqlite3

from core.db import connect

DEFAULT_THRESHOLD = 2   # model_router-in ilkin dəyəri
MORE_VIDEO, LESS_VIDEO = 1, 3
MIN_SAMPLES = 2         # hər qrupda ən az neçə video ölçülməlidir
MARGIN = 5.0            # retention fərqi (faiz bəndi) əhəmiyyətli sayılsın


def record_metrics(job_id: str, views: int, avg_view_pct: float, ctr: float | None) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO metrics (job_id, views, avg_view_pct, ctr) VALUES (?, ?, ?, ?)",
            (job_id, views, avg_view_pct, ctr),
        )


def _rows(channel_id: str, user_id: int | None = None) -> list[sqlite3.Row]:
    sql = """
        SELECT j.id, j.scene_count, j.video_scenes, m.views, m.avg_view_pct, m.ctr
        FROM jobs j
        JOIN metrics m ON m.id = (
            SELECT id FROM metrics WHERE job_id = j.id ORDER BY id DESC LIMIT 1
        )
        WHERE j.channel_id = ? AND j.status = 'done' AND j.scene_count > 0
    """
    args: list = [channel_id]
    if user_id is not None:
        sql += " AND j.user_id = ?"
        args.append(user_id)
    with connect() as conn:
        return conn.execute(sql, args).fetchall()


def _group(rows) -> dict[str, list]:
    groups: dict[str, list] = {"video_heavy": [], "image_heavy": []}
    for r in rows:
        share = r["video_scenes"] / r["scene_count"]
        groups["video_heavy" if share >= 1 / 3 else "image_heavy"].append(r)
    return groups


def _avg(rows, col: str) -> float | None:
    vals = [r[col] for r in rows if r[col] is not None]
    return round(sum(vals) / len(vals), 1) if vals else None


def summary(channel_id: str, user_id: int | None = None) -> dict:
    groups = _group(_rows(channel_id, user_id))
    return {
        name: {
            "videos": len(rows),
            "avg_retention": _avg(rows, "avg_view_pct"),
            "avg_ctr": _avg(rows, "ctr"),
            "total_views": sum(r["views"] for r in rows),
        }
        for name, rows in groups.items()
    }


def learn_threshold(channel_id: str) -> int:
    groups = _group(_rows(channel_id))
    vh, ih = groups["video_heavy"], groups["image_heavy"]
    if len(vh) < MIN_SAMPLES or len(ih) < MIN_SAMPLES:
        return get_video_threshold(channel_id)  # data azdır — dəyişmə

    diff = _avg(vh, "avg_view_pct") - _avg(ih, "avg_view_pct")
    threshold = MORE_VIDEO if diff > MARGIN else LESS_VIDEO if diff < -MARGIN else DEFAULT_THRESHOLD
    with connect() as conn:
        conn.execute(
            "INSERT INTO channel_prefs (channel_id, video_threshold) VALUES (?, ?) "
            "ON CONFLICT(channel_id) DO UPDATE SET video_threshold = excluded.video_threshold, "
            "updated_at = CURRENT_TIMESTAMP",
            (channel_id, threshold),
        )
    return threshold


def get_video_threshold(channel_id: str) -> int:
    try:
        with connect() as conn:
            row = conn.execute(
                "SELECT video_threshold FROM channel_prefs WHERE channel_id = ?",
                (channel_id,),
            ).fetchone()
    except sqlite3.Error:  # baza hələ qurulmayıb (məs. CLI) — default
        return DEFAULT_THRESHOLD
    return row["video_threshold"] if row else DEFAULT_THRESHOLD

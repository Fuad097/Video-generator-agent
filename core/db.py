"""SQLite saxlama qatı — istifadəçilər, işlər (jobs), metrikalar, kanal üstünlükləri.

Stdlib `sqlite3` ilə qurulub ki, əlavə server tələb etməsin. Production-da
eyni sxem Postgres-ə köçürülə bilər (bax NOTES.md).
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from core.config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    api_key TEXT UNIQUE NOT NULL,
    credits INTEGER NOT NULL DEFAULT 0,
    is_beta INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    channel_id TEXT NOT NULL,
    prompt TEXT NOT NULL,
    status TEXT NOT NULL,            -- queued | running | done | failed
    cost INTEGER NOT NULL DEFAULT 0,
    video_path TEXT,
    error TEXT,
    scene_count INTEGER,
    video_scenes INTEGER,
    high_scenes INTEGER,
    duration REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL REFERENCES jobs(id),
    views INTEGER NOT NULL,
    avg_view_pct REAL NOT NULL,      -- 0..100, retention
    ctr REAL,                        -- 0..100, thumbnail click-through
    recorded_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS channel_prefs (
    channel_id TEXT PRIMARY KEY,
    video_threshold INTEGER NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def connect() -> sqlite3.Connection:
    Path(settings.db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)

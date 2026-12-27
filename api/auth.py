"""Autentifikasiya — API açarı ilə (header: X-API-Key).

Qeydiyyat: BETA_CODES təyin olunubsa, yalnız dəvət kodu olan istifadəçilər
qeydiyyatdan keçə bilir (Faza 4: qapalı beta, 3–5 kreator).
"""
from __future__ import annotations

import secrets
import sqlite3

from fastapi import Header, HTTPException

from core.config import settings
from core.db import connect


def _beta_codes() -> set[str]:
    return {c.strip() for c in settings.beta_codes.split(",") if c.strip()}


def register(email: str, invite_code: str | None) -> dict:
    codes = _beta_codes()
    if codes and invite_code not in codes:
        raise HTTPException(403, "Qapalı beta: etibarlı dəvət kodu lazımdır")

    api_key = "vga_" + secrets.token_urlsafe(24)
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO users (email, api_key, credits, is_beta) VALUES (?, ?, ?, ?)",
                (email, api_key, settings.free_credits, 1 if codes else 0),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Bu email artıq qeydiyyatdadır")
    return {"email": email, "api_key": api_key, "credits": settings.free_credits}


def current_user(x_api_key: str = Header(default="")) -> sqlite3.Row:
    with connect() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE api_key = ?", (x_api_key,)
        ).fetchone()
    if user is None:
        raise HTTPException(401, "Etibarsız və ya çatışmayan X-API-Key")
    return user

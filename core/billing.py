"""Kredit sistemi — hər video planlaşdırılmış səhnələrə görə qiymətlənir.

Unit economics: bahalı video modeli və "high" tier daha çox kredit tutur.
Kredit render-dən ƏVVƏL yoxlanılır, uğursuz işdə geri qaytarılır.
Stripe ödənişi hələ bağlı deyil (bax NOTES.md).
"""
from __future__ import annotations

from core.db import connect
from core.state import VideoState

COST = {
    ("image", "standard"): 1,
    ("image", "high"): 2,
    ("video", "standard"): 3,
    ("video", "high"): 5,
}


class InsufficientCredits(Exception):
    pass


def estimate_cost(state: VideoState) -> int:
    return sum(
        COST.get((s.get("model", "image"), s.get("tier", "standard")), 1)
        for s in state.get("scenes", [])
    )


def charge(user_id: int, amount: int) -> None:
    """Atomik şəkildə kredit çıxır; yetərli deyilsə xəta verir."""
    with connect() as conn:
        cur = conn.execute(
            "UPDATE users SET credits = credits - ? WHERE id = ? AND credits >= ?",
            (amount, user_id, amount),
        )
        if cur.rowcount == 0:
            raise InsufficientCredits(f"{amount} kredit lazımdır")


def refund(user_id: int, amount: int) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE users SET credits = credits + ? WHERE id = ?", (amount, user_id)
        )

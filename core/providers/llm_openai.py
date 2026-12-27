"""OpenAI-uyğun LLM provayderi — hekayə təhlili üçün.

Açar (LLM_API_KEY) və `openai` SDK varsa işləyir; yoxdursa `is_available()`
False qaytarır və story_parser offline heuristikaya keçir.
"""
from __future__ import annotations

from core.config import settings

MODEL = "gpt-4o-mini"


def is_available() -> bool:
    if not settings.llm_api_key:
        return False
    try:
        import openai  # noqa: F401
        return True
    except Exception:
        return False


def complete(system: str, user: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=settings.llm_api_key)
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.7,
    )
    return resp.choices[0].message.content or ""

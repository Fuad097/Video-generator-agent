"""Növbə — işləri arxa planda icra edir ki, API dərhal cavab versin.

Rejimlər (QUEUE_MODE):
- thread: yerli thread pool (default, əlavə server tələb etmir)
- inline: dərhal, eyni sorğuda icra (testlər üçün)
Production-da Celery/Redis adapteri eyni `submit()` imzası ilə qoşulur (NOTES.md).
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from core.config import settings
from workers.jobs import process_job

_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="video-job")


def submit(job_id: str) -> None:
    if settings.queue_mode == "inline":
        process_job(job_id)
    else:
        _pool.submit(process_job, job_id)

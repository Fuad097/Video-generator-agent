"""Çıxış yolları — hər iş (job) üçün ayrıca qovluq.

Eyni kanalda paralel işlər bir-birinin fayllarını əzməsin deyə:
output/<channel_id>/<job_id>/  (CLI-də job_id yoxdursa: output/<channel_id>/)
"""
from __future__ import annotations

from pathlib import Path

from core.config import settings
from core.state import VideoState


def job_dir(state: VideoState) -> Path:
    base = Path(settings.output_dir) / state.get("channel_id", "video")
    job_id = state.get("job_id")
    return base / job_id if job_id else base

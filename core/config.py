"""Konfiqurasiya — .env-dən oxunur."""
from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # dotenv quraşdırılmayıbsa, env dəyişənləri yenə oxunur
    pass


@dataclass(frozen=True)
class Settings:
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    image_api_key: str = os.getenv("IMAGE_API_KEY", "")
    video_api_key: str = os.getenv("VIDEO_API_KEY", "")
    tts_api_key: str = os.getenv("TTS_API_KEY", "")
    youtube_client_id: str = os.getenv("YOUTUBE_CLIENT_ID", "")
    youtube_client_secret: str = os.getenv("YOUTUBE_CLIENT_SECRET", "")
    output_dir: str = os.getenv("OUTPUT_DIR", "./output")

    # --- Faza 3: SaaS ---
    db_path: str = os.getenv("DB_PATH", "./data/app.db")
    queue_mode: str = os.getenv("QUEUE_MODE", "thread")  # thread | inline
    free_credits: int = int(os.getenv("FREE_CREDITS", "20"))
    # Faza 4: beta — vergüllə ayrılmış dəvət kodları; boşdursa qeydiyyat açıqdır
    beta_codes: str = os.getenv("BETA_CODES", "")


settings = Settings()

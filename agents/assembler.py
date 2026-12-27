"""5. Səhnələri birləşdir + 6. səs/axıcılıq polish — ffmpeg ilə.

Hər səhnə: şəkil audio müddəti boyunca göstərilir -> klip. Sonra kliplər
bir yerə birləşdirilir. Son addımda audio normallaşdırma (loudnorm) tətbiq olunur.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from core.config import settings
from core.state import VideoState

W, H = 1280, 720


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, capture_output=True)


def _scene_clip(image: str, audio: str, out: str) -> None:
    _run([
        "ffmpeg", "-y", "-loop", "1", "-i", image, "-i", audio,
        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
        "-vf", f"scale={W}:{H}", "-c:a", "aac", "-b:a", "192k",
        "-shortest", out,
    ])


def assembler(state: VideoState) -> VideoState:
    channel = state.get("channel_id", "video")
    base = Path(settings.output_dir) / channel
    clips_dir = base / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    clip_paths: list[str] = []
    for scene in state.get("scenes", []):
        img, aud = scene.get("image_path"), scene.get("audio_path")
        if not (img and aud):
            continue
        clip = str(clips_dir / f"clip_{scene.get('index', 0):03d}.mp4")
        try:
            _scene_clip(img, aud, clip)
            scene["clip_path"] = clip
            clip_paths.append(clip)
        except subprocess.CalledProcessError as exc:
            state.setdefault("errors", []).append(f"clip build failed: {exc}")

    if not clip_paths:
        state.setdefault("errors", []).append("montaj üçün klip yoxdur")
        return state

    concat_file = base / "concat.txt"
    concat_file.write_text(
        "".join(f"file '{Path(c).resolve()}'\n" for c in clip_paths),
        encoding="utf-8",
    )
    final_path = str(base / f"{channel}.mp4")
    try:
        _run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-af", "loudnorm", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", final_path,
        ])
        state["final_video_path"] = final_path
    except subprocess.CalledProcessError as exc:
        state.setdefault("errors", []).append(f"final concat failed: {exc}")
    return state

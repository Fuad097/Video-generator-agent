"""5. Səhnələri birləşdir + 6. səs/axıcılıq polish — ffmpeg ilə."""
from __future__ import annotations

from pathlib import Path

from core.config import settings
from core.state import VideoState


def assembler(state: VideoState) -> VideoState:
    out_dir = Path(settings.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    final_path = out_dir / f"{state.get('channel_id', 'video')}.mp4"

    # TODO: ffmpeg (ffmpeg-python) ilə:
    #   - hər səhnənin kliplərini sıra ilə birləşdir
    #   - narration audiosunu sinxronla
    #   - keçidlər, fon musiqisi, altyazı
    #   - audio normallaşdırma (loudnorm) + tempo/axıcılıq polish
    state["final_video_path"] = str(final_path)
    return state

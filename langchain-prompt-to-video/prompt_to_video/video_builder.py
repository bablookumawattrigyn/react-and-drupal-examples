"""Assemble rendered images + narration audio into a final MP4 using moviepy."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

from .config import Settings


def _import_moviepy():
    """Import moviepy classes across 1.x and 2.x layouts."""
    try:  # moviepy 1.x
        from moviepy.editor import (
            AudioFileClip,
            ImageClip,
            concatenate_videoclips,
        )

        return AudioFileClip, ImageClip, concatenate_videoclips
    except Exception:  # pragma: no cover - moviepy 2.x
        from moviepy import (  # type: ignore
            AudioFileClip,
            ImageClip,
            concatenate_videoclips,
        )

        return AudioFileClip, ImageClip, concatenate_videoclips


def _with_audio(clip, audio):
    """Attach audio to a clip regardless of moviepy version."""
    if hasattr(clip, "set_audio"):
        return clip.set_audio(audio)
    return clip.with_audio(audio)  # moviepy 2.x


def _with_duration(clip, duration):
    if hasattr(clip, "set_duration"):
        return clip.set_duration(duration)
    return clip.with_duration(duration)  # moviepy 2.x


def build_video(
    scene_assets: List[Tuple[Path, Optional[Path], float]],
    settings: Settings,
    out_path: Path,
) -> Path:
    """Build the video.

    ``scene_assets`` is a list of ``(image_path, audio_path_or_None, fallback_duration)``.
    """
    AudioFileClip, ImageClip, concatenate_videoclips = _import_moviepy()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    clips = []
    open_audio = []

    for image_path, audio_path, fallback_duration in scene_assets:
        if audio_path is not None and Path(audio_path).exists():
            audio = AudioFileClip(str(audio_path))
            open_audio.append(audio)
            duration = audio.duration + 0.5  # small tail so speech isn't clipped
            clip = _with_duration(ImageClip(str(image_path)), duration)
            clip = _with_audio(clip, audio)
        else:
            clip = _with_duration(ImageClip(str(image_path)), float(fallback_duration))
        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose")

    video.write_videofile(
        str(out_path),
        fps=settings.fps,
        codec="libx264",
        audio_codec="aac",
        logger=None,
    )

    for a in open_audio:
        try:
            a.close()
        except Exception:  # pragma: no cover
            pass
    try:
        video.close()
    except Exception:  # pragma: no cover
        pass

    return out_path

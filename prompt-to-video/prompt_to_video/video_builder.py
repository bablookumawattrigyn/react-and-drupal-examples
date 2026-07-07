"""Assemble per-scene images (+ optional narration audio) into a single MP4."""

from __future__ import annotations

from pathlib import Path

from moviepy import AudioFileClip, ImageClip, concatenate_videoclips, vfx

from .models import Storyboard

FADE_DURATION = 0.4


def build_video(
    storyboard: Storyboard,
    image_paths: list[Path],
    audio_paths: list[Path | None],
    output_path: Path,
    fps: int = 24,
) -> Path:
    """Stitch scene images and narration audio into a video at ``output_path``."""

    if len(image_paths) != len(storyboard.scenes):
        raise ValueError("image_paths must have one entry per scene")
    if len(audio_paths) != len(storyboard.scenes):
        raise ValueError("audio_paths must have one entry per scene")

    clips = []
    audio_clips_to_close = []
    try:
        for scene, image_path, audio_path in zip(storyboard.scenes, image_paths, audio_paths):
            duration = scene.duration_seconds
            audio_clip = None
            if audio_path is not None and Path(audio_path).exists():
                audio_clip = AudioFileClip(str(audio_path))
                audio_clips_to_close.append(audio_clip)
                # Make sure the visual stays on screen at least as long as the narration.
                duration = max(duration, audio_clip.duration + 0.3)

            clip = ImageClip(str(image_path)).with_duration(duration)
            if audio_clip is not None:
                clip = clip.with_audio(audio_clip)

            fade = min(FADE_DURATION, duration / 4)
            clip = clip.with_effects([vfx.FadeIn(fade), vfx.FadeOut(fade)])
            clips.append(clip)

        final = concatenate_videoclips(clips, method="compose")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        final.write_videofile(
            str(output_path),
            fps=fps,
            codec="libx264",
            audio_codec="aac",
            logger=None,
        )
        final.close()
    finally:
        for clip in clips:
            clip.close()
        for audio_clip in audio_clips_to_close:
            audio_clip.close()

    return output_path

"""Text-to-speech narration for each scene, using gTTS.

gTTS requires network access (it talks to Google Translate's TTS endpoint).
Any failure (no network, blocked, etc.) is caught and reported so the video
pipeline can gracefully continue without audio rather than crashing.
"""

from __future__ import annotations

from pathlib import Path


def generate_narration_audio(text: str, out_path: Path, lang: str = "en") -> Path | None:
    """Generate a narration MP3 for ``text`` at ``out_path``.

    Returns ``out_path`` on success, or ``None`` if narration could not be
    generated (e.g. no network access).
    """

    try:
        from gtts import gTTS

        out_path.parent.mkdir(parents=True, exist_ok=True)
        gTTS(text=text, lang=lang).save(str(out_path))
        return out_path
    except Exception as exc:  # pragma: no cover - network dependent
        print(f"  [narration] Skipping narration audio ({exc}).")
        return None


def generate_all_narration(
    captions: list[str],
    output_dir: Path,
    lang: str = "en",
) -> list[Path | None]:
    """Generate narration audio for each caption; ``None`` entries mean silent."""

    paths: list[Path | None] = []
    for i, caption in enumerate(captions):
        out_path = output_dir / f"narration_{i:02d}.mp3"
        paths.append(generate_narration_audio(caption, out_path, lang=lang))
    return paths

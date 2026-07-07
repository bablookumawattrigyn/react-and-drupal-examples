"""Generate narration audio for a scene.

Backends:
- "gtts": Google Text-to-Speech (requires internet). Returns an mp3 path.
- "none" (or on failure): returns None, and the video uses fixed scene
  durations with no sound.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .config import Settings
from .models import Scene


def synthesize_scene_audio(scene: Scene, settings: Settings, out_path: Path) -> Optional[Path]:
    if settings.tts_backend == "none":
        return None

    text = scene.narration.strip()
    if not text:
        return None

    if settings.tts_backend == "gtts":
        try:
            from gtts import gTTS

            out_path.parent.mkdir(parents=True, exist_ok=True)
            tts = gTTS(text=text, lang="en")
            tts.save(str(out_path))
            return out_path
        except Exception as exc:  # noqa: BLE001
            print(f"[audio] gTTS failed ({exc}); scene will be silent.")
            return None

    print(f"[audio] Unknown TTS backend '{settings.tts_backend}'; scene will be silent.")
    return None

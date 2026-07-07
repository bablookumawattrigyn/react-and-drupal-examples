"""Runtime configuration, loaded from environment variables / .env."""

from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv is optional at runtime
    pass


@dataclass
class Settings:
    """Central configuration for the pipeline.

    Values come from environment variables but every field has a safe default,
    so the pipeline works out of the box with no configuration at all.
    """

    openai_api_key: str | None = None
    model: str = "gpt-4o-mini"
    image_backend: str = "local"  # "local" | "openai"
    tts_backend: str = "gtts"  # "gtts" | "none"

    # Video/rendering options.
    width: int = 1280
    height: int = 720
    fps: int = 24

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            model=os.getenv("PROMPT_TO_VIDEO_MODEL", "gpt-4o-mini"),
            image_backend=os.getenv("PROMPT_TO_VIDEO_IMAGE_BACKEND", "local").lower(),
            tts_backend=os.getenv("PROMPT_TO_VIDEO_TTS_BACKEND", "gtts").lower(),
        )

    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key)

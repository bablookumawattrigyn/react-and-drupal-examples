"""Centralized configuration loaded from environment variables / .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    default_model: str = os.getenv("PROMPT_TO_VIDEO_MODEL", "gpt-4o-mini")
    default_temperature: float = float(os.getenv("PROMPT_TO_VIDEO_TEMPERATURE", "0.7"))
    video_width: int = int(os.getenv("PROMPT_TO_VIDEO_WIDTH", "1280"))
    video_height: int = int(os.getenv("PROMPT_TO_VIDEO_HEIGHT", "720"))
    video_fps: int = int(os.getenv("PROMPT_TO_VIDEO_FPS", "24"))

    @property
    def has_openai_key(self) -> bool:
        return bool(self.openai_api_key)


settings = Settings()

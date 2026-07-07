from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DEFAULT_OUTPUT_DIR = Path("output")
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"
DEFAULT_REPLICATE_MODEL = "bytedance/seedance-1-lite"


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    replicate_api_token: str
    openai_model: str
    replicate_video_model: str
    output_dir: Path

    @classmethod
    def from_env(cls, output_dir: Path | None = None) -> Settings:
        openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
        replicate_api_token = os.getenv("REPLICATE_API_TOKEN", "").strip()

        if not openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required. Copy .env.example to .env and add your key."
            )
        if not replicate_api_token:
            raise ValueError(
                "REPLICATE_API_TOKEN is required. Copy .env.example to .env and add your key."
            )

        return cls(
            openai_api_key=openai_api_key,
            replicate_api_token=replicate_api_token,
            openai_model=os.getenv("OPENAI_MODEL", DEFAULT_OPENAI_MODEL),
            replicate_video_model=os.getenv(
                "REPLICATE_VIDEO_MODEL", DEFAULT_REPLICATE_MODEL
            ),
            output_dir=output_dir or DEFAULT_OUTPUT_DIR,
        )

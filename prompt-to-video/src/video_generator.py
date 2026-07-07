from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Any
import replicate
import requests


def _slugify(text: str, max_length: int = 48) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:max_length] or "video"


def _extract_video_url(output: Any) -> str:
    if isinstance(output, str):
        return output
    if isinstance(output, list) and output:
        return _extract_video_url(output[0])
    if isinstance(output, dict):
        for key in ("video", "output", "url", "path"):
            if key in output:
                return _extract_video_url(output[key])
    raise ValueError(f"Unexpected Replicate output format: {output!r}")


def generate_video(
    *,
    prompt: str,
    model: str,
    output_dir: Path,
    duration: int = 5,
    aspect_ratio: str = "16:9",
) -> Path:
    """Generate a video from a text prompt using Replicate."""
    output_dir.mkdir(parents=True, exist_ok=True)

    client = replicate.Client()
    input_payload: dict[str, Any] = {"prompt": prompt}

    if "seedance" in model:
        input_payload.update({"duration": duration, "aspect_ratio": aspect_ratio})
    elif "minimax" in model:
        input_payload.update({"prompt_optimizer": True})

    prediction = client.run(model, input=input_payload)
    video_url = _extract_video_url(prediction)

    timestamp = int(time.time())
    filename = f"{timestamp}-{_slugify(prompt)}.mp4"
    destination = output_dir / filename

    response = requests.get(video_url, timeout=120)
    response.raise_for_status()
    destination.write_bytes(response.content)

    return destination

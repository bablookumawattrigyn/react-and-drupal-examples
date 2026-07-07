"""Text-to-video generation via Replicate.

Replicate hosts several text-to-video models behind one simple API.
The default model here (wan-2.1) is fast and cheap; you can swap in any
other text-to-video model on Replicate by passing ``model=``.
"""

from __future__ import annotations

import os
from pathlib import Path

import replicate
import requests

DEFAULT_MODEL = "wavespeedai/wan-2.1-t2v-480p"


def generate_video(
    prompt: str,
    output_path: str | Path = "output.mp4",
    model: str | None = None,
    **model_kwargs,
) -> Path:
    """Render ``prompt`` with a text-to-video model and save the MP4.

    Requires the REPLICATE_API_TOKEN environment variable.
    Extra keyword arguments are forwarded to the model (e.g.
    ``num_frames``, ``fps``, ``seed`` — see the model page on Replicate).
    """
    if not os.getenv("REPLICATE_API_TOKEN"):
        raise RuntimeError(
            "REPLICATE_API_TOKEN is not set. Get a token at "
            "https://replicate.com/account/api-tokens and add it to your .env"
        )

    output = replicate.run(
        model or os.getenv("REPLICATE_VIDEO_MODEL", DEFAULT_MODEL),
        input={"prompt": prompt, **model_kwargs},
    )

    # Depending on the model, output is a FileOutput, a URL string, or a
    # list of either.
    if isinstance(output, list):
        output = output[0]

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if hasattr(output, "read"):  # replicate.helpers.FileOutput
        output_path.write_bytes(output.read())
    else:  # plain URL
        resp = requests.get(str(output), timeout=300)
        resp.raise_for_status()
        output_path.write_bytes(resp.content)

    return output_path

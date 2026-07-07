"""Prompt-to-Video: turn a text prompt into a narrated slideshow video.

The pipeline is:

    prompt --(LangChain LLM)--> structured script (scenes)
           --(Pillow / image model)--> one image per scene
           --(gTTS / silent)--> narration audio per scene
           --(moviepy)--> final .mp4 video

Every stage has an offline fallback so the project runs end-to-end even
without any API keys or network access.
"""

from .models import Scene, VideoScript
from .config import Settings
from .pipeline import generate_video

__all__ = ["Scene", "VideoScript", "Settings", "generate_video"]
__version__ = "0.1.0"

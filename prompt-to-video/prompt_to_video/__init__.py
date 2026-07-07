"""prompt_to_video - turn a short text prompt into a generated video.

Pipeline:
    1. A LangChain chain (LLM) expands the user's prompt into a rich,
       cinematic video-generation prompt.
    2. A text-to-video model hosted on Replicate renders the video.
    3. The resulting MP4 is downloaded to disk.
"""

from .chain import build_prompt_enhancer_chain, enhance_prompt
from .video import generate_video

__all__ = ["build_prompt_enhancer_chain", "enhance_prompt", "generate_video"]

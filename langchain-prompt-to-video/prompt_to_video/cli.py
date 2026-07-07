"""Command-line interface for the prompt-to-video pipeline."""

from __future__ import annotations

import argparse
import sys

from .config import Settings
from .pipeline import generate_video


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prompt-to-video",
        description="Convert a text prompt into a narrated slideshow video using LangChain.",
    )
    parser.add_argument("prompt", help="The idea/topic to turn into a video.")
    parser.add_argument(
        "-o",
        "--output",
        default="output/video.mp4",
        help="Path to the output .mp4 file (default: output/video.mp4).",
    )
    parser.add_argument(
        "--image-backend",
        choices=["local", "openai"],
        help="Override image backend (default from env / 'local').",
    )
    parser.add_argument(
        "--tts-backend",
        choices=["gtts", "none"],
        help="Override text-to-speech backend (default from env / 'gtts').",
    )
    parser.add_argument("--min-scenes", type=int, default=3, help="Minimum number of scenes.")
    parser.add_argument("--max-scenes", type=int, default=6, help="Maximum number of scenes.")
    parser.add_argument("--width", type=int, default=1280, help="Video width in pixels.")
    parser.add_argument("--height", type=int, default=720, help="Video height in pixels.")
    parser.add_argument("--fps", type=int, default=24, help="Frames per second.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    settings = Settings.from_env()
    if args.image_backend:
        settings.image_backend = args.image_backend
    if args.tts_backend:
        settings.tts_backend = args.tts_backend
    settings.width = args.width
    settings.height = args.height
    settings.fps = args.fps

    if not settings.has_openai:
        print(
            "[cli] No OPENAI_API_KEY found -> using the offline script generator.\n"
            "[cli] Set OPENAI_API_KEY (see .env.example) for LLM-authored scripts."
        )

    result = generate_video(
        args.prompt,
        output=args.output,
        settings=settings,
        min_scenes=args.min_scenes,
        max_scenes=args.max_scenes,
    )

    print("\nVideo created successfully!")
    print(f"  Title : {result.script.title}")
    print(f"  Scenes: {len(result.script.scenes)}")
    print(f"  Output: {result.video_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

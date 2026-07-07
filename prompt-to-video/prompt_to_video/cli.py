"""Command-line interface: python -m prompt_to_video "your idea here"."""

from __future__ import annotations

import argparse
import sys

from dotenv import load_dotenv

from .chain import enhance_prompt
from .video import generate_video


def main(argv: list[str] | None = None) -> int:
    load_dotenv()

    parser = argparse.ArgumentParser(
        prog="prompt-to-video",
        description="Turn a short text prompt into an AI-generated video.",
    )
    parser.add_argument("prompt", help="What the video should show")
    parser.add_argument(
        "-o", "--output", default="output.mp4", help="Output file (default: output.mp4)"
    )
    parser.add_argument(
        "--no-enhance",
        action="store_true",
        help="Skip the LangChain prompt-enhancement step and send the raw prompt",
    )
    parser.add_argument("--llm-model", default=None, help="Chat model for enhancement")
    parser.add_argument(
        "--video-model", default=None, help="Replicate text-to-video model to use"
    )
    args = parser.parse_args(argv)

    prompt = args.prompt
    if not args.no_enhance:
        print("Enhancing prompt with LangChain...")
        prompt = enhance_prompt(args.prompt, model=args.llm_model)
        print(f"\nEnhanced prompt:\n  {prompt}\n")

    print("Generating video (this can take a few minutes)...")
    path = generate_video(prompt, output_path=args.output, model=args.video_model)
    print(f"Done! Video saved to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

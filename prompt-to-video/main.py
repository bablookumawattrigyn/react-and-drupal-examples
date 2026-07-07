#!/usr/bin/env python3
"""CLI entry point for the LangChain prompt-to-video pipeline."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.chain import run_pipeline
from src.config import Settings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a text prompt into a video using LangChain + Replicate."
    )
    parser.add_argument(
        "prompt",
        help='Text description of the video to generate, e.g. "A cat surfing at sunset".',
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory where the generated MP4 will be saved (default: output/).",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=5,
        help="Target video length in seconds (model-dependent, default: 5).",
    )
    parser.add_argument(
        "--aspect-ratio",
        default="16:9",
        help='Video aspect ratio, e.g. "16:9" or "9:16" (default: 16:9).',
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        settings = Settings.from_env(output_dir=args.output_dir)
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    print("Enhancing prompt with LangChain...")
    print(f"  Input: {args.prompt}")

    try:
        result = run_pipeline(
            args.prompt,
            settings,
            duration=args.duration,
            aspect_ratio=args.aspect_ratio,
        )
    except Exception as exc:
        print(f"Pipeline failed: {exc}", file=sys.stderr)
        return 1

    print("\nEnhanced prompt:")
    print(f"  {result.enhanced_prompt}")
    print(f"\nVideo saved to: {result.video_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

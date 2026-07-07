"""Command-line entry point: turn a prompt into a video.

Usage:
    python -m prompt_to_video.cli "A curious robot exploring an ancient jungle temple"
"""

from __future__ import annotations

import argparse
import shutil
import tempfile
from pathlib import Path

from .config import settings
from .image_generator import generate_dalle_images, generate_slide_images
from .models import Storyboard
from .narration import generate_all_narration
from .script_generator import generate_storyboard, generate_storyboard_offline
from .video_builder import build_video


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert a text prompt into a short narrated video.")
    parser.add_argument("prompt", help="The topic/prompt to turn into a video.")
    parser.add_argument("-o", "--output", default="output/video.mp4", help="Path to write the final MP4.")
    parser.add_argument("--num-scenes", type=int, default=5, help="Number of scenes to generate (default: 5).")
    parser.add_argument("--model", default=settings.default_model, help="OpenAI chat model for scriptwriting.")
    parser.add_argument("--temperature", type=float, default=settings.default_temperature)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip the LLM entirely and use a heuristic, no-API-key storyboard generator.",
    )
    parser.add_argument(
        "--image-backend",
        choices=["slides", "dalle"],
        default="slides",
        help="'slides' renders local gradient slides (no API key needed); "
        "'dalle' calls OpenAI's image API (needs OPENAI_API_KEY).",
    )
    parser.add_argument("--no-narration", action="store_true", help="Disable spoken narration audio.")
    parser.add_argument("--lang", default="en", help="Narration language code for gTTS (default: en).")
    parser.add_argument("--width", type=int, default=settings.video_width)
    parser.add_argument("--height", type=int, default=settings.video_height)
    parser.add_argument("--fps", type=int, default=settings.video_fps)
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="Keep the intermediate images/audio directory instead of deleting it.",
    )
    return parser.parse_args(argv)


def build_storyboard(args: argparse.Namespace) -> Storyboard:
    use_llm = not args.offline and settings.has_openai_key
    if not use_llm:
        reason = "explicitly requested" if args.offline else "no OPENAI_API_KEY configured"
        print(f"[1/4] Generating storyboard offline ({reason})...")
        return generate_storyboard_offline(args.prompt, num_scenes=args.num_scenes)

    print(f"[1/4] Generating storyboard with {args.model} via LangChain...")
    return generate_storyboard(
        args.prompt,
        num_scenes=args.num_scenes,
        model=args.model,
        temperature=args.temperature,
    )


def run(args: argparse.Namespace) -> Path:
    storyboard = build_storyboard(args)
    print(f"      Title: {storyboard.title}")
    for i, scene in enumerate(storyboard.scenes):
        print(f"      Scene {i + 1}: {scene.caption}")

    temp_dir = Path(tempfile.mkdtemp(prefix="prompt_to_video_"))
    try:
        size = (args.width, args.height)

        print(f"[2/4] Rendering {len(storyboard.scenes)} scene images ({args.image_backend})...")
        if args.image_backend == "dalle":
            if not settings.has_openai_key:
                raise SystemExit("--image-backend dalle requires OPENAI_API_KEY to be set.")
            image_paths = generate_dalle_images(storyboard.scenes, temp_dir / "images", size=size)
        else:
            image_paths = generate_slide_images(
                storyboard.scenes, temp_dir / "images", size=size, title=storyboard.title
            )

        if args.no_narration:
            print("[3/4] Skipping narration audio (--no-narration).")
            audio_paths: list[Path | None] = [None] * len(storyboard.scenes)
        else:
            print("[3/4] Generating narration audio with gTTS...")
            audio_paths = generate_all_narration(
                [scene.caption for scene in storyboard.scenes],
                temp_dir / "audio",
                lang=args.lang,
            )

        print("[4/4] Assembling final video with moviepy...")
        output_path = Path(args.output)
        build_video(storyboard, image_paths, audio_paths, output_path, fps=args.fps)

        print(f"\nDone! Video written to: {output_path.resolve()}")
        return output_path
    finally:
        if args.keep_temp:
            print(f"(Intermediate assets kept at: {temp_dir})")
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    run(args)


if __name__ == "__main__":
    main()

"""Generate a video from a text prompt using LangChain and Replicate."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import replicate
import requests
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


DEFAULT_MODEL = "minimax/video-01"
DEFAULT_OUTPUT = Path("outputs/video.mp4")


def build_video_prompt(user_prompt: str) -> str:
    """Use LangChain to transform a brief idea into a video model prompt."""
    prompt_template = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You write concise, vivid prompts for text-to-video generation. "
                "Include subject, action, environment, camera movement, lighting, "
                "style, and mood. Return only the final prompt.",
            ),
            ("human", "{user_prompt}"),
        ]
    )
    model = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.7)
    chain = prompt_template | model | StrOutputParser()
    return chain.invoke({"user_prompt": user_prompt}).strip()


def parse_extra_model_inputs(raw_json: str | None) -> dict[str, Any]:
    """Parse optional JSON inputs for provider-specific Replicate models."""
    if not raw_json:
        return {}

    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise ValueError(f"--model-inputs must be valid JSON: {exc}") from exc

    if not isinstance(parsed, dict):
        raise ValueError("--model-inputs must be a JSON object")

    return parsed


def run_video_model(model_name: str, video_prompt: str, extra_inputs: dict[str, Any]) -> Any:
    """Run the configured Replicate model."""
    model_inputs = {"prompt": video_prompt, **extra_inputs}
    return replicate.run(model_name, input=model_inputs)


def find_video_url(output: Any) -> str:
    """Extract a downloadable URL from the Replicate response."""
    if isinstance(output, str):
        return output

    if hasattr(output, "url"):
        return str(output.url)

    if isinstance(output, list):
        for item in output:
            try:
                return find_video_url(item)
            except ValueError:
                continue

    if isinstance(output, dict):
        for key in ("video", "url", "output"):
            if key in output:
                try:
                    return find_video_url(output[key])
                except ValueError:
                    continue

    raise ValueError(f"Could not find a video URL in Replicate output: {output!r}")


def download_video(video_url: str, output_path: Path) -> Path:
    """Download the generated video to disk."""
    parsed_url = urlparse(video_url)
    if parsed_url.scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported video URL: {video_url}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(video_url, timeout=300)
    response.raise_for_status()
    output_path.write_bytes(response.content)
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a text prompt into a video with LangChain and Replicate."
    )
    parser.add_argument("prompt", help="Short idea to turn into a video.")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Path for the downloaded video. Defaults to {DEFAULT_OUTPUT}.",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("VIDEO_MODEL", DEFAULT_MODEL),
        help=f"Replicate model to run. Defaults to {DEFAULT_MODEL}.",
    )
    parser.add_argument(
        "--model-inputs",
        help="Additional Replicate model inputs as a JSON object.",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is required for LangChain prompt generation.")
    if not os.getenv("REPLICATE_API_TOKEN"):
        raise RuntimeError("REPLICATE_API_TOKEN is required for video generation.")

    extra_inputs = parse_extra_model_inputs(args.model_inputs)

    print("Creating detailed video prompt with LangChain...")
    video_prompt = build_video_prompt(args.prompt)
    print(f"\nGenerated prompt:\n{video_prompt}\n")

    print(f"Generating video with Replicate model: {args.model}")
    model_output = run_video_model(args.model, video_prompt, extra_inputs)
    video_url = find_video_url(model_output)

    saved_path = download_video(video_url, args.output)
    print(f"Video saved to: {saved_path}")


if __name__ == "__main__":
    main()

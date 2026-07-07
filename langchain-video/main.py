import argparse
import hashlib
import os
import textwrap
from pathlib import Path
from typing import List

import imageio.v2 as imageio
import numpy as np
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI
from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel, Field


class Scene(BaseModel):
    caption: str = Field(description="On-screen description for this scene")
    duration_seconds: int = Field(
        ge=2, le=8, description="How long this scene should stay on screen"
    )


class VideoPlan(BaseModel):
    title: str
    scenes: List[Scene]


def heuristic_plan(user_prompt: str) -> VideoPlan:
    parts = [p.strip() for p in user_prompt.replace("!", ".").split(".") if p.strip()]
    if not parts:
        parts = [user_prompt.strip() or "An inspirational short story."]

    scenes = []
    for part in parts[:4]:
        scenes.append(Scene(caption=part[:140], duration_seconds=3))

    if len(scenes) == 1:
        scenes.append(
            Scene(
                caption=f"Closing shot: {scenes[0].caption[:100]}",
                duration_seconds=3,
            )
        )
    return VideoPlan(title="Prompt Video", scenes=scenes)


def build_chain():
    parser = PydanticOutputParser(pydantic_object=VideoPlan)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "You are a creative storyboard generator. Convert user prompts into"
                    " short video scenes.\n{format_instructions}"
                ),
            ),
            ("human", "Prompt: {user_prompt}"),
        ]
    ).partial(format_instructions=parser.get_format_instructions())

    if os.getenv("OPENAI_API_KEY"):
        model = ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.7,
        )
        return prompt | model | parser

    # Fallback path keeps the project runnable without API keys.
    return RunnableLambda(lambda x: heuristic_plan(x["user_prompt"]))


def wrapped_lines(text: str, width: int = 42) -> str:
    return textwrap.fill(text, width=width)


def background_color(seed_text: str):
    digest = hashlib.md5(seed_text.encode("utf-8")).hexdigest()
    return tuple(int(digest[i : i + 2], 16) for i in (0, 2, 4))


def make_frame(plan_title: str, scene_text: str, index: int, total: int):
    width, height = 1280, 720
    img = Image.new("RGB", (width, height), color=background_color(scene_text))
    draw = ImageDraw.Draw(img)

    try:
        title_font = ImageFont.truetype("DejaVuSans-Bold.ttf", 52)
        body_font = ImageFont.truetype("DejaVuSans.ttf", 38)
    except OSError:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()

    title = wrapped_lines(plan_title, 28)
    body = wrapped_lines(scene_text, 44)
    footer = f"Scene {index}/{total}"

    draw.rectangle([(60, 60), (1220, 660)], fill=(0, 0, 0, 120))
    draw.multiline_text((100, 120), title, fill=(255, 255, 255), font=title_font, spacing=8)
    draw.multiline_text((100, 280), body, fill=(240, 240, 240), font=body_font, spacing=10)
    draw.text((100, 610), footer, fill=(200, 200, 200), font=body_font)

    return np.array(img)


def render_video(plan: VideoPlan, output_path: Path, fps: int = 12) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with imageio.get_writer(
        output_path.as_posix(),
        fps=fps,
        codec="libx264",
        quality=8,
        macro_block_size=None,
    ) as writer:
        total = len(plan.scenes)
        for idx, scene in enumerate(plan.scenes, start=1):
            frame = make_frame(plan.title, scene.caption, idx, total)
            frame_count = max(scene.duration_seconds * fps, fps)
            for _ in range(frame_count):
                writer.append_data(frame)


def main():
    parser = argparse.ArgumentParser(description="Convert a text prompt into a short video.")
    parser.add_argument("--prompt", required=True, help="Prompt used to create the video.")
    parser.add_argument(
        "--output",
        default="output/prompt_video.mp4",
        help="Path where the MP4 file will be written.",
    )
    parser.add_argument("--fps", default=12, type=int, help="Frames per second.")
    args = parser.parse_args()

    chain = build_chain()
    plan = chain.invoke({"user_prompt": args.prompt})
    if not isinstance(plan, VideoPlan):
        plan = VideoPlan.model_validate(plan)

    output_path = Path(args.output)
    render_video(plan, output_path, fps=args.fps)

    if not os.getenv("OPENAI_API_KEY"):
        print("OPENAI_API_KEY not set: used heuristic LangChain fallback planner.")
    print(f"Video generated: {output_path.resolve()}")


if __name__ == "__main__":
    main()

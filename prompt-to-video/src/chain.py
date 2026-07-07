from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from src.config import Settings
from src.video_generator import generate_video


ENHANCE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are a creative director for AI video generation. "
                "Turn the user's idea into a vivid, concrete video prompt. "
                "Include subject, setting, camera movement, lighting, mood, "
                "and motion details. Keep the result under 120 words."
            ),
        ),
        ("human", "{user_prompt}"),
    ]
)


@dataclass
class PipelineResult:
    user_prompt: str
    enhanced_prompt: str
    video_path: Path


def build_enhancement_chain(settings: Settings):
    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0.7,
    )
    return ENHANCE_PROMPT | llm | StrOutputParser()


def run_pipeline(
    user_prompt: str,
    settings: Settings,
    *,
    duration: int = 5,
    aspect_ratio: str = "16:9",
) -> PipelineResult:
    """Enhance a prompt with LangChain, then generate a video."""
    enhance_chain = build_enhancement_chain(settings)
    enhanced_prompt = enhance_chain.invoke({"user_prompt": user_prompt})

    video_path = generate_video(
        prompt=enhanced_prompt,
        model=settings.replicate_video_model,
        output_dir=settings.output_dir,
        duration=duration,
        aspect_ratio=aspect_ratio,
    )

    return PipelineResult(
        user_prompt=user_prompt,
        enhanced_prompt=enhanced_prompt,
        video_path=video_path,
    )

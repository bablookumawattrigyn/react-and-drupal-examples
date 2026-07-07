"""Turn a free-form prompt into a structured :class:`VideoScript`.

Primary path: a LangChain chain (prompt template -> ChatOpenAI -> structured
output). If no OpenAI key is configured or the call fails, a deterministic
offline generator is used so the pipeline always produces a script.
"""

from __future__ import annotations

import re
import textwrap
from typing import List

from .config import Settings
from .models import Scene, VideoScript

SYSTEM_PROMPT = textwrap.dedent(
    """\
    You are a creative video director. Given a short idea from the user, you
    plan a concise narrated video made of a handful of scenes.

    Rules:
    - Produce between {min_scenes} and {max_scenes} scenes.
    - Each scene has: a short punchy title, one or two sentences of narration
      (spoken aloud), and a vivid visual description of the background.
    - Keep narration natural and easy to read aloud.
    - The whole video should tell a coherent, engaging story about the idea.
    """
)

HUMAN_PROMPT = "Create a video script about: {prompt}"


def _build_langchain_script(prompt: str, settings: Settings, min_scenes: int, max_scenes: int) -> VideoScript:
    """Generate a script using LangChain + ChatOpenAI structured output."""
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(
        model=settings.model,
        temperature=0.7,
        api_key=settings.openai_api_key,
    )
    structured_llm = llm.with_structured_output(VideoScript)

    template = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", HUMAN_PROMPT),
        ]
    )

    chain = template | structured_llm
    script: VideoScript = chain.invoke(
        {
            "prompt": prompt,
            "min_scenes": min_scenes,
            "max_scenes": max_scenes,
        }
    )

    if not script.scenes:
        raise ValueError("LLM returned an empty script")
    return script


def _split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def _offline_script(prompt: str, min_scenes: int, max_scenes: int) -> VideoScript:
    """A dependency-free, deterministic fallback script generator.

    It does not "understand" the prompt, but it produces a clean, coherent
    narrated structure (intro / key points / outro) so the full pipeline can
    run and be tested without any API keys.
    """
    prompt = prompt.strip().rstrip(".")
    topic = prompt if prompt else "an interesting idea"
    title = topic[:1].upper() + topic[1:]

    # Use any sentences already present in the prompt as talking points,
    # otherwise fabricate a light three-beat structure.
    sentences = _split_sentences(prompt)
    if len(sentences) < 2:
        points = [
            f"Let's explore {topic}.",
            f"Here is what makes {topic} worth your attention.",
            f"And that is the story of {topic}.",
        ]
    else:
        points = sentences

    scenes: List[Scene] = []

    scenes.append(
        Scene(
            title=title,
            narration=f"Welcome. Today we're talking about {topic}.",
            visual=f"A bold title card introducing {topic}, cinematic lighting.",
            duration=4.0,
        )
    )

    for i, point in enumerate(points, start=1):
        scenes.append(
            Scene(
                title=f"Point {i}",
                narration=point,
                visual=f"An illustrative background related to: {point}",
                duration=5.0,
            )
        )
        if len(scenes) >= max_scenes - 1:
            break

    scenes.append(
        Scene(
            title="Thanks for watching",
            narration=f"Thanks for watching this short video about {topic}.",
            visual="A calm closing card with a soft gradient background.",
            duration=4.0,
        )
    )

    # Enforce minimum scene count.
    while len(scenes) < min_scenes:
        scenes.insert(
            -1,
            Scene(
                title=f"More on {title}",
                narration=f"There's even more to say about {topic}.",
                visual=f"Another angle on {topic}.",
                duration=4.0,
            ),
        )

    return VideoScript(title=title, scenes=scenes)


def generate_script(
    prompt: str,
    settings: Settings | None = None,
    *,
    min_scenes: int = 3,
    max_scenes: int = 6,
) -> VideoScript:
    """Generate a :class:`VideoScript` from a prompt.

    Uses LangChain + OpenAI when an API key is available, otherwise falls back
    to a deterministic offline generator.
    """
    settings = settings or Settings.from_env()

    if settings.has_openai:
        try:
            return _build_langchain_script(prompt, settings, min_scenes, max_scenes)
        except Exception as exc:  # noqa: BLE001 - fall back gracefully
            print(f"[script] LLM generation failed ({exc}); using offline fallback.")

    return _offline_script(prompt, min_scenes, max_scenes)

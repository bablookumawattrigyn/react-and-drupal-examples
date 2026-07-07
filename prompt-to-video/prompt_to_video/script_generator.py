"""Turn a single free-text prompt into a structured :class:`Storyboard`.

Two backends are provided:

* :func:`generate_storyboard` uses a LangChain chain (``ChatPromptTemplate |
  ChatOpenAI | PydanticOutputParser``) to ask an LLM to break the prompt into
  scenes. This gives the best, most creative results but requires an
  ``OPENAI_API_KEY``.
* :func:`generate_storyboard_offline` is a pure-Python, dependency-free
  fallback that heuristically splits the prompt into scenes. It requires no
  network access or API key, which keeps the project runnable/testable in
  offline environments and CI.
"""

from __future__ import annotations

import re
import textwrap

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate

from .models import Scene, Storyboard

SYSTEM_PROMPT = """\
You are an expert short-form video director and scriptwriter.

Given a single topic or prompt from the user, write a short video storyboard:
- Come up with a short, catchy title for the video.
- Break the story into a sequence of scenes (shots). Each scene needs:
  - "caption": a short line of narration/on-screen text (max ~2 sentences).
  - "visual_description": a vivid, concrete description of what should be
    shown on screen (subject, setting, mood, colors).
  - "duration_seconds": how long the scene should stay on screen (between 3
    and 8 seconds).
- Keep the whole video concise: {num_scenes} scenes total.
- Make sure the scenes flow logically from a hook/intro to a conclusion.

{format_instructions}
"""


def build_storyboard_chain(llm, num_scenes: int):
    """Build a LangChain chain that produces a :class:`Storyboard` from a prompt."""

    parser = PydanticOutputParser(pydantic_object=Storyboard)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Video topic / prompt: {prompt}"),
        ]
    ).partial(
        format_instructions=parser.get_format_instructions(),
        num_scenes=num_scenes,
    )
    return prompt | llm | parser


def generate_storyboard(
    prompt: str,
    num_scenes: int = 5,
    model: str = "gpt-4o-mini",
    temperature: float = 0.7,
) -> Storyboard:
    """Generate a storyboard from ``prompt`` using LangChain + OpenAI.

    Requires ``OPENAI_API_KEY`` to be set in the environment.
    """

    # Imported lazily so the offline code path never requires this dependency
    # to be configured (e.g. no API key needed for `--offline` runs/tests).
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(model=model, temperature=temperature)
    chain = build_storyboard_chain(llm, num_scenes)
    return chain.invoke({"prompt": prompt})


def generate_storyboard_offline(prompt: str, num_scenes: int = 5) -> Storyboard:
    """Deterministically build a storyboard from ``prompt`` without any LLM call.

    This is a heuristic fallback used when no ``OPENAI_API_KEY`` is configured
    (or when ``--offline`` is passed on the CLI), so the pipeline stays fully
    runnable and testable without network access.
    """

    prompt = prompt.strip()
    title = _make_title(prompt)

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", prompt) if s.strip()]
    if not sentences:
        sentences = [prompt]

    scenes: list[Scene] = []

    # Intro scene always introduces the topic.
    scenes.append(
        Scene(
            caption=f"Let's talk about {prompt.rstrip('.')}.",
            visual_description=f"An establishing shot introducing the topic: {prompt}.",
            duration_seconds=4.0,
        )
    )

    remaining = max(num_scenes - 2, 0)
    if remaining > 0:
        chunks = _chunk_sentences(sentences, remaining)
        for chunk in chunks:
            text = " ".join(chunk).strip()
            if not text:
                continue
            scenes.append(
                Scene(
                    caption=textwrap.shorten(text, width=140, placeholder="..."),
                    visual_description=f"A scene visually depicting: {text}",
                    duration_seconds=4.5,
                )
            )

    # Outro scene wraps things up.
    scenes.append(
        Scene(
            caption="Thanks for watching!",
            visual_description="A friendly closing shot that wraps up the video.",
            duration_seconds=3.0,
        )
    )

    return Storyboard(title=title, scenes=scenes)


def _make_title(prompt: str) -> str:
    words = prompt.strip().rstrip(".").split()
    title = " ".join(words[:8])
    return title[:1].upper() + title[1:] if title else "Untitled Video"


def _chunk_sentences(sentences: list[str], num_chunks: int) -> list[list[str]]:
    """Split ``sentences`` into ``num_chunks`` roughly-even, ordered groups."""

    if num_chunks <= 0:
        return []
    if len(sentences) <= num_chunks:
        return [[s] for s in sentences] + [[] for _ in range(num_chunks - len(sentences))]

    chunk_size = (len(sentences) + num_chunks - 1) // num_chunks
    return [sentences[i : i + chunk_size] for i in range(0, len(sentences), chunk_size)]

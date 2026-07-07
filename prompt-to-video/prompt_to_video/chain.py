"""LangChain chain that turns a short user prompt into a detailed
video-generation prompt.

Text-to-video models produce dramatically better results when given a
rich, cinematic description (subject, motion, camera work, lighting,
style) instead of a bare idea. This module uses an LLM to do that
expansion automatically.
"""

from __future__ import annotations

import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

SYSTEM_PROMPT = """\
You are an expert prompt engineer for text-to-video AI models.

Rewrite the user's idea as ONE detailed video-generation prompt.
Include, in natural flowing language:
- the main subject and what it is doing (clear motion/action)
- the setting and time of day
- camera work (e.g. slow dolly-in, aerial tracking shot, handheld)
- lighting and mood
- a visual style (e.g. cinematic, photorealistic, 35mm film, anime)

Rules:
- Output ONLY the rewritten prompt, no preamble or quotes.
- Keep it under 120 words.
- Do not mention audio; the model generates silent video.
"""


def build_prompt_enhancer_chain(model: str | None = None, temperature: float = 0.7):
    """Return a LangChain runnable: {"idea": str} -> enhanced prompt (str)."""
    llm = ChatOpenAI(
        model=model or os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=temperature,
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "{idea}"),
        ]
    )
    return prompt | llm | StrOutputParser()


def enhance_prompt(idea: str, model: str | None = None) -> str:
    """Expand a short idea into a detailed video-generation prompt."""
    chain = build_prompt_enhancer_chain(model=model)
    return chain.invoke({"idea": idea}).strip()

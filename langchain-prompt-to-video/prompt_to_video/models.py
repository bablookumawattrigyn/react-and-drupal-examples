"""Data models describing a generated video script."""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class Scene(BaseModel):
    """A single scene in the video."""

    title: str = Field(..., description="Short on-screen title for the scene.")
    narration: str = Field(
        ..., description="The sentence(s) spoken/read aloud during this scene."
    )
    visual: str = Field(
        ...,
        description="A concise description of the visual/background for this scene.",
    )
    duration: float = Field(
        default=4.0,
        ge=1.0,
        le=30.0,
        description="Fallback duration in seconds when there is no narration audio.",
    )


class VideoScript(BaseModel):
    """The full script produced from a user prompt."""

    title: str = Field(..., description="Overall title of the video.")
    scenes: List[Scene] = Field(default_factory=list)

    @property
    def full_narration(self) -> str:
        return " ".join(scene.narration for scene in self.scenes)

"""Pydantic data models shared across the pipeline."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Scene(BaseModel):
    """A single shot/slide in the generated video."""

    caption: str = Field(
        description="Short on-screen caption / narration line for this scene (max ~2 sentences)."
    )
    visual_description: str = Field(
        description="Vivid, concrete description of what should be shown on screen for this scene."
    )
    duration_seconds: float = Field(
        default=4.0,
        ge=1.0,
        le=15.0,
        description="How long this scene should stay on screen, in seconds.",
    )


class Storyboard(BaseModel):
    """The full storyboard for a generated video: a title plus an ordered list of scenes."""

    title: str = Field(description="A short, catchy title for the whole video.")
    scenes: list[Scene] = Field(description="Ordered list of scenes making up the video.")

    @property
    def total_duration(self) -> float:
        return sum(scene.duration_seconds for scene in self.scenes)

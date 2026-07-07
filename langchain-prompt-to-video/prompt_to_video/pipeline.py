"""End-to-end pipeline: prompt -> script -> images -> audio -> video."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from .audio_generator import synthesize_scene_audio
from .config import Settings
from .image_generator import render_scene_image
from .models import VideoScript
from .script_generator import generate_script
from .video_builder import build_video


@dataclass
class PipelineResult:
    script: VideoScript
    video_path: Path
    work_dir: Path


def generate_video(
    prompt: str,
    output: str | Path = "output/video.mp4",
    settings: Optional[Settings] = None,
    *,
    min_scenes: int = 3,
    max_scenes: int = 6,
) -> PipelineResult:
    """Run the full prompt-to-video pipeline and return the result."""
    settings = settings or Settings.from_env()
    output = Path(output)
    work_dir = output.parent / (output.stem + "_assets")
    work_dir.mkdir(parents=True, exist_ok=True)

    print(f"[pipeline] Generating script for prompt: {prompt!r}")
    script = generate_script(prompt, settings, min_scenes=min_scenes, max_scenes=max_scenes)
    print(f"[pipeline] Script '{script.title}' with {len(script.scenes)} scene(s).")

    # Persist the script for transparency / debugging.
    (work_dir / "script.json").write_text(
        json.dumps(script.model_dump(), indent=2), encoding="utf-8"
    )

    scene_assets: List[Tuple[Path, Optional[Path], float]] = []
    for i, scene in enumerate(script.scenes, start=1):
        print(f"[pipeline] Scene {i}/{len(script.scenes)}: {scene.title}")
        image_path = render_scene_image(scene, settings, work_dir / f"scene_{i:02d}.png")
        audio_path = synthesize_scene_audio(scene, settings, work_dir / f"scene_{i:02d}.mp3")
        scene_assets.append((image_path, audio_path, scene.duration))

    print("[pipeline] Assembling video...")
    video_path = build_video(scene_assets, settings, output)
    print(f"[pipeline] Done -> {video_path}")

    return PipelineResult(script=script, video_path=video_path, work_dir=work_dir)

from pathlib import Path

from prompt_to_video.image_generator import generate_slide_images, render_slide
from prompt_to_video.models import Scene


def test_render_slide_returns_correct_size():
    scene = Scene(
        caption="A robot wanders through a glowing jungle temple.",
        visual_description="A shiny robot in an overgrown ancient temple, dramatic lighting.",
        duration_seconds=4.0,
    )
    img = render_slide(scene, size=(640, 360), title="My Video")
    assert img.size == (640, 360)
    assert img.mode == "RGB"


def test_generate_slide_images_writes_one_file_per_scene(tmp_path: Path):
    scenes = [
        Scene(caption=f"Scene {i}", visual_description=f"Description {i}", duration_seconds=3.0)
        for i in range(4)
    ]
    paths = generate_slide_images(scenes, tmp_path / "images", size=(320, 180), title="Title")
    assert len(paths) == 4
    for p in paths:
        assert p.exists()
        assert p.suffix == ".png"

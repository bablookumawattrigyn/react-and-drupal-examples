from pathlib import Path

from prompt_to_video.image_generator import generate_slide_images
from prompt_to_video.models import Scene, Storyboard
from prompt_to_video.video_builder import build_video


def test_build_video_creates_mp4_without_audio(tmp_path: Path):
    scenes = [
        Scene(caption="Hello there!", visual_description="A warm greeting scene.", duration_seconds=1.0),
        Scene(caption="Goodbye!", visual_description="A friendly farewell scene.", duration_seconds=1.0),
    ]
    storyboard = Storyboard(title="Test Video", scenes=scenes)

    image_paths = generate_slide_images(scenes, tmp_path / "images", size=(320, 180), title=storyboard.title)
    audio_paths = [None, None]

    output_path = tmp_path / "out" / "video.mp4"
    result = build_video(storyboard, image_paths, audio_paths, output_path, fps=10)

    assert result == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0

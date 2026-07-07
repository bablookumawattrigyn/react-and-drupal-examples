from prompt_to_video.models import Storyboard
from prompt_to_video.script_generator import generate_storyboard_offline


def test_offline_storyboard_has_requested_scene_count():
    storyboard = generate_storyboard_offline(
        "A curious robot explores an ancient jungle temple. It finds a glowing map. "
        "The map leads to a hidden waterfall.",
        num_scenes=5,
    )
    assert isinstance(storyboard, Storyboard)
    assert len(storyboard.scenes) == 5
    assert storyboard.title
    assert all(scene.caption for scene in storyboard.scenes)
    assert all(scene.duration_seconds > 0 for scene in storyboard.scenes)


def test_offline_storyboard_handles_short_prompt():
    storyboard = generate_storyboard_offline("Coffee", num_scenes=3)
    assert len(storyboard.scenes) == 3
    assert storyboard.title.lower().startswith("coffee")


def test_offline_storyboard_minimum_two_scenes():
    storyboard = generate_storyboard_offline("Sunsets over the ocean.", num_scenes=1)
    # We always keep at least an intro + outro scene.
    assert len(storyboard.scenes) >= 2

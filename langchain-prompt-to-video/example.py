"""Minimal example of using the prompt-to-video pipeline programmatically.

Run:  python example.py
"""

from prompt_to_video import Settings, generate_video

if __name__ == "__main__":
    settings = Settings.from_env()

    result = generate_video(
        prompt="The benefits of drinking water every morning",
        output="output/morning_water.mp4",
        settings=settings,
    )

    print("Generated:", result.video_path)
    for scene in result.script.scenes:
        print(f"  - {scene.title}: {scene.narration}")

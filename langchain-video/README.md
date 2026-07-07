# LangChain Prompt-to-Video (Python)

Simple project that uses **LangChain** to convert a text prompt into a short MP4 video.

- If `OPENAI_API_KEY` is set, it uses a LangChain chat model to generate a structured scene plan.
- If no API key is available, it still runs using a LangChain fallback planner.
- The renderer creates scene cards and exports an `.mp4` file.

## Setup

```bash
cd langchain-video
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional (for AI scene planning):

```bash
export OPENAI_API_KEY="your_key_here"
export OPENAI_MODEL="gpt-4o-mini"
```

## Run

```bash
python main.py --prompt "A futuristic city at sunrise, then drones fly above the skyline"
```

Custom output path:

```bash
python main.py --prompt "A calm forest morning with birds and mist" --output output/forest.mp4
```

## How it works

1. LangChain turns your prompt into a structured `VideoPlan` (`title` + `scenes`).
2. Each scene is rendered into a stylized image frame with text.
3. Frames are stitched into an MP4 with `imageio-ffmpeg`.


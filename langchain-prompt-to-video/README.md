# Prompt → Video (LangChain + Python)

A simple, self-contained Python project that turns a **text prompt into a narrated
slideshow video** using [LangChain](https://python.langchain.com/).

```
prompt ──(LangChain LLM)──▶ structured script (scenes)
       ──(Pillow / image model)──▶ one image per scene
       ──(gTTS / silent)──▶ narration audio per scene
       ──(moviepy)──▶ final .mp4 video
```

Every stage has an **offline fallback**, so the pipeline runs end-to-end even
with **no API keys and no internet**:

| Stage            | With `OPENAI_API_KEY`         | Offline fallback                          |
| ---------------- | ----------------------------- | ----------------------------------------- |
| Script writing   | LangChain + `ChatOpenAI`      | Deterministic heuristic script            |
| Scene visuals    | OpenAI image model (optional) | Clean gradient text slides (Pillow)       |
| Narration        | gTTS (needs internet)         | Silent scenes with fixed durations        |
| Video assembly   | moviepy / ffmpeg              | moviepy / ffmpeg                          |

## Requirements

- Python 3.10+
- `ffmpeg` (moviepy uses it; `imageio-ffmpeg` bundles a copy automatically).

## Install

```bash
cd langchain-prompt-to-video
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Configure (optional)

Copy `.env.example` to `.env` and fill in what you want:

```bash
cp .env.example .env
```

- `OPENAI_API_KEY` — enables LangChain-authored, prompt-aware scripts.
  Without it, an offline script generator is used automatically.
- `PROMPT_TO_VIDEO_IMAGE_BACKEND` — `local` (default) or `openai`.
- `PROMPT_TO_VIDEO_TTS_BACKEND` — `gtts` (default) or `none` (silent video).

## Usage

### Command line

```bash
# Works with zero configuration (offline script + local slides).
python -m prompt_to_video "A short intro to black holes" -o output/black_holes.mp4

# Silent, fully offline run (no network at all):
python -m prompt_to_video "Why cats purr" --tts-backend none -o output/cats.mp4
```

Useful flags: `--min-scenes`, `--max-scenes`, `--width`, `--height`, `--fps`,
`--image-backend`, `--tts-backend`.

### Python API

```python
from prompt_to_video import Settings, generate_video

result = generate_video(
    prompt="The benefits of drinking water every morning",
    output="output/morning_water.mp4",
    settings=Settings.from_env(),
)
print(result.video_path)
```

Or run the bundled example:

```bash
python example.py
```

## How the LangChain part works

`prompt_to_video/script_generator.py` builds a small LangChain chain:

```python
template = ChatPromptTemplate.from_messages([("system", ...), ("human", ...)])
structured_llm = ChatOpenAI(model=...).with_structured_output(VideoScript)
chain = template | structured_llm
script = chain.invoke({"prompt": prompt, ...})
```

The `VideoScript` / `Scene` Pydantic models (`prompt_to_video/models.py`) define
the structured output: an overall title plus a list of scenes, each with a
title, narration line, visual description, and fallback duration.

## Project layout

```
langchain-prompt-to-video/
├── prompt_to_video/
│   ├── __init__.py
│   ├── __main__.py          # python -m prompt_to_video
│   ├── cli.py               # argparse CLI
│   ├── config.py            # env-driven settings
│   ├── models.py            # Scene / VideoScript (pydantic)
│   ├── script_generator.py  # LangChain chain + offline fallback
│   ├── image_generator.py   # Pillow slides / OpenAI images
│   ├── audio_generator.py   # gTTS narration
│   ├── video_builder.py     # moviepy assembly
│   └── pipeline.py          # orchestration
├── example.py
├── requirements.txt
├── pyproject.toml
└── .env.example
```

## Notes

- The offline slide renderer looks for DejaVu/Arial fonts and falls back to
  Pillow's default font if none are found.
- Generated media is written under `output/` and is git-ignored.

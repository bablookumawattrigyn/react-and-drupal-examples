# Prompt to Video (LangChain + Python)

A simple project that turns a short text prompt into an AI-generated video.

How it works:

1. **LangChain prompt enhancement** — a chat model (via `langchain-openai`)
   rewrites your short idea into a rich, cinematic video-generation prompt
   (subject, motion, camera work, lighting, style).
2. **Text-to-video generation** — the enhanced prompt is sent to a
   text-to-video model hosted on [Replicate](https://replicate.com)
   (default: `wavespeedai/wan-2.1-t2v-480p`).
3. **Download** — the resulting MP4 is saved to disk.

```
your idea ──► LangChain chain (LLM) ──► enhanced prompt ──► Replicate T2V model ──► output.mp4
```

## Setup

```bash
cd prompt-to-video
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in your keys
```

You need two API keys in `.env`:

- `OPENAI_API_KEY` — for the LangChain prompt-enhancement step
- `REPLICATE_API_TOKEN` — for the video model ([get one here](https://replicate.com/account/api-tokens))

## Usage

```bash
python -m prompt_to_video "a corgi surfing a big wave at sunset"
```

Example output:

```
Enhancing prompt with LangChain...

Enhanced prompt:
  A fluffy corgi rides a towering turquoise wave at golden hour, paws planted
  on a small surfboard, ears flapping as sea spray sparkles around it. The
  camera tracks alongside in a low aerial shot ... cinematic, photorealistic.

Generating video (this can take a few minutes)...
Done! Video saved to output.mp4
```

Options:

| Flag | Description |
|------|-------------|
| `-o, --output` | Output file path (default `output.mp4`) |
| `--no-enhance` | Skip the LangChain step and send your raw prompt |
| `--llm-model` | Chat model for enhancement (default `gpt-4o-mini`) |
| `--video-model` | Any text-to-video model on Replicate |

## Use it from Python

```python
from dotenv import load_dotenv
from prompt_to_video import enhance_prompt, generate_video

load_dotenv()

prompt = enhance_prompt("a paper boat sailing through a rainy city gutter")
generate_video(prompt, output_path="boat.mp4")
```

## Project layout

```
prompt-to-video/
├── prompt_to_video/
│   ├── __init__.py     # public API
│   ├── chain.py        # LangChain prompt-enhancement chain
│   ├── video.py        # Replicate text-to-video call + download
│   ├── cli.py          # command-line interface
│   └── __main__.py     # enables `python -m prompt_to_video`
├── requirements.txt
├── .env.example
└── README.md
```

## Swapping the video model

Any text-to-video model on Replicate works — pass it via `--video-model`
or set `REPLICATE_VIDEO_MODEL` in `.env`. Some options:

- `wavespeedai/wan-2.1-t2v-480p` (default — fast and cheap)
- `wavespeedai/wan-2.1-t2v-720p` (higher resolution)
- `minimax/video-01`
- `google/veo-2` (higher quality, more expensive)

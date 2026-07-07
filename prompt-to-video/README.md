# Prompt to Video (LangChain + Python)

A simple Python project that uses **LangChain** to enhance a text prompt, then generates a short video with **Replicate**.

## How it works

```mermaid
flowchart LR
    A[User prompt] --> B[LangChain chain]
    B --> C[Enhanced cinematic prompt]
    C --> D[Replicate video model]
    D --> E[MP4 in output/]
```

1. You provide a short text prompt.
2. A LangChain `ChatPromptTemplate` chain asks an OpenAI model to expand it into a detailed video description.
3. The enhanced prompt is sent to a Replicate text-to-video model.
4. The resulting MP4 is downloaded to the `output/` folder.

## Requirements

- Python 3.10+
- [OpenAI API key](https://platform.openai.com/api-keys) — used for prompt enhancement
- [Replicate API token](https://replicate.com/account/api-tokens) — used for video generation

## Setup

```bash
cd prompt-to-video
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your API keys
```

## Usage

```bash
python main.py "A golden retriever running through a field of sunflowers at sunset"

# Custom output folder and duration
python main.py "Ocean waves crashing on rocks" -o videos --duration 5 --aspect-ratio 16:9
```

Example output:

```
Enhancing prompt with LangChain...
  Input: A golden retriever running through a field of sunflowers at sunset

Enhanced prompt:
  Wide tracking shot of a golden retriever sprinting through tall sunflowers...

Video saved to: /path/to/prompt-to-video/output/1751891234-golden-retriever-running.mp4
```

## Configuration

Set these in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI key for LangChain prompt enhancement | required |
| `REPLICATE_API_TOKEN` | Replicate key for video generation | required |
| `OPENAI_MODEL` | Chat model for enhancement | `gpt-4o-mini` |
| `REPLICATE_VIDEO_MODEL` | Replicate model slug | `bytedance/seedance-1-lite` |

## Project structure

```
prompt-to-video/
├── main.py                 # CLI entry point
├── requirements.txt
├── .env.example
├── src/
│   ├── config.py           # Environment settings
│   ├── chain.py            # LangChain enhancement + pipeline
│   └── video_generator.py  # Replicate video generation
└── output/                 # Generated videos (created at runtime)
```

## Notes

- Video generation can take 1–3 minutes depending on the Replicate model and queue.
- Replicate charges per generation; check [replicate.com](https://replicate.com) for pricing.
- You can swap `REPLICATE_VIDEO_MODEL` for other text-to-video models on Replicate (e.g. `minimax/video-01`).

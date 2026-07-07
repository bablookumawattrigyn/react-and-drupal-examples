# Prompt to Video with LangChain

This is a small Python CLI project that turns a text idea into a video:

1. LangChain expands your short prompt into a detailed video-generation prompt.
2. Replicate runs a text-to-video model with the generated prompt.
3. The script downloads the returned video into the `outputs/` directory.

## Requirements

- Python 3.10+
- An OpenAI API key for prompt expansion
- A Replicate API token for video generation

## Setup

```bash
cd prompt-to-video-langchain
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add your keys:

```bash
OPENAI_API_KEY=your-openai-api-key
REPLICATE_API_TOKEN=your-replicate-api-token
```

## Usage

```bash
python src/prompt_to_video.py "A cinematic shot of a golden retriever surfing at sunset"
```

By default, the script uses Replicate's `minimax/video-01` model. You can choose another
Replicate text-to-video model by setting `VIDEO_MODEL`:

```bash
VIDEO_MODEL=another-owner/another-model python src/prompt_to_video.py "A robot planting trees on Mars"
```

Some Replicate models need extra input fields. Pass them as JSON with `--model-inputs`:

```bash
python src/prompt_to_video.py \
  "A neon cyberpunk city street in the rain" \
  --model-inputs '{"duration": 5, "aspect_ratio": "16:9"}'
```

The generated prompt is printed in the terminal, and the video is saved to `outputs/video.mp4`
unless you provide a different path:

```bash
python src/prompt_to_video.py "A calm ocean sunrise" --output outputs/ocean.mp4
```

## Notes

- Replicate model input schemas vary. This starter passes a `prompt` field plus any JSON
  values you provide with `--model-inputs`.
- If the selected model returns multiple files, the first video-like URL is downloaded.
- API calls may take a while because video generation is slower than text generation.

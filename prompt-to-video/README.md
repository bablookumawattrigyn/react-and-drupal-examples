# Prompt to Video (LangChain)

Turn a single text prompt into a short, narrated video — powered by
[LangChain](https://python.langchain.com/).

Given a prompt like:

> "A curious robot exploring an ancient jungle temple"

this project:

1. **Scripts it** — a LangChain chain (`ChatPromptTemplate | ChatOpenAI | PydanticOutputParser`)
   asks an LLM to break the prompt into a structured storyboard: a title plus
   an ordered list of scenes, each with a caption, a visual description, and
   a duration.
2. **Illustrates it** — renders one image per scene (either a locally drawn
   gradient "slide" with Pillow, or a real illustration via OpenAI's image
   API).
3. **Narrates it** — generates spoken narration audio per scene with
   [gTTS](https://github.com/pndurette/gTTS).
4. **Assembles it** — stitches the images + narration into a single `.mp4`
   with [MoviePy](https://zulko.github.io/moviepy/), including fade
   transitions between scenes.

The pipeline degrades gracefully so it's always runnable, even without any
API keys or network access:

- No `OPENAI_API_KEY`? The storyboard step automatically falls back to a
  heuristic, offline script generator (or force it with `--offline`).
- No network for narration? Narration is skipped (silent video) rather than
  crashing.
- Image generation defaults to the local, offline "slides" renderer; the
  `dalle` backend is opt-in and requires an API key.

## Project layout

```
prompt-to-video/
├── prompt_to_video/
│   ├── config.py            # Settings loaded from env vars / .env
│   ├── models.py            # Pydantic Scene / Storyboard models
│   ├── script_generator.py  # LangChain chain (+ offline fallback)
│   ├── image_generator.py   # Pillow slide renderer (+ optional DALL-E)
│   ├── narration.py         # gTTS narration audio
│   ├── video_builder.py     # MoviePy video assembly
│   └── cli.py                # Command-line entry point
├── tests/                    # Pytest tests (all run offline, no API key needed)
├── requirements.txt
└── .env.example
```

## Setup

```bash
cd prompt-to-video
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and set OPENAI_API_KEY if you want LLM-generated scripts
# (or DALL-E images). Not required for --offline / default slides mode.
```

You'll also need `ffmpeg` installed on your system (MoviePy uses it under
the hood):

```bash
# Debian/Ubuntu
sudo apt-get install ffmpeg
```

## Usage

Generate a video with an LLM-written script (requires `OPENAI_API_KEY`):

```bash
python -m prompt_to_video.cli "A curious robot exploring an ancient jungle temple" \
  -o output/robot.mp4
```

Generate a video fully offline (no API key or network needed at all):

```bash
python -m prompt_to_video.cli "A curious robot exploring an ancient jungle temple" \
  --offline --no-narration -o output/robot_offline.mp4
```

Use DALL·E for the scene illustrations instead of the local slide renderer:

```bash
python -m prompt_to_video.cli "A cyberpunk city at night" \
  --image-backend dalle -o output/cyberpunk.mp4
```

### CLI options

| Flag | Description | Default |
| --- | --- | --- |
| `prompt` | The topic/prompt to turn into a video (positional). | — |
| `-o, --output` | Output path for the final MP4. | `output/video.mp4` |
| `--num-scenes` | Number of scenes to generate. | `5` |
| `--model` | OpenAI chat model used for scriptwriting. | `gpt-4o-mini` |
| `--temperature` | LLM sampling temperature. | `0.7` |
| `--offline` | Skip the LLM; use the heuristic offline script generator. | off |
| `--image-backend` | `slides` (local, offline) or `dalle` (OpenAI image API). | `slides` |
| `--no-narration` | Disable spoken narration audio. | off |
| `--lang` | gTTS narration language code. | `en` |
| `--width` / `--height` | Output video resolution. | `1280x720` |
| `--fps` | Output video frame rate. | `24` |
| `--keep-temp` | Keep the intermediate images/audio instead of deleting them. | off |

## How the LangChain script generation works

`prompt_to_video/script_generator.py` defines a `Storyboard` output schema
(via Pydantic) and builds a chain that asks the LLM to fill it in:

```python
parser = PydanticOutputParser(pydantic_object=Storyboard)
prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "Video topic / prompt: {prompt}"),
]).partial(format_instructions=parser.get_format_instructions(), num_scenes=num_scenes)

chain = prompt | ChatOpenAI(model=model, temperature=temperature) | parser
storyboard = chain.invoke({"prompt": prompt})
```

The parser guarantees the LLM's output is validated into a well-typed
`Storyboard` object (with a title and a list of `Scene`s), which the rest of
the pipeline consumes directly — no manual JSON parsing needed.

## Running the tests

All tests run fully offline (no API key or network access required):

```bash
pip install -r requirements.txt  # includes pytest
python -m pytest -q
```

## Extending this project

- **Swap the LLM**: point `ChatOpenAI` at any other LangChain-compatible chat
  model (Anthropic, Ollama, etc.) in `script_generator.py`.
- **Add a Ken Burns effect**: use MoviePy's `resized`/`with_effects` on each
  `ImageClip` in `video_builder.py` for a slow zoom/pan per scene.
- **Add background music**: mix a looping track under the narration with
  `CompositeAudioClip` in `video_builder.py`.
- **Swap the image backend**: implement a new function in
  `image_generator.py` (e.g. Stable Diffusion) and add it as an
  `--image-backend` choice in `cli.py`.

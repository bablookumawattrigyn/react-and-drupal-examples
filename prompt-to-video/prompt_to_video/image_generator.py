"""Render a visual for each scene.

Two backends are supported:

* ``"slides"`` (default): renders an attractive gradient "slide" locally with
  Pillow, overlaying the scene's caption. Works fully offline, no API key
  required.
* ``"dalle"``: calls OpenAI's image generation API to create a real
  illustration for each scene's ``visual_description``. Requires
  ``OPENAI_API_KEY``.
"""

from __future__ import annotations

import colorsys
import hashlib
import io
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .models import Scene

_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    for path in _FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _color_pair_for_text(text: str) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    """Derive a pleasant, deterministic gradient (top/bottom colors) from text."""

    digest = hashlib.sha256(text.encode("utf-8")).digest()
    hue = digest[0] / 255.0
    hue2 = (hue + 0.12) % 1.0
    top = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hue, 0.55, 0.85))
    bottom = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hue2, 0.65, 0.35))
    return top, bottom  # type: ignore[return-value]


def _vertical_gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    width, height = size
    base = Image.new("RGB", (1, height), color=0)
    draw = ImageDraw.Draw(base)
    for y in range(height):
        t = y / max(height - 1, 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.point((0, y), fill=color)
    return base.resize((width, height))


def _wrap_text(text: str, width_chars: int) -> str:
    return "\n".join(textwrap.wrap(text, width=width_chars)) or text


def render_slide(
    scene: Scene,
    size: tuple[int, int] = (1280, 720),
    title: str | None = None,
) -> Image.Image:
    """Render a single scene as a Pillow ``Image`` (no network access needed)."""

    top, bottom = _color_pair_for_text(scene.visual_description or scene.caption)
    img = _vertical_gradient(size, top, bottom)
    draw = ImageDraw.Draw(img)

    width, height = size
    margin = int(width * 0.08)

    if title:
        title_font = _load_font(max(20, int(height * 0.035)))
        draw.text((margin, margin * 0.6), title, font=title_font, fill=(255, 255, 255))

    caption_font = _load_font(max(28, int(height * 0.06)))
    wrapped = _wrap_text(scene.caption, width_chars=max(20, width // 28))
    bbox = draw.multiline_textbbox((0, 0), wrapped, font=caption_font, spacing=10)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]

    # Semi-transparent panel behind the caption for readability.
    panel = Image.new("RGBA", size, (0, 0, 0, 0))
    panel_draw = ImageDraw.Draw(panel)
    pad = 24
    panel_box = (
        margin - pad,
        height - text_h - margin * 1.4 - pad,
        margin + text_w + pad,
        height - margin * 1.4 + pad + text_h * 0,
    )
    panel_box = (
        margin - pad,
        height - int(margin * 1.4) - text_h - pad,
        margin + text_w + pad,
        height - int(margin * 1.4) + pad,
    )
    panel_draw.rounded_rectangle(panel_box, radius=18, fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img.convert("RGBA"), panel).convert("RGB")

    draw = ImageDraw.Draw(img)
    draw.multiline_text(
        (margin, height - int(margin * 1.4) - text_h),
        wrapped,
        font=caption_font,
        fill=(255, 255, 255),
        spacing=10,
    )

    return img


def generate_slide_images(
    scenes: list[Scene],
    output_dir: Path,
    size: tuple[int, int] = (1280, 720),
    title: str | None = None,
) -> list[Path]:
    """Render every scene to a PNG file in ``output_dir`` and return the paths."""

    output_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for i, scene in enumerate(scenes):
        img = render_slide(scene, size=size, title=title if i == 0 else None)
        path = output_dir / f"scene_{i:02d}.png"
        img.save(path)
        paths.append(path)
    return paths


def generate_dalle_images(
    scenes: list[Scene],
    output_dir: Path,
    size: tuple[int, int] = (1280, 720),
) -> list[Path]:
    """Generate one image per scene using OpenAI's image API.

    Requires ``OPENAI_API_KEY``. Falls back to a locally-rendered slide for
    any scene where the API call fails (e.g. quota errors), so a single flaky
    call never aborts the whole video.
    """

    from openai import OpenAI

    client = OpenAI()
    output_dir.mkdir(parents=True, exist_ok=True)

    # DALL-E 3 only supports a few fixed sizes; pick the closest supported one
    # and letterbox/resize down to the requested video resolution afterwards.
    dalle_size = "1792x1024" if size[0] >= size[1] else "1024x1792"

    paths: list[Path] = []
    for i, scene in enumerate(scenes):
        path = output_dir / f"scene_{i:02d}.png"
        try:
            result = client.images.generate(
                model="dall-e-3",
                prompt=scene.visual_description,
                size=dalle_size,
                n=1,
                response_format="b64_json",
            )
            import base64

            raw = base64.b64decode(result.data[0].b64_json)
            img = Image.open(io.BytesIO(raw)).convert("RGB")
            img = img.resize(size)
        except Exception as exc:  # pragma: no cover - network/quota dependent
            print(f"  [image_generator] DALL-E failed for scene {i} ({exc}); using local slide instead.")
            img = render_slide(scene, size=size)
        img.save(path)
        paths.append(path)
    return paths

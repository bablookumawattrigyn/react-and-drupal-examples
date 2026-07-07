"""Render one background image per scene.

Two backends:
- "local":  render a clean, readable slide with Pillow (no network needed).
- "openai": generate an image with OpenAI's image API, then overlay the title.
"""

from __future__ import annotations

import hashlib
import os
import textwrap
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont

from .config import Settings
from .models import Scene


def _palette_for(seed: str) -> Tuple[Tuple[int, int, int], Tuple[int, int, int]]:
    """Deterministically pick a pleasant top/bottom gradient from a seed string."""
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    top = (40 + digest[0] % 80, 40 + digest[1] % 80, 60 + digest[2] % 100)
    bottom = (10 + digest[3] % 40, 10 + digest[4] % 40, 20 + digest[5] % 60)
    return top, bottom


def _gradient(size: Tuple[int, int], top, bottom) -> Image.Image:
    width, height = size
    base = Image.new("RGB", size, top)
    top_r, top_g, top_b = top
    bot_r, bot_g, bot_b = bottom
    for y in range(height):
        t = y / max(height - 1, 1)
        r = int(top_r + (bot_r - top_r) * t)
        g = int(top_g + (bot_g - top_g) * t)
        b = int(top_b + (bot_b - top_b) * t)
        for_line = Image.new("RGB", (width, 1), (r, g, b))
        base.paste(for_line, (0, y))
    return base


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:  # pragma: no cover
                continue
    return ImageFont.load_default()


def _draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    box: Tuple[int, int, int, int],
    fill=(255, 255, 255),
    line_spacing: int = 12,
    anchor_center: bool = True,
) -> None:
    left, top, right, bottom = box
    max_width = right - left

    # Estimate characters per line based on average glyph width.
    avg_char = max(draw.textlength("abcdefghij", font=font) / 10, 1)
    chars_per_line = max(int(max_width / avg_char), 8)
    lines = textwrap.wrap(text, width=chars_per_line) or [""]

    line_heights = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_heights.append(bbox[3] - bbox[1])
    total_height = sum(line_heights) + line_spacing * (len(lines) - 1)

    y = top + max((bottom - top - total_height) // 2, 0)
    for line, lh in zip(lines, line_heights):
        line_width = draw.textlength(line, font=font)
        x = left + (max_width - line_width) // 2 if anchor_center else left
        draw.text((x, y), line, font=font, fill=fill)
        y += lh + line_spacing


def _render_local_slide(scene: Scene, settings: Settings, out_path: Path) -> Path:
    size = (settings.width, settings.height)
    top, bottom = _palette_for(scene.title + scene.visual)
    img = _gradient(size, top, bottom)
    draw = ImageDraw.Draw(img)

    margin = int(size[0] * 0.08)

    title_font = _load_font(int(size[1] * 0.09))
    body_font = _load_font(int(size[1] * 0.05))

    # Title in the upper third.
    _draw_wrapped_text(
        draw,
        scene.title,
        title_font,
        (margin, int(size[1] * 0.12), size[0] - margin, int(size[1] * 0.4)),
        fill=(255, 255, 255),
    )

    # Narration in the lower portion.
    _draw_wrapped_text(
        draw,
        scene.narration,
        body_font,
        (margin, int(size[1] * 0.45), size[0] - margin, int(size[1] * 0.9)),
        fill=(230, 230, 240),
    )

    img.save(out_path, "PNG")
    return out_path


def _render_openai_image(scene: Scene, settings: Settings, out_path: Path) -> Path:
    """Generate a background via OpenAI images, then overlay scene text."""
    import requests
    from openai import OpenAI  # type: ignore

    client = OpenAI(api_key=settings.openai_api_key)
    result = client.images.generate(
        model="gpt-image-1",
        prompt=scene.visual,
        size="1280x720" if settings.width >= settings.height else "720x1280",
    )
    url = result.data[0].url
    raw = requests.get(url, timeout=60).content
    tmp = out_path.with_suffix(".bg.png")
    tmp.write_bytes(raw)

    img = Image.open(tmp).convert("RGB").resize((settings.width, settings.height))

    # Darken slightly for text legibility.
    overlay = Image.new("RGB", img.size, (0, 0, 0))
    img = Image.blend(img, overlay, 0.35)

    draw = ImageDraw.Draw(img)
    margin = int(settings.width * 0.08)
    title_font = _load_font(int(settings.height * 0.09))
    body_font = _load_font(int(settings.height * 0.05))
    _draw_wrapped_text(
        draw,
        scene.title,
        title_font,
        (margin, int(settings.height * 0.1), settings.width - margin, int(settings.height * 0.35)),
    )
    _draw_wrapped_text(
        draw,
        scene.narration,
        body_font,
        (margin, int(settings.height * 0.6), settings.width - margin, int(settings.height * 0.92)),
        fill=(235, 235, 245),
    )
    img.save(out_path, "PNG")
    try:
        tmp.unlink()
    except OSError:
        pass
    return out_path


def render_scene_image(scene: Scene, settings: Settings, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if settings.image_backend == "openai" and settings.has_openai:
        try:
            return _render_openai_image(scene, settings, out_path)
        except Exception as exc:  # noqa: BLE001
            print(f"[image] OpenAI image failed ({exc}); using local slide.")
    return _render_local_slide(scene, settings, out_path)

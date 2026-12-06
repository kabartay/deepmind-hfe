# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Read a candidate image and fit it to a provider's limits.

The official agent sends PNG/JPEG bytes unchanged, except for Anthropic models, where anything over
3.6 MB, over 8,000 px or not RGB is flattened on white and re-encoded as JPEG (quality 92, then
lower) until it fits. We do the same so a local screen sees what the sandbox would send.
"""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image

from hfe26.application.ports import ConfigError

#: Anthropic size limit used by the official agent, bytes.
ANTHROPIC_MAX_BYTES = 3_600_000
#: Longest side allowed, px.
MAX_SIDE = 8000
#: Extensions the official tasks use.
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


def encode_image(path: Path | None, provider: str) -> tuple[str, bytes] | None:
    """Return (mime type, bytes) ready for a provider, or None without an image.

    Args:
        path: Image file or None.
        provider: `google`, `anthropic` or `openai`.

    Raises:
        ConfigError: Missing file or unsupported type.
    """
    if path is None:
        return None
    mime = MIME.get(path.suffix.lower())
    if mime is None or not path.is_file():
        raise ConfigError(f"image must be an existing .png/.jpg file: {path}")
    raw = path.read_bytes()
    if provider != "anthropic":
        return mime, raw
    img: Image.Image = Image.open(io.BytesIO(raw))
    if len(raw) <= ANTHROPIC_MAX_BYTES and max(img.size) <= MAX_SIDE and img.mode == "RGB":
        return mime, raw
    return "image/jpeg", _shrink(img)


def _shrink(img: Image.Image) -> bytes:
    if img.mode in ("RGBA", "LA", "P"):
        rgba = img.convert("RGBA")
        flat = Image.new("RGB", rgba.size, (255, 255, 255))
        flat.paste(rgba, mask=rgba.split()[-1])
        img = flat
    else:
        img = img.convert("RGB")
    if max(img.size) > MAX_SIDE:
        ratio = MAX_SIDE / max(img.size)
        img = img.resize((max(1, int(img.width * ratio)), max(1, int(img.height * ratio))), Image.Resampling.LANCZOS)
    quality = 92
    while True:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        if len(buf.getvalue()) <= ANTHROPIC_MAX_BYTES:
            return buf.getvalue()
        if quality > 75:
            quality = 85 if quality == 92 else 75
        else:
            img = img.resize((max(1, int(img.width * 0.85)), max(1, int(img.height * 0.85))), Image.Resampling.LANCZOS)

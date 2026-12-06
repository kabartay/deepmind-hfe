# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Shared drawing helpers: supersampled canvas, fonts, named colours, the result type."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

#: Drawings are made at this multiple of the output size, then downsampled (smooth lines without antialias support).
SUPERSAMPLE = 2
#: Fonts tried in order; Pillow's built-in font is the fallback, so images stay reproducible on one machine.
FONT_FILES = ("/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf", "DejaVuSans.ttf")

#: Colours a child names without hesitation, with their RGB values.
COLOURS: dict[str, tuple[int, int, int]] = {
    "red": (215, 38, 38),
    "blue": (35, 85, 215),
    "green": (35, 150, 60),
    "yellow": (245, 200, 20),
    "purple": (130, 55, 175),
    "orange": (245, 125, 15),
    "pink": (240, 110, 175),
}
INK = (40, 40, 40)


@dataclass(frozen=True)
class Drawing:
    """A finished drawing.

    Attributes:
        image: Output-size RGB image.
        answer: The answer key, computed from the construction.
        seed: The seed whose layout passed the checks (may be later than the one requested).
        checks: The measured numbers behind the legibility checks, for the candidate's notes.
    """

    image: Image.Image
    answer: str
    seed: int
    checks: dict[str, Any] = field(default_factory=dict)

    def save(self, path: Path) -> None:
        """Write the image as PNG without metadata (identical bytes for identical drawings)."""
        path.parent.mkdir(parents=True, exist_ok=True)
        self.image.save(path, format="PNG", optimize=True)


class Canvas:
    """A supersampled canvas addressed in output pixels."""

    def __init__(self, width: int, height: int, background: tuple[int, int, int]) -> None:
        self.width, self.height = width, height
        self._image = Image.new("RGB", (width * SUPERSAMPLE, height * SUPERSAMPLE), background)
        self.draw = ImageDraw.Draw(self._image, "RGBA")

    @staticmethod
    def s(value: float) -> float:
        """Scale an output-pixel value to canvas pixels."""
        return value * SUPERSAMPLE

    def pts(self, points: list[tuple[float, float]]) -> list[tuple[float, float]]:
        """Scale a list of points."""
        return [(x * SUPERSAMPLE, y * SUPERSAMPLE) for x, y in points]

    def font(self, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        """A font of `size` output pixels."""
        for name in FONT_FILES:
            try:
                return ImageFont.truetype(name, size * SUPERSAMPLE)
            except OSError:
                continue
        return ImageFont.load_default(size * SUPERSAMPLE)

    def text(self, centre: tuple[float, float], label: str, size: int, fill: tuple[int, int, int] = INK) -> None:
        """Draw `label` centred on `centre`."""
        self.draw.text(self.pts([centre])[0], label, font=self.font(size), fill=fill, anchor="mm")

    def finish(self) -> Image.Image:
        """Downsample to the output size."""
        return self._image.resize((self.width, self.height), Image.Resampling.LANCZOS)

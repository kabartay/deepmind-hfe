# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Overlapping cup rings on a paper napkin (IDEAS A1, drawn): count the rings.

Rings overlap, so a count by blobs or by enclosed regions is wrong; a person counts circles. The checks
keep every pair either clearly apart or clearly crossing (no near-tangent or near-concentric pairs), so
no ring can be mistaken for two or two for one.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from scripts.drawings.canvas import Canvas, Drawing

WIDTH = HEIGHT = 1000
#: Napkin edge inset from the image border.
NAPKIN_MARGIN = 60
#: Gap a pair of circles must keep from tangency (outer or inner), in pixels.
TANGENT_GAP_PX = 18.0
#: Circles whose centres are closer than this look like one thick ring.
MIN_CENTRE_PX = 55.0
MAX_ATTEMPTS = 20000
#: Most rings a napkin can take legibly at the smallest sensible radius.
MAX_RINGS = 30

STAINS: dict[str, tuple[int, int, int, int]] = {
    "coffee": (120, 72, 38, 175),
    "tea": (165, 110, 45, 150),
    "red wine": (125, 20, 45, 165),
}


@dataclass(frozen=True)
class RingsSpec:
    """What to draw.

    Attributes:
        count: Number of rings (the answer).
        stain: Key of STAINS.
        radius: Smallest and largest ring radius in pixels.
        min_overlapping: Fewest rings that cross at least one other ring.
    """

    count: int
    stain: str = "coffee"
    radius: tuple[float, float] = (75.0, 115.0)
    min_overlapping: int = 0

    def __post_init__(self) -> None:
        if not 2 <= self.count <= MAX_RINGS or self.stain not in STAINS:
            raise ValueError(f"count 2-{MAX_RINGS} and stain among {sorted(STAINS)}")
        if not 0 < self.radius[0] <= self.radius[1]:
            raise ValueError("radius must be (smallest, largest) with 0 < smallest <= largest")


def _pair_ok(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[bool, bool]:
    """(legible, crossing) for two circles (x, y, r)."""
    d = math.hypot(a[0] - b[0], a[1] - b[1])
    outer, inner = a[2] + b[2], abs(a[2] - b[2])
    legible = d >= MIN_CENTRE_PX and abs(d - outer) >= TANGENT_GAP_PX and abs(d - inner) >= TANGENT_GAP_PX
    return legible, inner < d < outer


def layout(spec: RingsSpec, seed: int) -> tuple[list[tuple[float, float, float]], dict[str, object], int]:
    """Search from `seed` for a legible layout; returns (circles, checks, seed used).

    Raises:
        RuntimeError: No legible layout within MAX_ATTEMPTS seeds.
    """
    low, high = spec.radius
    for attempt in range(MAX_ATTEMPTS):
        rng = random.Random(seed + attempt)
        circles: list[tuple[float, float, float]] = []
        for _ in range(spec.count * 30):
            r = rng.uniform(low, high)
            lo, hi = NAPKIN_MARGIN + r + 20, WIDTH - NAPKIN_MARGIN - r - 20
            c = (rng.uniform(lo, hi), rng.uniform(lo, hi), r)
            if all(_pair_ok(c, other)[0] for other in circles):
                circles.append(c)
                if len(circles) == spec.count:
                    break
        if len(circles) < spec.count:
            continue
        crossing = {
            i for i in range(spec.count) for j in range(spec.count) if i != j and _pair_ok(circles[i], circles[j])[1]
        }
        pairs = sum(_pair_ok(circles[i], circles[j])[1] for i in range(spec.count) for j in range(i + 1, spec.count))
        if len(crossing) >= spec.min_overlapping:
            return circles, {"rings_crossing_another": len(crossing), "crossing_pairs": pairs}, seed + attempt
    raise RuntimeError(f"no legible layout in {MAX_ATTEMPTS} seeds from {seed}")


def draw(spec: RingsSpec, seed: int) -> Drawing:
    """Draw the napkin; the answer is the number of rings."""
    circles, checks, used = layout(spec, seed)
    rng = random.Random(used)
    canvas = Canvas(WIDTH, HEIGHT, (214, 205, 190))
    m = NAPKIN_MARGIN
    canvas.draw.rectangle(
        canvas.pts([(m, m), (WIDTH - m, HEIGHT - m)]),
        fill=(252, 251, 247),
        outline=(200, 195, 185),
        width=int(canvas.s(2)),
    )
    canvas.draw.rectangle(
        canvas.pts([(m + 22, m + 22), (WIDTH - m - 22, HEIGHT - m - 22)]),
        outline=(232, 228, 220),
        width=int(canvas.s(2)),
    )
    colour = STAINS[spec.stain]
    for x, y, r in circles:
        width = rng.uniform(7, 11)
        box = canvas.pts([(x - r, y - r), (x + r, y + r)])
        canvas.draw.ellipse(box, outline=colour, width=int(canvas.s(width)))
        inner = canvas.pts([(x - r + width, y - r + width), (x + r - width, y + r - width)])
        canvas.draw.ellipse(inner, fill=(colour[0], colour[1], colour[2], 18))
    return Drawing(canvas.finish(), str(spec.count), used, checks)

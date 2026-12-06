# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""A hand-drawn arrow to one house in a row (IDEAS A2): read the number of the house it points at.

The arrow starts at a note far from its target and sweeps over other houses before its head lands on the
target's roof, so the house under the note or under the arrow's longest stretch is the wrong guess. The
answer key is the house the curve ends on; the checks keep the curve clear of every other house body.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from scripts.drawings.canvas import INK, Canvas, Drawing
from scripts.drawings.geometry import Point

WIDTH, HEIGHT = 1300, 820
GROUND_Y = 760.0
HOUSE_W, BODY_H, ROOF_H = 120.0, 120.0, 80.0
#: The arrow head stops this far above the target's roof apex.
TIP_GAP_PX = 6.0
SAMPLES = 200
MAX_ATTEMPTS = 20000
HOUSE_COLOURS = [(236, 212, 168), (200, 222, 236), (230, 196, 196), (210, 230, 200), (240, 232, 190)]


@dataclass(frozen=True)
class PointerSpec:
    """What to draw.

    Attributes:
        numbers: House numbers, left to right.
        note: Text of the note the arrow starts from.
        min_offset: Fewest houses between the note's house and the target.
    """

    numbers: tuple[str, ...]
    note: str = "My house"
    min_offset: int = 2

    def __post_init__(self) -> None:
        if len(self.numbers) < 4 or len(set(self.numbers)) != len(self.numbers):
            raise ValueError("need at least 4 distinct house numbers")


def _house_x(n: int) -> list[float]:
    step = (WIDTH - 2 * 90) / (n - 1)
    return [90 + i * step for i in range(n)]


def _bezier(p: list[Point], t: float) -> Point:
    u = 1 - t
    x = u**3 * p[0][0] + 3 * u * u * t * p[1][0] + 3 * u * t * t * p[2][0] + t**3 * p[3][0]
    y = u**3 * p[0][1] + 3 * u * u * t * p[1][1] + 3 * u * t * t * p[2][1] + t**3 * p[3][1]
    return x, y


def layout(spec: PointerSpec, seed: int) -> tuple[int, int, list[Point], dict[str, object], int]:
    """Search from `seed`; returns (target index, note index, arrow curve, checks, seed used).

    Raises:
        RuntimeError: No clean layout within MAX_ATTEMPTS seeds.
    """
    n = len(spec.numbers)
    xs = _house_x(n)
    roof_top = GROUND_Y - BODY_H - ROOF_H
    for attempt in range(MAX_ATTEMPTS):
        rng = random.Random(seed + attempt)
        target, note = rng.randrange(n), rng.randrange(n)
        # An end house is an easy anchor ("the last one"): targets sit inside the row.
        if abs(target - note) < spec.min_offset or target in (0, n - 1):
            continue
        start = (xs[note], 150.0)
        tip = (xs[target], roof_top - TIP_GAP_PX)
        sweep = rng.choice([i for i in range(n) if i not in (target, note)])
        controls = [
            start,
            (xs[sweep] + rng.uniform(-40, 40), rng.uniform(380, 520)),
            (xs[target] + rng.uniform(-60, 60), rng.uniform(250, 380)),
            tip,
        ]
        curve = [_bezier(controls, i / SAMPLES) for i in range(SAMPLES + 1)]
        if any(x < 30 or x > WIDTH - 30 or y < 120 for x, y in curve):
            continue
        # Clear of every house: nothing below roof level except the last few points at the target's apex.
        if any(y > roof_top - 40 and abs(x - xs[target]) > HOUSE_W * 0.25 for x, y in curve):
            continue
        if any(y > roof_top - 2 for x, y in curve):
            continue
        # The lowest point before the head (where the arrow "hangs" over the row) is over another house.
        body = curve[: int(SAMPLES * 0.8)]
        low_x = max(body, key=lambda p: p[1])[0]
        under = min(range(n), key=lambda i: abs(xs[i] - low_x))
        if under == target or max(p[1] for p in body) < roof_top - 220:
            continue
        # The head arrives from above, not sideways.
        dx, dy = curve[-1][0] - curve[-8][0], curve[-1][1] - curve[-8][1]
        if math.degrees(math.atan2(dy, abs(dx) + 1e-9)) < 50:
            continue
        checks: dict[str, object] = {
            "note_over": spec.numbers[note],
            "arrow_hangs_over": spec.numbers[under],
            "points_at": spec.numbers[target],
        }
        return target, note, curve, checks, seed + attempt
    raise RuntimeError(f"no clean layout in {MAX_ATTEMPTS} seeds from {seed}")


def _house(canvas: Canvas, x: float, number: str, colour: tuple[int, int, int]) -> None:
    left, right = x - HOUSE_W / 2, x + HOUSE_W / 2
    top = GROUND_Y - BODY_H
    w = int(canvas.s(3))
    canvas.draw.rectangle(canvas.pts([(left, top), (right, GROUND_Y)]), fill=colour, outline=INK, width=w)
    canvas.draw.polygon(
        canvas.pts([(left - 12, top), (x, top - ROOF_H), (right + 12, top)]), fill=(150, 70, 55), outline=INK, width=w
    )
    canvas.draw.rectangle(
        canvas.pts([(x - 17, GROUND_Y - 62), (x + 17, GROUND_Y)]), fill=(120, 80, 50), outline=INK, width=w
    )
    canvas.draw.rectangle(
        canvas.pts([(left + 12, top + 20), (left + 38, top + 46)]), fill=(255, 255, 255), outline=INK, width=w
    )
    canvas.draw.rectangle(
        canvas.pts([(right - 38, top + 20), (right - 12, top + 46)]), fill=(255, 255, 255), outline=INK, width=w
    )
    canvas.draw.rectangle(
        canvas.pts([(x - 20, top + 16), (x + 20, top + 46)]), fill=(255, 255, 255), outline=INK, width=int(canvas.s(2))
    )
    canvas.text((x, top + 31), number, 22)


def draw(spec: PointerSpec, seed: int) -> Drawing:
    """Draw the street; the answer is the number on the house the arrow head touches."""
    target, _note, curve, checks, used = layout(spec, seed)
    canvas = Canvas(WIDTH, HEIGHT, (236, 244, 250))
    canvas.draw.rectangle(canvas.pts([(0, GROUND_Y), (WIDTH, HEIGHT)]), fill=(150, 190, 120))
    for i, x in enumerate(_house_x(len(spec.numbers))):
        _house(canvas, x, spec.numbers[i], HOUSE_COLOURS[i % len(HOUSE_COLOURS)])
    start = curve[0]
    canvas.text((start[0], start[1] - 50), spec.note, 34)
    canvas.draw.line(canvas.pts(curve[:-4]), fill=(200, 30, 30), width=int(canvas.s(6)), joint="curve")
    (x0, y0), (x1, y1) = curve[-10], curve[-1]
    angle = math.atan2(y1 - y0, x1 - x0)
    head = [(x1, y1)] + [(x1 - 34 * math.cos(angle + s * 0.45), y1 - 34 * math.sin(angle + s * 0.45)) for s in (-1, 1)]
    canvas.draw.polygon(canvas.pts(head), fill=(200, 30, 30))
    return Drawing(canvas.finish(), spec.numbers[target], used, checks)

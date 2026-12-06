# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Tangled strings (IDEAS C3): children at the bottom hold strings that wind up to kites or balloons.

The question names one kite or balloon and asks who holds its string. All strings share one colour, so
the only route to the answer is tracing the string through its crossings. The answer key is the
permutation the strings were drawn from.
"""

from __future__ import annotations

import enum
import math
import random
from dataclasses import dataclass

from scripts.drawings.canvas import COLOURS, INK, Canvas, Drawing
from scripts.drawings.geometry import Point, YIndex, crossing_angle, crossings, distance, longest_close_run

WIDTH, HEIGHT = 1200, 960
#: Samples per string; dense enough for the distance checks at this size.
SAMPLES = 240
#: Where strings leave the hands and reach the objects.
HAND_Y, OBJECT_Y = 640.0, 175.0
#: The raised hand sits this far right of the child's centre, clear of the head.
HAND_DX = 46.0
#: Strings closer than this read as touching.
CLOSE_PX = 14.0
#: Longest allowed side-by-side stretch of two strings (a clean crossing stays below it).
MAX_CLOSE_RUN_PX = 45.0
#: Crossings flatter than this are hard for people to follow.
MIN_CROSSING_DEG = 25.0
#: A third string must keep this far from any crossing point (no three-way junctions).
MIN_THIRD_PX = 30.0
#: Two crossings of the same pair closer than this look like the strings touch twice.
MIN_REPEAT_PX = 45.0
#: Strings keep this far from objects they are not tied to.
OBJECT_CLEARANCE_PX = 62.0
STRING_COLOUR = (55, 55, 55)
MAX_ATTEMPTS = 50000


class Scene(enum.StrEnum):
    """What the strings hold."""

    KITES = "kites"
    BALLOONS = "balloons"


@dataclass(frozen=True)
class StringsSpec:
    """What to draw.

    Attributes:
        scene: Kites or balloons.
        names: The holders' names, left to right (sets the number of strings).
        colours: Object colours, one per holder (keys of COLOURS).
        target: The colour the question asks about.
        min_crossings: Fewest crossings on the target's string.
        min_total: Fewest crossings over all strings.
    """

    scene: Scene
    names: tuple[str, ...]
    colours: tuple[str, ...]
    target: str
    min_crossings: int = 3
    min_total: int = 7

    def __post_init__(self) -> None:
        if len(self.names) != len(self.colours) or len(self.names) < 3:
            raise ValueError("need at least 3 holders and one colour per holder")
        if self.target not in self.colours or any(c not in COLOURS for c in self.colours):
            raise ValueError(f"target and colours must be among {sorted(COLOURS)}")


def _string(rng: random.Random, start: Point, end: Point) -> list[Point]:
    """A wavy string from a hand to an object; y moves monotonically, so a string never crosses itself."""
    amplitude = rng.uniform(70, 190) * rng.choice((-1, 1))
    cycles = rng.choice((0.5, 1.0, 1.0, 1.5))
    phase = rng.uniform(0, math.pi)
    points = []
    for i in range(SAMPLES + 1):
        t = i / SAMPLES
        envelope = math.sin(math.pi * t)
        x = start[0] + t * (end[0] - start[0]) + amplitude * envelope * math.sin(2 * math.pi * cycles * t + phase)
        y = start[1] + t * (end[1] - start[1])
        points.append((x, y))
    return points


def _check(
    strings: list[list[Point]], objects: list[Point], tied: list[int], target_holder: int, spec: StringsSpec
) -> dict[str, object] | None:
    """Return the check numbers, or None when the layout is not clean. Cheap checks run first."""
    n = len(strings)
    if any(x < 40 or x > WIDTH - 40 for line in strings for x, _ in line):
        return None
    index = [YIndex(line) for line in strings]
    per_string = [0] * n
    points: list[tuple[int, int, Point]] = []
    for i in range(n):
        for j in range(i + 1, n):
            hits = crossings(strings[i], index[j])
            per_string[i] += len(hits)
            per_string[j] += len(hits)
            points.extend((i, j, hit) for hit in hits)
    if per_string[target_holder] < spec.min_crossings or len(points) < spec.min_total:
        return None
    min_angle = 90.0
    for i, j, hit in points:
        angle = crossing_angle(strings[i], strings[j], hit)
        if angle < MIN_CROSSING_DEG:
            return None
        min_angle = min(min_angle, angle)
        if any(k not in (i, j) and index[k].nearest(hit, MIN_THIRD_PX) < MIN_THIRD_PX for k in range(n)):
            return None
        same_pair = [h for a, b, h in points if (a, b) == (i, j) and h != hit]
        if any(distance(hit, other) < MIN_REPEAT_PX for other in same_pair):
            return None
    for k in range(n):
        for o, centre in enumerate(objects):
            if o != tied[k] and index[k].nearest(centre, OBJECT_CLEARANCE_PX) < OBJECT_CLEARANCE_PX:
                return None
    longest_run = 0.0
    for i in range(n):
        for j in range(n):
            if i != j:
                longest_run = max(longest_run, longest_close_run(strings[i], index[j], CLOSE_PX))
                if longest_run > MAX_CLOSE_RUN_PX:
                    return None
    return {
        "crossings_total": len(points),
        "crossings_on_target": per_string[target_holder],
        "min_crossing_deg": round(min_angle, 1),
        "longest_side_by_side_px": round(longest_run, 1),
    }


def _holder_x(n: int) -> list[float]:
    return [180 + i * (WIDTH - 360) / (n - 1) for i in range(n)]


def layout(spec: StringsSpec, seed: int) -> tuple[list[int], list[list[Point]], list[Point], dict[str, object], int]:
    """Search from `seed` for a clean layout.

    Returns:
        (object index held by each holder, strings, object anchor points, checks, seed used).

    Raises:
        RuntimeError: No clean layout within MAX_ATTEMPTS seeds.
    """
    n = len(spec.names)
    xs = _holder_x(n)
    target_object = spec.colours.index(spec.target)
    for attempt in range(MAX_ATTEMPTS):
        rng = random.Random(seed + attempt)
        # The holder straight below the target object, or next to it, would be the lazy guess: keep it wrong.
        holder = rng.choice([h for h in range(n) if abs(h - target_object) >= 2])
        others = [o for o in range(n) if o != target_object]
        rng.shuffle(others)
        tied = [*others[:holder], target_object, *others[holder:]]
        lift = [rng.uniform(-25, 25) if spec.scene is Scene.BALLOONS else 0.0 for _ in range(n)]
        objects = [(xs[o], OBJECT_Y - 60 + lift[o]) for o in range(n)]
        anchors = [(xs[o], OBJECT_Y + lift[o]) for o in range(n)]
        strings = [_string(rng, (xs[h] + HAND_DX, HAND_Y), anchors[tied[h]]) for h in range(n)]
        checks = _check(strings, objects, tied, holder, spec)
        if checks is not None:
            return tied, strings, anchors, checks, seed + attempt
    raise RuntimeError(f"no clean layout in {MAX_ATTEMPTS} seeds from {seed}")


def _child(canvas: Canvas, x: float, name: str) -> None:
    d, s = canvas.draw, canvas.s
    d.ellipse([s(x - 24), s(676), s(x + 24), s(724)], outline=INK, width=int(s(4)), fill=(255, 224, 189))
    d.line(canvas.pts([(x, 724), (x, 800)]), fill=INK, width=int(s(5)))
    d.line(canvas.pts([(x - 28, 860), (x, 800), (x + 28, 860)]), fill=INK, width=int(s(5)), joint="curve")
    d.line(canvas.pts([(x - 34, 775), (x, 745)]), fill=INK, width=int(s(5)))
    d.line(canvas.pts([(x, 745), (x + 40, 712), (x + HAND_DX, HAND_Y)]), fill=INK, width=int(s(5)), joint="curve")
    canvas.text((x, 905), name, 32)


def _kite(canvas: Canvas, anchor: Point, colour: tuple[int, int, int]) -> None:
    x, y = anchor
    top, mid = y - 130, y - 65
    canvas.draw.polygon(
        canvas.pts([(x, top), (x + 45, mid), (x, y), (x - 45, mid)]), fill=colour, outline=INK, width=int(canvas.s(3))
    )
    canvas.draw.line(canvas.pts([(x, top), (x, y)]), fill=INK, width=int(canvas.s(2)))
    canvas.draw.line(canvas.pts([(x - 45, mid), (x + 45, mid)]), fill=INK, width=int(canvas.s(2)))


def _balloon(canvas: Canvas, anchor: Point, colour: tuple[int, int, int]) -> None:
    x, y = anchor
    cy = y - 62
    canvas.draw.ellipse(
        canvas.pts([(x - 42, cy - 52), (x + 42, cy + 52)]), fill=colour, outline=INK, width=int(canvas.s(3))
    )
    canvas.draw.polygon(canvas.pts([(x, y - 11), (x - 8, y), (x + 8, y)]), fill=colour, outline=INK)
    canvas.draw.ellipse(canvas.pts([(x - 22, cy - 34), (x - 8, cy - 14)]), fill=(255, 255, 255, 110))


def draw(spec: StringsSpec, seed: int) -> Drawing:
    """Draw the scene; the answer is the name of whoever holds the target colour's string."""
    tied, strings, anchors, checks, used = layout(spec, seed)
    background = (228, 241, 252) if spec.scene is Scene.KITES else (250, 248, 240)
    canvas = Canvas(WIDTH, HEIGHT, background)
    for line in strings:
        canvas.draw.line(canvas.pts(line), fill=STRING_COLOUR, width=int(canvas.s(3)), joint="curve")
    shape = _kite if spec.scene is Scene.KITES else _balloon
    for o, anchor in enumerate(anchors):
        shape(canvas, anchor, COLOURS[spec.colours[o]])
    for h, x in enumerate(_holder_x(len(spec.names))):
        _child(canvas, x, spec.names[h])
    holder = tied.index(spec.colours.index(spec.target))
    checks = {
        **checks,
        "objects_left_to_right": list(spec.colours),
        "held_by": [spec.names[tied.index(o)] for o in range(len(tied))],
    }
    return Drawing(canvas.finish(), spec.names[holder], used, checks)

# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Polyline geometry for the legibility checks (pure Python, no third-party code)."""

from __future__ import annotations

import bisect
import itertools
import math
from collections.abc import Sequence

Point = tuple[float, float]
Polyline = Sequence[Point]


def distance(a: Point, b: Point) -> float:
    """Euclidean distance between two points."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def length(line: Polyline) -> float:
    """Arc length of a polyline."""
    return sum(distance(line[i], line[i + 1]) for i in range(len(line) - 1))


class YIndex:
    """Vertices and segments of a polyline sorted by height, for fast local queries."""

    def __init__(self, line: Polyline) -> None:
        self.points = sorted(line, key=lambda p: p[1])
        self.ys = [p[1] for p in self.points]
        segments = [(min(a[1], b[1]), max(a[1], b[1]), a, b) for a, b in itertools.pairwise(line)]
        self.segments = sorted(segments, key=lambda s: s[0])
        self.seg_ymin = [s[0] for s in self.segments]
        self.tallest = max((s[1] - s[0] for s in self.segments), default=0.0)

    def nearest(self, point: Point, radius: float) -> float:
        """Distance to the nearest vertex within `radius` in y (infinity when none is that close)."""
        lo = bisect.bisect_left(self.ys, point[1] - radius)
        hi = bisect.bisect_right(self.ys, point[1] + radius)
        return min((distance(point, q) for q in self.points[lo:hi]), default=math.inf)

    def overlapping(self, ymin: float, ymax: float) -> list[tuple[Point, Point]]:
        """Segments whose height range overlaps [ymin, ymax]."""
        lo = bisect.bisect_left(self.seg_ymin, ymin - self.tallest)
        hi = bisect.bisect_right(self.seg_ymin, ymax)
        return [(s[2], s[3]) for s in self.segments[lo:hi] if s[1] >= ymin]


def nearest(point: Point, line: Polyline | YIndex, radius: float = math.inf) -> float:
    """Distance from a point to the nearest vertex of a densely sampled polyline.

    With a finite `radius` (and preferably a prebuilt YIndex) only vertices within `radius` in y are
    examined; anything further away returns infinity, which is all the threshold checks need.
    """
    index = line if isinstance(line, YIndex) else YIndex(line)
    if math.isinf(radius):
        return min((distance(point, q) for q in index.points), default=math.inf)
    return index.nearest(point, radius)


def longest_close_run(a: Polyline, b: Polyline | YIndex, threshold: float) -> float:
    """Longest stretch of `a` (arc length) that stays within `threshold` of `b`.

    A clean crossing gives a short run; two lines running side by side give a long one, which a person
    could misread as one line or lose track of.
    """
    index = b if isinstance(b, YIndex) else YIndex(b)
    best = run = 0.0
    for i in range(1, len(a)):
        if index.nearest(a[i], threshold) < threshold:
            run += distance(a[i - 1], a[i])
            best = max(best, run)
        else:
            run = 0.0
    return best


def _cross(o: Point, a: Point, b: Point) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def segment_intersection(p1: Point, p2: Point, q1: Point, q2: Point) -> Point | None:
    """Intersection point of two segments, or None when they do not properly cross."""
    d1, d2 = _cross(q1, q2, p1), _cross(q1, q2, p2)
    d3, d4 = _cross(p1, p2, q1), _cross(p1, p2, q2)
    if (d1 > 0) == (d2 > 0) or (d3 > 0) == (d4 > 0) or d1 == d2:
        return None
    t = d1 / (d1 - d2)
    return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))


def crossings(a: Polyline, b: Polyline | YIndex) -> list[Point]:
    """All points where polyline `a` properly crosses polyline `b`."""
    index = b if isinstance(b, YIndex) else YIndex(b)
    found: list[Point] = []
    for i in range(len(a) - 1):
        p1, p2 = a[i], a[i + 1]
        for q1, q2 in index.overlapping(min(p1[1], p2[1]), max(p1[1], p2[1])):
            hit = segment_intersection(p1, p2, q1, q2)
            if hit is not None:
                found.append(hit)
    return found


def crossing_angle(a: Polyline, b: Polyline, at: Point) -> float:
    """Angle in degrees (0-90) between the two lines' local directions near a crossing point."""

    def direction(line: Polyline) -> tuple[float, float]:
        i = min(range(len(line) - 1), key=lambda k: distance(line[k], at) + distance(line[k + 1], at))
        dx, dy = line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]
        return dx, dy

    (ax, ay), (bx, by) = direction(a), direction(b)
    cos = abs(ax * bx + ay * by) / (math.hypot(ax, ay) * math.hypot(bx, by))
    return math.degrees(math.acos(min(1.0, cos)))

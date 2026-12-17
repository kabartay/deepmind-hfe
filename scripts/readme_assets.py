# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Draw the README images: logo, banner and results chart (`python -m scripts.readme_assets`).

The chart counts are copied from docs/DESIGN.md section 4; update both together.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

#: Default output folder, relative to the repository root.
OUT_DIR = Path("docs/assets")

SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"

#: One fork, tines up, centred on x = 0; 100 wide, 600 tall.
FORK = (
    "M-46,0 C-50,60 -52,110 -50,150 C-48,200 -22,214 -15,250 C-10,290 -14,360 -22,470 "
    "C-27,540 -28,600 0,600 C28,600 27,540 22,470 C14,360 10,290 15,250 C22,214 48,200 50,150 "
    "C52,110 50,60 46,0 C42,-8 38,-4 37,4 L31,118 C30,130 20,130 19,118 L18,4 C17,-6 11,-6 10,4 "
    "L7,118 C6,130 -6,130 -7,118 L-10,4 C-11,-6 -17,-6 -18,4 L-19,118 C-20,130 -30,130 -31,118 "
    "L-37,4 C-38,-4 -42,-8 -46,0 Z"
)

INK = "#1f1a14"
CREAM = "#f7efe0"
#: Stacked forks from the bottom one to the top one.
METALS = ("#7d5a24", "#a87a30", "#cf9d45", "#f2cf87")


@dataclass(frozen=True)
class Family:
    """Remote screen result of one task family.

    Attributes:
        name: Candidate id.
        correct: Draws the judge marked correct, over the three models.
        graded: Draws that were graded.
    """

    name: str
    correct: int
    graded: int

    @property
    def share(self) -> float:
        """Share of graded draws that were correct, 0 to 1."""
        return self.correct / self.graded


@dataclass(frozen=True)
class Theme:
    """Colours of one chart theme."""

    surface: str
    text: str
    muted: str
    grid: str
    bar: str
    accent: str


GROUPS: tuple[tuple[str, tuple[Family, ...]], ...] = (
    (
        "Scripted drawings",
        (
            Family("arrow-house", 24, 24),
            Family("cup-rings", 24, 24),
            Family("cup-rings-dense", 24, 24),
            Family("kite-post", 24, 24),
            Family("kite-strings", 23, 24),
            Family("kite-braid", 22, 24),
        ),
    ),
    (
        "Text",
        (
            Family("facing-sides", 6, 6),
            Family("rolled-socks", 6, 6),
            Family("short-wall", 6, 6),
            Family("two-answers", 6, 6),
            Family("void-step", 5, 5),
        ),
    ),
    (
        "Real photos",
        (
            Family("nested-spoons", 24, 24),
            Family("hidden-cutlery", 19, 24),
            Family("fork-heap", 4, 6),
            Family("stacked-cutlery", 5, 18),
        ),
    ),
)
#: Family that supplied both finals.
FINALIST = "stacked-cutlery"

THEMES = {
    "light": Theme("#ffffff", "#1f1a14", "#665f55", "#e6e1d8", "#8b96a3", "#d9691f"),
    "dark": Theme("#0d1117", "#f0ece4", "#a39c90", "#2a2f37", "#6f7b89", "#f08a3c"),
}


def fork(x: float, y: float, scale: float, angle: float, fill: str, edge: str) -> str:
    """Return one fork as an SVG path, with (x, y) at its tine tips."""
    return (
        f'<path d="{FORK}" transform="translate({x:g} {y:g}) rotate({angle:g}) scale({scale:g})" '
        f'fill="{fill}" stroke="{edge}" stroke-width="{2 / scale:.2f}" stroke-linejoin="round"/>'
    )


def svg(width: int, height: int, label: str, body: Sequence[str]) -> str:
    """Wrap SVG elements in a document with an accessible label."""
    lines = "\n".join(body)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-label="{label}">\n{lines}\n</svg>\n'
    )


def logo() -> str:
    """Return the mark: one fork with a second one hidden almost exactly beneath it."""
    return svg(
        256,
        256,
        "hfe26 logo: a fork with a second fork hidden beneath it",
        [
            f'<rect width="256" height="256" rx="56" fill="{INK}"/>',
            '<clipPath id="tile"><rect width="256" height="256" rx="56"/></clipPath>',
            '<g clip-path="url(#tile)">',
            fork(148, 40, 0.98, 14, METALS[1], INK),
            fork(170, 34, 0.98, 14, METALS[3], INK),
            "</g>",
        ],
    )


def banner() -> str:
    """Return the README banner: the question, and a stack of four forks."""
    offsets = ((-57, 48), (-38, 32), (-19, 16), (0, 0))
    stack = [fork(1180 + dx, 56 + dy, 0.93, 62, metal, INK) for (dx, dy), metal in zip(offsets, METALS, strict=True)]
    return svg(
        1280,
        400,
        "How many forks? Simple photos that frontier models miscount.",
        [
            f'<rect width="1280" height="400" rx="20" fill="{INK}"/>',
            *stack,
            f'<g fill="{CREAM}">',
            f'<text x="64" y="92" font-family="{SANS}" font-size="24" font-weight="600" '
            f'fill="{METALS[2]}">hfe26</text>',
            f'<text x="60" y="196" font-family="{SERIF}" font-size="84">How many</text>',
            f'<text x="60" y="284" font-family="{SERIF}" font-size="84">forks?</text>',
            f'<text x="64" y="342" font-family="{SANS}" font-size="23" opacity="0.8">'
            "Simple photos that frontier models miscount</text>",
            "</g>",
        ],
    )


def results_chart(theme: Theme) -> str:
    """Return the bar chart of correct answers per family for one theme."""
    left, right, row, gap, bar = 210, 760, 27, 40, 14
    body: list[str] = []
    y = 92
    for title, families in GROUPS:
        body.append(f'<text x="24" y="{y}" font-size="14" font-weight="600" fill="{theme.text}">{title}</text>')
        for family in families:
            y += row
            final = family.name == FINALIST
            end = left + (right - left) * family.share
            top = y - bar + 2
            weight = "600" if final else "400"
            ink = theme.text if final else theme.muted
            body += [
                f'<text x="{left - 14}" y="{y}" text-anchor="end" font-weight="{weight}" fill="{ink}">'
                f"{family.name}</text>",
                f'<path d="M{left},{top} H{end - 4:.1f} q4,0 4,4 v{bar - 8} q0,4 -4,4 H{left} Z" '
                f'fill="{theme.accent if final else theme.bar}"/>',
                f'<text x="{end + 10:.1f}" y="{y}" font-weight="{weight}" fill="{theme.text}">'
                f"{round(100 * family.share)}%</text>",
                f'<text x="876" y="{y}" text-anchor="end" fill="{theme.muted}">'
                f"{family.correct} of {family.graded}</text>",
            ]
        y += gap
    bottom = y - gap + 14
    grid = [f'<line x1="{x:g}" x2="{x:g}" y1="76" y2="{bottom}" stroke="{theme.grid}"/>' for x in (left, right)]
    head = [
        f'<rect width="900" height="{bottom + 22}" rx="12" fill="{theme.surface}"/>',
        f'<g font-family="{SANS}" font-size="14">',
        f'<text x="24" y="34" font-size="18" font-weight="600" fill="{theme.text}">'
        "Hidden objects in real photos were the hardest</text>",
        f'<text x="24" y="56" fill="{theme.muted}">'
        "Correct answers per task family, three models together, our screens</text>",
    ]
    label = "Bar chart: correct answers per task family; stacked-cutlery is lowest at 5 of 18"
    return svg(900, bottom + 22, label, [*head, *grid, *body, "</g>"])


def render() -> dict[str, str]:
    """Return every README image as file name to SVG text."""
    images = {"logo.svg": logo(), "banner.svg": banner()}
    for name, theme in THEMES.items():
        images[f"results-{name}.svg"] = results_chart(theme)
    return images


def main(argv: Sequence[str] | None = None) -> int:
    """Write the README images."""
    parser = argparse.ArgumentParser(description="Draw the README images.")
    parser.add_argument("--out", type=Path, default=OUT_DIR, help="output folder")
    out: Path = parser.parse_args(argv).out
    out.mkdir(parents=True, exist_ok=True)
    for name, text in render().items():
        (out / name).write_text(text, encoding="utf-8")
        print(out / name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

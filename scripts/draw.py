# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Draw a candidate image and print its answer key (openspec add-drawn-images).

Usage (from the repo root):
    .venv/bin/python -m scripts.draw strings --scene kites --names Anna,Ben,Mia,Leo \
        --colours red,blue,green,yellow --target red --seed 1 --out candidates/<id>/seed.png
    .venv/bin/python -m scripts.draw rings --count 9 --min-overlapping 7 --seed 1 --out ...
    .venv/bin/python -m scripts.draw pointer --numbers 2,4,6,8,10,12,14,16 --seed 1 --out ...

Copy the printed command and JSON into the candidate's notes: the seed actually used is in the JSON.
"""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

from scripts.drawings import pointer, rings, strings
from scripts.drawings.canvas import Drawing


def _csv(value: str) -> tuple[str, ...]:
    return tuple(v.strip() for v in value.split(",") if v.strip())


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m scripts.draw", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="kind", required=True)
    s = sub.add_parser("strings", help="tangled strings to kites or balloons (C3)")
    s.add_argument("--scene", choices=[e.value for e in strings.Scene], default="kites")
    s.add_argument("--names", type=_csv, required=True)
    s.add_argument("--colours", type=_csv, required=True)
    s.add_argument("--target", required=True)
    s.add_argument("--min-crossings", type=int, default=3)
    s.add_argument("--min-total", type=int, default=7)
    s.add_argument("--braid-levels", type=int, default=0, help="0 = free wavy strings; 6-9 = dense braid")
    s.add_argument("--swap-prob", type=float, default=0.6)
    s.add_argument("--post", action="store_true", help="tie the target's string to a post (B1; answer nobody)")
    r = sub.add_parser("rings", help="overlapping cup rings on a napkin (A1)")
    r.add_argument("--count", type=int, required=True)
    r.add_argument("--stain", choices=sorted(rings.STAINS), default="coffee")
    r.add_argument("--min-overlapping", type=int, default=0)
    r.add_argument("--radius", type=float, nargs=2, default=(75.0, 115.0), metavar=("MIN", "MAX"))
    p = sub.add_parser("pointer", help="arrow to one house in a row (A2)")
    p.add_argument("--numbers", type=_csv, required=True)
    p.add_argument("--note", default="My house")
    for each in (s, r, p):
        each.add_argument("--seed", type=int, default=1)
        each.add_argument("--out", type=Path, required=True)
    return parser


def make(args: argparse.Namespace) -> Drawing:
    """Build the drawing the arguments describe."""
    if args.kind == "strings":
        spec = strings.StringsSpec(
            strings.Scene(args.scene),
            args.names,
            args.colours,
            args.target,
            args.min_crossings,
            args.min_total,
            args.braid_levels,
            args.swap_prob,
            args.post,
        )
        return strings.draw(spec, args.seed)
    if args.kind == "rings":
        return rings.draw(rings.RingsSpec(args.count, args.stain, tuple(args.radius), args.min_overlapping), args.seed)
    return pointer.draw(pointer.PointerSpec(args.numbers, args.note), args.seed)


def main(argv: list[str] | None = None) -> int:
    """Draw, save, print the key."""
    args = _parser().parse_args(argv)
    try:
        drawing = make(args)
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    drawing.save(args.out)
    command = "python -m scripts.draw " + shlex.join(sys.argv[1:] if argv is None else argv)
    print(json.dumps({"command": command, "answer": drawing.answer, "seed_used": drawing.seed, **drawing.checks}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Import one of the owner's photos into a candidate: upright, no metadata, sandbox-sized JPEG.

Usage (from the repo root):
    .venv/bin/python -m scripts.import_photo ~/Desktop/IMG_1234.HEIC candidates/<id>/seed.jpg

The photo is turned upright from its EXIF orientation, then saved WITHOUT any metadata (no GPS,
camera, time or owner fields), with its longest side cut to 2400 px and JPEG quality 90, so all
three sandbox models receive the same bytes (Anthropic's 3.6 MB limit is never reached).
HEIC files are first converted with macOS `sips`, since Pillow cannot read them here.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

#: Longest side of an imported photo, px.
MAX_SIDE = 2400
#: JPEG quality of an imported photo.
QUALITY = 90


def import_photo(src: Path, out: Path, max_side: int = MAX_SIDE) -> tuple[int, int]:
    """Write `src` to `out` as an upright, metadata-free JPEG and return its size (w, h).

    Args:
        src: Photo file (.jpg, .jpeg, .png or .heic).
        out: Destination .jpg path; parent folders are created.
        max_side: Longest side allowed, px.

    Raises:
        ValueError: `out` is not a .jpg/.jpeg path, or a HEIC file cannot be converted.
    """
    if out.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError(f"output must be .jpg: {out}")
    with tempfile.TemporaryDirectory() as tmp:
        readable = _readable(src, Path(tmp))
        with Image.open(readable) as raw:
            img = ImageOps.exif_transpose(raw).convert("RGB")
    img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    clean = Image.new("RGB", img.size)
    clean.paste(img)
    out.parent.mkdir(parents=True, exist_ok=True)
    clean.save(out, "JPEG", quality=QUALITY, optimize=True)
    return clean.size


def _readable(src: Path, tmp: Path) -> Path:
    if src.suffix.lower() != ".heic":
        return src
    sips = shutil.which("sips")
    if sips is None:
        raise ValueError("HEIC needs macOS sips; export the photo as JPEG instead")
    dst = tmp / (src.stem + ".jpg")
    subprocess.run([sips, "-s", "format", "jpeg", str(src), "--out", str(dst)], check=True, capture_output=True)
    return dst


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(prog="python -m scripts.import_photo", description=__doc__.splitlines()[0])
    parser.add_argument("src", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--max-side", type=int, default=MAX_SIDE)
    args = parser.parse_args(argv)
    w, h = import_photo(args.src.expanduser(), args.out, args.max_side)
    print(f"{args.out} {w}x{h}, metadata removed; count the objects yourself before writing the key")
    return 0


if __name__ == "__main__":
    sys.exit(main())

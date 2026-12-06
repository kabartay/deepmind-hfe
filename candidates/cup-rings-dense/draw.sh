#!/usr/bin/env bash
# Rebuild this family's images (run from the repo root). Keys are printed as JSON.
# Difficulty ladder: 15 -> 26 rings.
set -euo pipefail
D=candidates/cup-rings-dense
PY=.venv/bin/python
$PY -m scripts.draw rings --count 15 --stain coffee --radius 60 95 --min-overlapping 11 --seed 1000 --out $D/seed.png
$PY -m scripts.draw rings --count 18 --stain tea --radius 55 85 --min-overlapping 14 --seed 2000 --out $D/v1.png
$PY -m scripts.draw rings --count 22 --stain "red wine" --radius 48 75 --min-overlapping 18 --seed 3000 --out $D/v2.png
$PY -m scripts.draw rings --count 26 --stain coffee --radius 45 68 --min-overlapping 22 --seed 4000 --out $D/v3.png

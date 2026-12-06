#!/usr/bin/env bash
# Rebuild this family's images (run from the repo root). Keys are printed as JSON.
set -euo pipefail
D=candidates/cup-rings
PY=.venv/bin/python
$PY -m scripts.draw rings --count 9 --stain coffee --min-overlapping 7 --seed 1000 --out $D/seed.png
$PY -m scripts.draw rings --count 11 --stain tea --min-overlapping 9 --seed 2000 --out $D/v1.png
$PY -m scripts.draw rings --count 8 --stain "red wine" --min-overlapping 6 --seed 3000 --out $D/v2.png
$PY -m scripts.draw rings --count 12 --stain coffee --min-overlapping 10 --seed 4000 --out $D/v3.png

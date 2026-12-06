#!/usr/bin/env bash
# Rebuild this family's images (run from the repo root). Keys are printed as JSON.
set -euo pipefail
D=candidates/arrow-house
PY=.venv/bin/python
$PY -m scripts.draw pointer --numbers 2,4,6,8,10,12,14,16 --note "My house" --seed 1000 --out $D/seed.png
$PY -m scripts.draw pointer --numbers 1,3,5,7,9,11,13,15 --note "Grandma lives here" --seed 2100 --out $D/v1.png
$PY -m scripts.draw pointer --numbers 21,22,23,24,25,26,27 --note "Party here!" --seed 3000 --out $D/v2.png
$PY -m scripts.draw pointer --numbers 40,42,44,46,48,50,52,54 --note "Lost cat seen here" --seed 4000 --out $D/v3.png

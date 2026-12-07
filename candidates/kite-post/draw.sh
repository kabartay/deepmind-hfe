#!/usr/bin/env bash
# Rebuild this family's images (run from the repo root). Keys are printed as JSON.
set -euo pipefail
D=candidates/kite-post
PY=.venv/bin/python
B="--braid-levels 7 --min-crossings 4 --min-total 10 --post"
$PY -m scripts.draw strings --scene kites --names Anna,Ben,Mia,Leo,Sara --colours red,blue,green,yellow,purple,orange --target blue $B --seed 1000 --out $D/seed.png
$PY -m scripts.draw strings --scene balloons --names Max,Eva,Tom,Lily,Sam --colours green,orange,red,purple,blue,yellow --target orange $B --seed 2000 --out $D/v1.png
$PY -m scripts.draw strings --scene kites --names Zoe,Adam,Ella,Owen,Ruby,Jack --colours yellow,red,pink,blue,green,purple,orange --target purple --braid-levels 8 --min-crossings 5 --min-total 13 --post --seed 3000 --out $D/v2.png
$PY -m scripts.draw strings --scene balloons --names Nora,Leo,Mia,Ben,Eva --colours pink,blue,yellow,green,red,orange --target red $B --seed 4000 --out $D/v3.png

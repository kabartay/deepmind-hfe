#!/usr/bin/env bash
# Rebuild this family's images (run from the repo root). Keys are printed as JSON.
set -euo pipefail
D=candidates/kite-strings
PY=.venv/bin/python
$PY -m scripts.draw strings --scene kites --names Anna,Ben,Mia,Leo --colours red,blue,green,yellow --target red --seed 1000 --out $D/seed.png
$PY -m scripts.draw strings --scene kites --names Sara,Tom,Eva,Max --colours orange,green,purple,blue --target green --seed 2000 --out $D/v1.png
$PY -m scripts.draw strings --scene balloons --names Lily,Sam,Nora,Jack --colours yellow,red,blue,green --target blue --seed 3000 --out $D/v2.png
$PY -m scripts.draw strings --scene balloons --names Zoe,Adam,Ella,Owen,Ruby --colours red,orange,green,blue,purple --target orange --min-total 9 --seed 4000 --out $D/v3.png

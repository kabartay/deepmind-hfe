#!/usr/bin/env bash
# Rebuild this family's images (run from the repo root). Keys are printed as JSON.
# Difficulty ladder: 5 -> 7 strings, 7 -> 9 braid levels.
set -euo pipefail
D=candidates/kite-braid
PY=.venv/bin/python
$PY -m scripts.draw strings --scene kites --names Anna,Ben,Mia,Leo,Sara --colours red,blue,green,yellow,purple --target blue --braid-levels 7 --min-crossings 4 --min-total 8 --seed 1000 --out $D/seed.png
$PY -m scripts.draw strings --scene kites --names Tom,Eva,Max,Lily,Sam,Nora --colours orange,green,purple,red,yellow,blue --target purple --braid-levels 8 --min-crossings 5 --min-total 12 --seed 2000 --out $D/v1.png
$PY -m scripts.draw strings --scene balloons --names Jack,Zoe,Adam,Ella,Owen,Ruby --colours blue,yellow,red,orange,green,purple --target yellow --braid-levels 9 --min-crossings 6 --min-total 16 --seed 3000 --out $D/v2.png
$PY -m scripts.draw strings --scene kites --names Anna,Ben,Mia,Leo,Sara,Tom,Eva --colours green,red,pink,blue,orange,yellow,purple --target pink --braid-levels 9 --min-crossings 6 --min-total 18 --seed 4000 --out $D/v3.png

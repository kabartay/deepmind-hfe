#!/usr/bin/env bash
# Refresh local reference material (never committed): public split, competition pages, forum topics.
# Usage: scripts/fetch_refs.sh            (needs the kaggle CLI logged in)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/hfe-public refs/competition refs/forum
kaggle datasets download deepmind/hfe-public -p data/hfe-public --unzip -q
kaggle benchmarks leaderboard deepmind/hfe -s > refs/leaderboard.txt
kaggle benchmarks topics list deepmind/hfe --sort-by recent > refs/forum/topics.txt
# competition pages: the CLI's `pages` subcommand mis-parses the competition argument, so use the API
# through the interpreter that hosts the kaggle CLI (uv tool install by default)
KAGGLE_PY="${KAGGLE_PY:-$HOME/.local/share/uv/tools/kaggle/bin/python}"
"$KAGGLE_PY" - <<'PY'
from kaggle.api.kaggle_api_extended import KaggleApi
api = KaggleApi(); api.authenticate()
for page in api.competition_list_pages("hfe-competition"):
    name = page.name.strip().replace(" ", "_").replace("/", "_")
    open(f"refs/competition/{name}.md", "w").write(page.content or "")
PY
echo "topics: read one with  kaggle benchmarks topics show deepmind/hfe <id>"

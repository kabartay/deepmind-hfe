# Pipelines

Every command, in the order of use. Run from the repo root with the project venv.

## Setup

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
scripts/fetch_refs.sh          # data/hfe-public, refs/competition, refs/forum, refs/leaderboard.txt
```

Gates before every commit:

```bash
.venv/bin/python -m pytest -q
.venv/bin/ruff check hfe26 scripts tests && .venv/bin/ruff format --check hfe26 scripts tests
.venv/bin/mypy
```

## Candidates

```bash
cp -r candidates/_template candidates/<id>     # then edit candidate.yaml, add images
.venv/bin/python -m hfe26 list                 # id, status, category, prompt count
.venv/bin/python -m hfe26 lint [<id> ...]      # exit 1 on errors
```

## Drawn images (openspec add-drawn-images)

```bash
.venv/bin/python -m scripts.draw strings --scene kites|balloons --names A,B,C,D --colours red,blue,green,yellow \
    --target red [--min-crossings 3 --min-total 7] [--braid-levels 8 --swap-prob 0.6] [--post] --seed N --out candidates/<id>/seed.png   # C3 tangled strings
.venv/bin/python -m scripts.draw rings --count 9 [--stain coffee|tea|"red wine" --min-overlapping 7 --radius 60 95] --seed N --out ...  # A1
.venv/bin/python -m scripts.draw pointer --numbers 2,4,6,8,10,12,14,16 [--note "My house"] --seed N --out ...        # A2
candidates/<id>/draw.sh                         # rebuild a family's images; prints each key as JSON
```

Each generator searches forward from `--seed` to the first layout that passes its legibility checks and
prints the seed used, the answer key and the check numbers. Same arguments, same image bytes. Space the
seeds of one family 1000 apart so variants get different layouts, then look at every image and trace the
key by hand.

## Owner's photos (A1, C1)

```bash
.venv/bin/python -m scripts.import_photo ~/Desktop/IMG_1234.HEIC candidates/<id>/seed.jpg   # upright, no metadata, <= 2400 px
```

Removes every metadata field (GPS, camera, time), applies the EXIF rotation, caps the longest side at
2400 px (`--max-side N` to change) and writes JPEG quality 90. HEIC files need macOS (`sips`). Look at the
result before screening. The answer key is the owner's own count, written before screening.

## README images

```bash
.venv/bin/python -m scripts.readme_assets      # logo, banner, results chart into docs/assets/
```

The chart counts are copied from docs/DESIGN.md section 4; a test checks the totals and that the files are
current.

## Local screen (model proxy; ask the owner first, CLAUDE.md)

```bash
kaggle benchmarks init -y                      # .env with MODEL_PROXY_URL / MODEL_PROXY_API_KEY, valid 1 h
.venv/bin/python -m hfe26 models               # sets: local, quick, sandbox (sandbox not reachable locally)
.venv/bin/python -m hfe26 screen <id> --dry-run
# cheapest first look: the strongest local model, seed only, 2 draws (2 model + up to 2 judge calls)
.venv/bin/python -m hfe26 screen <id> --models quick --prompts seed --draws 2
# full family on the local set: 3 models x 4 prompts x 6 draws = 72 model calls + up to 72 judge calls
.venv/bin/python -m hfe26 screen <id>
.venv/bin/python -m hfe26 report runs/<run>    # re-print a summary
```

Options: `--models <set|slug,slug>`, `--prompts seed,v1`, `--draws N`, `--workers N`, `--effort
low|medium|high`, `--judge google/<slug>`. Each run writes `runs/<UTC stamp>-<id>-proxy/` with
`meta.json`, `draws.jsonl` (every response, judged) and `summary.md`. Copy the summary line into
docs/DESIGN.md section 4.

Read the wrong answers in `draws.jsonl`: a failure counts only if the model saw everything it needed and
the judge was right.

## Remote screen on the sandbox models (private Kaggle benchmark task)

```bash
.venv/bin/python -m hfe26 remote <id> --dry-run              # plan and call count
.venv/bin/python -m hfe26 remote <id> --prompts seed --draws 2  # cheap first look on the 3 sandbox models
.venv/bin/python -m hfe26 remote <id>                          # whole family, 6 draws, effort high
```

Options: `--models <set|slug,slug>` (default `sandbox`; any slug from `kaggle benchmarks tasks models`),
`--prompts`, `--draws`, `--effort none|low|medium|high|default`. It renders `runs/remote/hfe26-<id>.py`,
pushes it (private; a re-push makes a new version), runs it with `--wait`, downloads to
`runs/remote/download/` and writes `runs/<stamp>-<id>-kaggle/` like a local screen. Never run
`kaggle benchmarks tasks publish`.

**Quota:** a 403 "max estimated cost ... exceeds your available quota" is an error, not a model failure, and
it can hit the judge call too (2026-12-07). Run one family at a time. After a refusal, probe with one call
(`--prompts seed --draws 1 --models claude-sonnet-5-5-default`), then rerun only the refused models.

Manual steps if something breaks:

```bash
kaggle benchmarks tasks status hfe26-<id>
kaggle benchmarks tasks log hfe26-<id> -m gpt-6.2-sol
kaggle benchmarks tasks list            # our tasks all start with hfe26-
```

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
.venv/bin/ruff check hfe26 tests && .venv/bin/ruff format --check hfe26 tests
.venv/bin/mypy
```

## Candidates

```bash
cp -r candidates/_template candidates/<id>     # then edit candidate.yaml, add images
.venv/bin/python -m hfe26 list                 # id, status, category, prompt count
.venv/bin/python -m hfe26 lint [<id> ...]      # exit 1 on errors
```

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

## Remote screen on the sandbox models (proposed, not built)

`kaggle benchmarks tasks push <slug> -f <file>` then `kaggle benchmarks tasks run <slug> -m gemini-4-hydrogen
-m claude-sonnet-5-5-default -m gpt-6.2-sol --wait`; results via `tasks status` and `tasks download`. See
openspec `add-remote-screen`. Needs the owner's yes.

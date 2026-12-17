# hfe26: task development for Humanity's First Exam

![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)
![Typed: mypy strict](https://img.shields.io/badge/typed-mypy%20strict-blue.svg)
![Lint: ruff](https://img.shields.io/badge/lint-ruff-blue.svg)

Workspace for an entry to the Kaggle hackathon
[Humanity's First Exam Tasks](https://www.kaggle.com/competitions/hfe-competition) (Google DeepMind).

[Humanity's First Exam](https://www.kaggle.com/benchmarks/deepmind/hfe) (HFE) measures the reliability
floor of frontier models. It uses simple text and image tasks that adults solve in a minute or two,
grouped into four-prompt families, and scores whether a model gets every variant right every time
(family pass^4). Participants extend it with new tasks that humans get right and models get wrong. Each
participant selects 2 tasks for judging by 2026-12-15.

The repository was private during the competition and was made public on 2026-12-17, after submissions
closed. It holds every task we tried, with images and answers: **please do not use them as training data.**

## Status

**Submitted.** Finals selected 2026-12-15: two owner photos of forks stacked almost exactly on top of
each other (stacked-cutlery seed and v2). Official runs: the 2-fork task failed 3/3 models, the 4-fork task 2/3.
Outcome, gaps and lessons: [docs/DESIGN.md](docs/DESIGN.md) section 5.

| | |
|---|---|
| Families screened | 11 drawn and text (all solved, dropped); 4 photo (stacked cutlery fails) |
| Tests | 77 |
| Deadline | 2026-12-15 23:59 UTC, passed |
| Judging | started; selected tasks announced in early 2027 |

## How a task gets made

1. **Idea** from a failure mode in [docs/IDEAS.md](docs/IDEAS.md), written as a seed and 3 variants in
   `candidates/<id>/candidate.yaml`. Images are owner photos (`python -m scripts.import_photo`) or
   scripted drawings.
2. **Lint** (`python -m hfe26 lint <id>`) checks it against the organisers' four criteria and rejection
   list: unknown category, no answer format, rubric without a wrong case, off-limits or viral wording,
   missing image, no human check.
3. **Screens**: `python -m hfe26 remote <id>` runs the family on the three sandbox models and the official
   judge through a private Kaggle benchmark task (D10). `python -m hfe26 screen <id>` follows the official protocol: 6 single-turn draws per
   prompt and model, high reasoning effort, and the official equivalence-judge prompt. It reports
   correct/graded counts, refusals, our fail rule and family pass^4. The models reachable locally are
   weaker than the sandbox's (D4). If they solve a task, it is dropped before any sandbox quota is spent.
4. **Human check**: people who have not seen the task answer it without tools, and we time them.
5. **Sandbox**: the owner submits on Kaggle and reads every response, to check that each failure comes
   from the skill and not from a broken task.
6. **Selection**: the 2 tasks that best meet all four criteria, ideally testing different skills.

## Quick start

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m pytest -q

scripts/fetch_refs.sh                      # public split + Kaggle pages into data/ and refs/ (not committed)
kaggle benchmarks init -y                  # model proxy key into .env (gitignored, 1 h)
.venv/bin/python -m hfe26 models           # configured model sets
.venv/bin/python -m hfe26 lint             # all candidates
.venv/bin/python -m hfe26 screen <id> --dry-run
```

All commands: [docs/PIPELINES.md](docs/PIPELINES.md). Code layout: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Credits

The judge prompt and request shapes come from the HFE public dataset (Google DeepMind, CC-BY-4.0); see
[NOTICE](NOTICE).

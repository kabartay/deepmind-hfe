# Working rules for this repository

Personal entry to the Kaggle crowdsourcing hackathon "Humanity's First Exam Tasks" (Google DeepMind,
competition `hfe-competition`, benchmark `deepmind/hfe`). Not Finkele work. Repository, docs and chat are
in English.

## Read first

`docs/COMPETITION.md` (rules, criteria, deadline), `docs/FORUM.md` (organiser rulings), `docs/DATA.md`
(public split, metric, leaderboard), `docs/PAPER.md` (the organisers' tech paper: how
they filtered tasks, where models fail), `docs/DESIGN.md` (decisions and every screening result, failures
included), `docs/IDEAS.md` (idea backlog by failure mode), `docs/PIPELINES.md` (commands),
`docs/SUBMISSION.md` (owner steps on Kaggle), `candidates/README.md` (candidate format),
`openspec/changes/` (open work).

## Competition essentials

- **Status: submitted, in judging.** Both finals were selected on 2026-12-15; submissions are closed and
  selected tasks are announced in early 2027. Outcome and lessons: `docs/DESIGN.md` section 5.
- The entry is **tasks, not code**: short text or image prompts that adults solve in 1-2 minutes without
  tools but frontier models get wrong. They are written, tested and submitted in the Kaggle sandbox
  ("Submit a task" on the benchmark page), which runs Gemini 4 Hydrogen, Claude Sonnet 5.5 and GPT-6.2 Sol.
- The deadline was **2026-12-15 23:59 UTC**. Each participant selected **2 final tasks**; only those are
  judged, on Relatability, Fundamental logic, Reproducibility and Uniqueness. "Models failed 3/3" helps
  iteration but is not the selection criterion.
- Team size 1. Prize: swag (USD 50k in total) for authors of winning tasks and a named credit in a Google
  blog post; no new paper is planned (docs/FORUM.md).

## Confidentiality (contamination)

- Candidate prompts, images and answers never leave this private repository and the Kaggle sandbox: no
  forum, Discord, public repo, public notebook, gist, blog or chat outside this session. Public talk is
  limited to general failure patterns.
- The GitHub repo `kabartay/deepmind-hfe` stays **private**. It must never be made public while
  `candidates/` (or its history) holds real candidates.
- `data/` (public split) and `refs/` (Kaggle pages, forum copies) are local only. The rules (B.4) forbid
  redistributing competition data; quote only short excerpts in docs.
- Never copy or lightly reword a public-split prompt, an organiser example or a viral prompt
  (Uniqueness); use them only to understand failure modes.

## Who does what

- The **owner** joins the competition, submits tasks in the sandbox, reads model responses, runs human
  checks and selects the 2 finals. Ask before any of these; never act on Kaggle in the owner's name.
- Ideas may be drafted with AI help; the submitted task must be the owner's own original work (rules
  C.14) and every answer key is verified by a person.
- Images are the owner's photos or drawn by our scripts (`python -m scripts.draw`, generators in
  `scripts/drawings/`; each family keeps a `draw.sh` that rebuilds its images), never AI-generated
  ("What gets rejected": warped details, stray text). Every drawn image is looked at by eye and its key
  traced by hand before screening.

## Model calls

- Local screening uses the Kaggle model proxy key from `kaggle benchmarks init -y` (written to `.env`,
  gitignored, expires after 1 hour). It reaches only the models listed in `configs/models.yaml` `local`,
  not the sandbox three (docs/DESIGN.md D4). Model and judge calls run on the owner's Kaggle quota,
  which the sandbox may share: **ask the owner before the first screening run of a session** and state
  the call count (`screen --dry-run`).
- Remote screens (`python -m hfe26 remote`) push private Kaggle benchmark tasks named `hfe26-*` and run
  them on the owner's Kaggle quota: approved by the owner 2026-12-06. State the call count (`--dry-run`)
  before a full family; never `kaggle benchmarks tasks publish`.
- No paid provider API keys (Anthropic, OpenAI, Gemini, Vertex) without the owner's yes.

## Code

- Python 3.12 in `.venv` (`uv pip install --python .venv/bin/python -r requirements-dev.txt`). Run tools
  with `.venv/bin/python`.
- Gates before every commit: `.venv/bin/python -m pytest -q`; `.venv/bin/ruff check hfe26 scripts tests`
  and `.venv/bin/ruff format --check hfe26 scripts tests`; `.venv/bin/mypy` (strict, `hfe26` and `scripts`).
- Clean architecture: `hfe26` domain <- application <- adapters <- interfaces, enforced by
  `tests/test_architecture.py`. New behaviour enters through a port; wiring only in
  `hfe26/interfaces/compose.py`. Type hints and Google-style docstrings on every public item, SPDX
  header on every source file, named constants, unit tests per component.
- Errors derive from `hfe26.application.ports.HfeError`; the CLI turns them into exit code 2.

## Process

- Every non-trivial change is an OpenSpec change (proposal: Why / What Changes / Non-goals / Falsified
  by / Cost; tasks with verify commands); `openspec validate <slug> --strict`; archive when done.
- Every screening run and sandbox result goes into `docs/DESIGN.md` section 4 (run name, models, counts)
  and the candidate's `notes`. Numbers are MEASURED (run name), ESTIMATED (basis) or quoted with source.

## Git

- Author `Mukharbek Organokov <mukharbek.organokov@gmail.com>`. No Claude or AI attribution trailers.
- Commit subjects name the DESIGN entry or openspec change they advance (e.g. `D4: ...`).

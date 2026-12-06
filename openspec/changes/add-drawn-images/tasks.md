## 1. Build

- [ ] 1.1 Generators and CLI with unit tests. Verify: `.venv/bin/python -m pytest -q tests/test_drawings.py`
- [ ] 1.2 Gates cover `scripts/` (ruff, mypy). Verify: `.venv/bin/ruff check hfe26 scripts tests && .venv/bin/mypy`

## 2. Use

- [ ] 2.1 First drawn families in `candidates/`, linted, each image looked at by eye. Verify: `.venv/bin/python -m hfe26 lint`
- [ ] 2.2 Seed prompt of each family screened remotely (also closes add-remote-screen 3.2). Verify: `python -m hfe26 remote <id> --prompts seed --draws 2`

## 3. Docs

- [ ] 3.1 PIPELINES.md (draw commands), DESIGN.md (decision and results), IDEAS.md statuses

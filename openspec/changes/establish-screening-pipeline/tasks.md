## 1. Build

- [x] 1.1 Domain: family, metrics equal to the official grader, lint, report. Verify: `pytest tests/test_domain.py`: 18 passed 2026-12-06
- [x] 1.2 Screening service with fake ports (correct, wrong, refused, error, empty answer). Verify: `pytest tests/test_application.py`: 3 passed 2026-12-06
- [x] 1.3 Proxy client (GenAI, Anthropic, OpenAI Responses parsers, retries), judge (template byte-equal to the dataset's grade.py), images, files. Verify: `pytest tests/test_adapters.py`: 26 passed 2026-12-06
- [x] 1.4 Layer rule and SPDX headers. Verify: `pytest tests/test_architecture.py`: 4 passed; `mypy` strict clean; `ruff` clean 2026-12-06
- [x] 1.5 First live call: one draw on one public-split prompt with `--models quick --draws 1`, to confirm the proxy URL layout and the judge reply. Verify: `python -m hfe26 screen <public-check> --models quick --draws 1` returns a graded draw: owner yes 2026-12-06; run `20261206T182310Z-_local-check-proxy`, Claude Sonnet 5 1/1 correct, judge right (checked by hand)

## 2. Docs

- [x] 2.1 CLAUDE.md, README, COMPETITION, FORUM, DATA, DESIGN (D1-D8), IDEAS, PIPELINES, SUBMISSION, ARCHITECTURE 2026-12-06

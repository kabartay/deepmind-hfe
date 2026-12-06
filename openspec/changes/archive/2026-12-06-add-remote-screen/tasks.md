## 1. Check

- [x] 1.1 Owner yes to pushing private benchmark tasks and spending quota on them: 2026-12-06
- [x] 1.2 One task on a public-split prompt: runs on `gpt-6.2-sol`, `gemini-4-hydrogen`, `claude-sonnet-5-5-default` allowed; official judge reachable. Verify: `kaggle benchmarks tasks status hfe26-local-check`: 3 runs Completed 2026-12-06. Images not yet exercised remotely (first image candidate)

## 2. Build

- [x] 2.1 Renderer, runner, fetcher with unit tests on the recorded run-file layout. Verify: `pytest tests/test_remote.py`: 9 passed; live `python -m hfe26 remote _local-check --draws 1`: run `20261206T183015Z-_local-check-kaggle`, 3/3 correct 2026-12-06

## 3. Docs

- [x] 3.1 DESIGN.md (D10, results), PIPELINES.md, ARCHITECTURE.md 2026-12-06
- [x] 3.2 First image family run remotely (confirms `images.from_base64` reaches all three models). Verify: `python -m hfe26 remote <image-id> --prompts seed --draws 1`

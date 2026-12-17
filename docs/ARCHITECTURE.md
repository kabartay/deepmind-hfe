# Architecture

`hfe26` follows four layers; each imports only inward. `tests/test_architecture.py` enforces it.

```
interfaces  cli.py (python -m hfe26), compose.py (the only wiring)
    |
adapters    proxy.py (Kaggle model proxy: GenAI / Anthropic / OpenAI Responses, SSE, retries)
            judge.py (official equivalence prompt, Yes/No), images.py (provider image limits)
            files.py (.env settings, YAML candidates, JSONL runs, Markdown summary)
            kaggle_task.py (render a family as a private kaggle_benchmarks task)
            kaggle_runs.py (push / run / download through the kaggle CLI; parse run files)
    |
application ports.py (ModelClient, Judge, CandidateRepository, RunSink; HfeError hierarchy)
            screen.py (ScreenService: plan, sample, judge, record; BatchScreenService: remote jobs)
    |
domain      candidate.py (family, prompts, answers, 20 categories), metrics.py (pass@k, reliability@4,
            family pass^4, fail rule), lint.py (criteria and rejection checks), report.py (draws, tallies)
```

## Scripts

`scripts/` sits outside the layers and makes the images; it calls no model.

| Module | Role |
|---|---|
| `scripts/draw.py`, `scripts/drawings/` | scripted drawings with the answer key by construction (D11) |
| `scripts/import_photo.py` | owner's photos: upright, metadata removed, resized |
| `scripts/readme_assets.py` | README logo, banner and results chart (`docs/assets/`) |
| `scripts/fetch_refs.sh` | download the public split and the Kaggle pages (local only) |

## Ports

| Port | Adapter | Fake in tests |
|---|---|---|
| `ModelClient.complete(model, prompt, image)` | `ProxyModelClient` (provider by model prefix: `google/`, `anthropic/`, else OpenAI) | `FakeClient` |
| `Judge.equivalent(prompt, response, target)` | `ProxyJudge` (GenAI `generateContent`, T=0, seed 0) | `FakeJudge` |
| `BatchScreener.screen(candidate, prompts, models, draws, effort)` | `KaggleTaskBackend` (kaggle CLI via an injected runner) | `FakeCli`, inline backend |
| `CandidateRepository` | `YamlCandidates` (`candidates/<id>/candidate.yaml`) | tmp folders |
| `RunSink` | `JsonlRuns` (`runs/<stamp>-<id>-<backend>/`) | `MemorySink` |

## Errors

| Error | Raised by | Handled |
|---|---|---|
| `ConfigError` | settings, candidate loading, images | CLI: message, exit 2 |
| `RefusalError` | model client (content filter, refusal stop) | `ScreenService`: draw = `refused` |
| `ModelCallError` / `TransientError` | transport, parsers, judge | client retries transients 4 times with back-off; `ScreenService`: draw = `error` |

## Settings

| Setting | Where | Default |
|---|---|---|
| `MODEL_PROXY_URL` (or `MODEL_PROXY_BASE_URL`), `MODEL_PROXY_API_KEY`, `MODEL_PROXY_EXPIRY_TIME` | `.env` from `kaggle benchmarks init`, overridden by the environment | none; expiry checked |
| Model sets and judge | `configs/models.yaml` | `local`, judge `google/gemini-3-flash-preview` |
| Draws, workers, effort | CLI flags | 6, 6, `high` |

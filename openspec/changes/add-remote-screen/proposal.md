## Why

The local proxy key reaches only 8 weaker models (docs/DESIGN.md D4). The sandbox's three models
(Gemini 4 Hydrogen, Claude Sonnet 5.5, GPT-6.2 Sol) are listed by `kaggle benchmarks tasks models` and can be
run remotely through Kaggle benchmark tasks, which would let us test all 4 variants of a family on the
exact target models with 6 draws, beyond what the sandbox's limits allow.

## What Changes

- `python -m hfe26 remote-render <id>`: write a private `kaggle_benchmarks` task file for a family (prompts
  and base64 images embedded, n draws in separate chats, official judge prompt, returns counts).
- `remote-run <id>`: `kaggle benchmarks tasks push` then `tasks run -m <model> ... --wait`; `remote-fetch`
  downloads results into `runs/<stamp>-<id>-kaggle/` in the same draw format, so `report` works unchanged.

## Non-goals

Never `publish` a task. No use for the 2 final selections themselves (they go through the sandbox).

## Falsified by

Remote runs that disagree with the sandbox's k/3 on the same seed for most candidates.

## Cost

Unknown quota: each family is 3 models x 4 prompts x 6 draws = 72 calls plus 72 judge calls, run on Kaggle's
side. Creates private benchmark tasks on the owner's account. **Needs the owner's yes before building.**

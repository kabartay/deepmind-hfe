## Why

The entry is two hand-made tasks, and the Kaggle sandbox that tests them has daily spend and rate limits
(docs/FORUM.md). Most simple ideas will be solved by GPT-6.2 Sol (family pass^4 0.875, docs/DATA.md),
so we need a cheap way to reject ideas, to check that a failure survives rewording (Reproducibility),
and to catch the organisers' named rejection reasons before a human reviewer does.

## What Changes

- Candidate format: `candidates/<id>/candidate.yaml`, a family (seed plus variants) with exact or rubric
  answers and at most one image per prompt.
- `python -m hfe26 lint`: the four criteria and the rejection list as static checks.
- `python -m hfe26 screen`: the official protocol (6 draws, temperature 1.0, effort high, the official
  judge prompt) on models reachable with the Kaggle model proxy key; per-cell counts, refusals, errors,
  our fail rule and family pass^4; every draw saved under `runs/`.
- Docs: rules, forum rulings, benchmark facts, design log, idea backlog, owner submission steps.

## Non-goals

No automation of the Kaggle sandbox or of submissions. No screening on the sandbox models (separate
change `add-remote-screen`). No generated task content.

## Falsified by

A candidate that the local screen fails (most draws wrong on all local models) but that the sandbox
solves 0/3 on more than half of such candidates: the filter would then cost more than it saves, and we
would go straight to the sandbox.

## Cost

Code only; no model calls in this change. A full local family screen is 72 model calls plus up to 72 judge
calls on the owner's Kaggle quota (asked per session).

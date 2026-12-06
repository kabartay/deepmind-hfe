# OpenSpec

Context and rules: `config.yaml`. Measured numbers stay in `docs/DESIGN.md`.

## Layout

- `specs/<capability>/spec.md`: what exists now (filled when changes are archived). Capabilities:
  `candidate-lint`, `screening`.
- `changes/<slug>/`: work intended or in progress (`proposal.md`, `tasks.md`, `specs/` deltas).
- `changes/archive/<date>-<slug>/`: finished changes.

## Workflow

1. Proposal (Why / What Changes / Non-goals / Falsified by / Cost) and a spec delta.
2. Tasks, each with the command that verifies it; tick one only with the result next to it.
3. Results into `docs/DESIGN.md` (and `docs/ARCHITECTURE.md` if layers, ports or settings change).
4. `openspec validate <slug> --strict`, then `openspec archive <slug> -y`.

## Count open tasks

```
cat openspec/changes/*/tasks.md 2>/dev/null | grep -c "^- \[ \]"
```

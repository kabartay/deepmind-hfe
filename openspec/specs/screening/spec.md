# screening Specification

## Purpose
TBD - created by archiving change add-remote-screen. Update Purpose after archive.

## Requirements

### Requirement: Remote screening on the sandbox models

The tools SHALL run a candidate family on any model listed by `kaggle benchmarks tasks models` through a
private Kaggle benchmark task and SHALL record the results in the same run format as local screens.

#### Scenario: private task
- **WHEN** a family is screened remotely
- **THEN** the benchmark task is pushed private and never published

### Requirement: Screening follows the official HFE protocol

The `screen` command SHALL sample each selected prompt on each model the requested number of times (6 by
default) as independent single-turn calls at reasoning effort `high`, judge each non-empty answer with the
official equivalence prompt, and write every draw to `runs/<stamp>-<id>-proxy/draws.jsonl` with a Markdown
summary of correct/graded draws, refusals, errors, the fail rule and family pass^4 per model.

#### Scenario: refusal
- **WHEN** a provider refuses or filters a prompt
- **THEN** the draw is recorded as refused, counted as wrong, and shown separately in the summary

#### Scenario: dry run
- **WHEN** `screen --dry-run` is given
- **THEN** the command prints the number of model and judge calls and makes no call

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

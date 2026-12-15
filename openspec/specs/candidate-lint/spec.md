# candidate-lint Specification

## Purpose
TBD - created by archiving change establish-screening-pipeline. Update Purpose after archive.

## Requirements

### Requirement: Candidate families are linted against the organisers' criteria

The `lint` command SHALL report errors that block submission (unknown category, empty skill, empty prompt
or answer, duplicate prompt names, missing image file) and warnings that need a human decision (fewer than
4 prompts, no human check, exact answer without a stated format, rubric without a wrong case, prompts over
120 words, off-limits or refusal-prone wording, viral prompts), and SHALL exit with status 1 when any error
is found.

#### Scenario: missing image
- **WHEN** a prompt names an image file that does not exist
- **THEN** lint reports an error for that prompt and exits with status 1

#### Scenario: exact answer without format
- **WHEN** a prompt has an exact answer and its text states no answer format
- **THEN** lint reports a warning and exits with status 0 if there are no errors

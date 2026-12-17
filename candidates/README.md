# Candidates

One folder per candidate task family: `candidates/<id>/candidate.yaml` plus its images. Copy
`_template/`. Folders starting with `_` are ignored by the tools.

**Never publish anything in this folder** (forum, Discord, public repos, public notebooks, gists):
the organisers ask that candidate prompts, images and answers stay off the public web, and
Uniqueness is judged against all selections. This repository is private for that reason.

## Format

| Field | Meaning |
|---|---|
| `category` | One of the 20 subcategories in docs/DATA.md (checked by `lint`) |
| `skill` | The single everyday skill tested, in one sentence |
| `status` | `draft` -> `screened` (remote or local screen done) -> `submitted` (sent in the Kaggle sandbox) -> `final` (one of the 2 selected) or `dropped` |
| `human_check` | Relatability evidence: how many adults answered correctly without tools, and how long they took |
| `notes` | Idea origin, why models fail, image provenance, sandbox results with dates |
| `prompts` | Seed first, then 3 variants. Each: `name`, `text`, optional `image` (one file, path relative to the folder), `answer` (a string for an exact value, or `{kind: rubric, text: ...}`) |

Exact answers need the format stated in the prompt ("answer with the number only", "separated by
semicolons"). Rubrics must say what counts as wrong ("Answering 'Box 4' is incorrect").

## Loop

1. Make the images: `python -m scripts.import_photo` for the owner's photos, `draw.sh` for drawings. The
   owner confirms every answer key.
2. `python -m hfe26 lint <id>`: criteria and rejection-list checks.
3. `python -m hfe26 remote <id>`: the sandbox models and the official judge (docs/PIPELINES.md). The local
   `screen` is a cheaper first look on weaker models.
4. Human check with people who have not seen the task; record it in `human_check`.
5. Owner submits in the Kaggle sandbox and reads every model response; record the result in `notes`.
6. Owner selects the 2 finals on Kaggle. Done 2026-12-15 (stacked-cutlery seed and v2).

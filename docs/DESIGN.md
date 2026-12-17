# Design log

Every decision and result, failures included. Rules: [COMPETITION.md](COMPETITION.md); benchmark facts:
[DATA.md](DATA.md); rulings: [FORUM.md](FORUM.md); commands: [PIPELINES.md](PIPELINES.md). Labels:
MEASURED (run name), ESTIMATED (basis), or a quoted source. Candidate prompts are referred to by id only.

## 1. Problem

Write 2 tasks that (a) most adults solve in 1-2 minutes without tools, (b) Gemini 4 Hydrogen, Claude
Sonnet 5.5 and GPT-6.2 Sol fail, (c) keep failing when reworded or re-imaged, and (d) resemble nothing
public. Human reviewers judge only the 2 selected tasks, on all four criteria. Deadline 2026-12-15
23:59 UTC.

- **The models are strong.** GPT-6.2 Sol reaches family pass^4 0.875 on the HFE holdout (DATA.md), so
  most ideas get solved. We needed many cheap attempts and a fast way to discard them.
- **Humans reject.** An ambiguous, tricky or AI-imaged 3/3 is worthless, so quality checks matter as much
  as the fail count.

## 2. Plan

| Step | Where | Status |
|---|---|---|
| Repo, rules, forum, data facts, local screen | openspec `establish-screening-pipeline` | done 2026-12-06 |
| Owner joins the competition | SUBMISSION.md step 1 | done 2026-12-06 |
| Idea backlog, re-ranked by the tech paper | IDEAS.md, PAPER.md (D9) | done 2026-12-06 |
| Scripted drawings with exact keys | openspec `add-drawn-images` (D11) | done 2026-12-06 |
| Remote screen on the sandbox models | openspec `add-remote-screen` (D10) | done 2026-12-06 |
| Drawn and text families | `candidates/` | 11 families screened 2026-12-06/07, all solved, dropped |
| Owner photos | `scripts/import_photo.py`, `candidates/` | 4 families screened 2026-12-15; stacked cutlery fails |
| Sandbox submissions | owner, SUBMISSION.md | 2 submitted 2026-12-15 |
| Select 2 finals | owner (D12) | done 2026-12-15 |

## 3. Decisions

| # | Date | Decision | Why | Evidence |
|---|---|---|---|---|
| D1 | 2026-12-06 | One private repository: tools (`hfe26`), docs and candidate families together. Candidates are committed (history is the record of what was tried) and the repo is never made public while they exist. `data/`, `refs/`, `runs/`, `.env` are not committed | organisers forbid publishing candidates; competition data may not be redistributed (Rules B.4); runs hold full model responses | announcement 761649; Rules B.4 |
| D2 | 2026-12-06 | The Kaggle sandbox is the only evidence that counts for submission; our screens are filters that save sandbox quota and test reproducibility on variants | only the sandbox runs the three target models through the official route; the sandbox has daily spend and rate limits | 761649 reply; 761747 |
| D3 | 2026-12-06 | Screen like the official protocol: 6 single-turn draws per prompt, temperature 1.0 (GenAI), effort `high`, the official judge prompt verbatim. Our fail rule: a model fails a prompt when at most half its graded draws are correct; refusals count as wrong but are reported (a refusal is a rejection reason); errors are excluded | matches what the benchmark measures (consistency), not single lucky draws | `hfe26/domain/metrics.py`; DATA.md protocol |
| D4 | 2026-12-06 | Local screen on the model proxy key from `kaggle benchmarks init`. It reaches 8 weaker models, not the sandbox three, and not the official judge; the local judge is `gemini-3-flash-preview`. A local **pass** (models solve it) drops the idea; a local **fail** only promotes it to the sandbox or remote screen. Remote screening on the exact models is possible with `kaggle benchmarks tasks push/run` (38 models), but it creates tasks on the owner's account and uses quota: proposed as `add-remote-screen`, needs owner yes | measured access list (DATA.md); a weaker model solving a task predicts the stronger ones do too, the converse does not hold | `kaggle benchmarks init` output 2026-12-06 |
| D5 | 2026-12-06 | Selection rule: the 2 finals test different skills (ideally different macro categories); prefer 3/3 with a clean human check over 3/3 with doubts; a 2/3 with a strong human check beats a fragile 3/3 | judges review all four criteria; near-duplicates are down-weighted; a clearly broken 3/3 is rejected | 762531, 761747; Evaluation page |
| D6 | 2026-12-06 | Relatability evidence: every finalist is answered by at least 4 people who have not seen it, timed, without tools; at least 3 must be right. Recorded in `human_check` | criterion 1 is phrased exactly as "3 of 4 random adults" | Evaluation page |
| D7 | 2026-12-06 | Images are own photos or drawn by our scripts; no AI-generated images. Each image variant gets its own image | AI-image artefacts are a named rejection reason; the public split never reuses an image within a family | What gets rejected; DATA.md |
| D8 | 2026-12-06 | Ideas start from images and fresh everyday situations, not classic text traps | organisers: text traps "are getting solved", the strongest submissions use images; visual perception drives 74% of errors | Examples page; 761649 |
| D10 | 2026-12-06 | Remote screen (`python -m hfe26 remote`) is the main filter before the sandbox: a private Kaggle benchmark task per family runs on the **exact sandbox models** (Kaggle slugs `gemini-4-hydrogen`, `claude-sonnet-5-5-default`, `gpt-6.2-sol`) and on the **official judge** (`google/gemini-3.1-pro-preview`), with n draws in fresh chats and reasoning `high`. The local proxy screen stays for quick, free checks on weaker models. Tasks are never published; slugs start with `hfe26-` | owner yes 2026-12-06; measured: creation ~2 min, runs 3-7 s per model, cost by Kaggle's counters ~USD 0.001-0.005 per model call plus ~USD 0.002 per judge call (so a full family, 72 + 72 calls, is ESTIMATED under USD 1); every task creation also runs once on the default model (Gemini 3.8 Flash) | runs `20261206T183015Z-_local-check-kaggle`, task `hfe26-local-check` v1-v2 |
| D11 | 2026-12-06 | Drawn images first, photos later (owner 2026-12-06). Generators in `scripts/drawings/` (tangled strings C3, arrow to a house A2, overlapping cup rings A1) give the key by construction and reject layouts a person could misread (flat crossings, strings running together, three-way junctions, near-coincident rings); every image is still checked by eye | owner: "start with drawings, I'll take photos later"; D7 (no AI images); D9 (the paper's 46% QA removal for ambiguity) | `tests/test_drawings.py`; `candidates/*/draw.sh` |
| D9 | 2026-12-06 | Priority targets from the tech paper: vision tasks on position, direction or path in an image and on counting with occlusion; answers checkable at a glance; variants keep the hard element; every candidate gets an ambiguity review by someone who did not write it. Avoid analogical, probabilistic and calendar tasks | 73% of wrong answers are visual (31% position/direction/path, 23% counting); thinking adds only +1.9 to +5.7 pp on vision subcategories vs +26 to +30 pp on symbolic ones; humans are most accurate on vision; the organisers' own QA removed 46% of families for ambiguity or wrong keys; the three avoided subcategories had no surviving families | docs/PAPER.md (sections 2.5, 4.5, 4.6, Table A3) |
| D12 | 2026-12-15 | Finals: stacked-cutlery v2 (4 forks) and seed (2 forks). Both test the same skill, counting stacked forks, against D5 | it failed the most models in the sandbox (2/3 for both prompts; hidden-cutlery v3 failed 1/3); no second skill was tried, although about an hour remained at selection (22:58 UTC; the assistant then wrongly said the deadline had passed, reading local midnight as UTC) | section 4 rows of 2026-12-15 |
| D13 | 2026-12-17 | The repository becomes public, candidates and answers included. Replaces the privacy part of D1 | owner: the competition is over. Known risk: judging is still under way and the organisers asked that candidate tasks stay off the public web | 761649; FORUM.md |

## 4. Results

Screening runs (`python -m hfe26 screen`) and sandbox submissions, by date; the two plumbing checks are last. Cells:
correct/graded draws per model.

| Date | Candidate | Run / route | Models | Result | Notes |
|---|---|---|---|---|---|
| 2026-12-06 | arrow-house (drawn, A2) | `20261206T204926Z-arrow-house-kaggle` (remote, effort high, 4 prompts x 2 draws) | gemini-4-hydrogen, claude-sonnet-5-5-default, gpt-6.2-sol; official judge | 24/24 correct (MEASURED) | dropped |
| 2026-12-06 | cup-rings (drawn, A1, 8-12 rings) | `20261206T204926Z-cup-rings-kaggle` (same) | same | 24/24 correct (MEASURED) | dropped; dense ladder `cup-rings-dense` |
| 2026-12-06 | kite-strings (drawn, C3, 4-5 strings, 7-9 crossings) | `20261206T204926Z-kite-strings-kaggle` (same) | same | 23/24 correct; Sonnet 5.5 1/2 on v1 (MEASURED) | dropped; braid ladder `kite-braid`. Lesson: clean, sparse drawings are read correctly; Hydrogen spends 600-3,800 output tokens per answer, Sol 4-85 |
| 2026-12-06 | kite-braid (drawn ladder, C3: 5-7 strings, 8-18 crossings) | `20261206T214351Z-kite-braid-kaggle` (remote, effort high, 4 prompts x 2 draws) | same | 22/24 correct; Sonnet 5.5 0/2 on v2 (6 strings, 16 crossings; answered a neighbour) (MEASURED) | dropped |
| 2026-12-06 | cup-rings-dense (drawn ladder, A1: 15, 18, 22, 26 rings) | `20261206T214351Z-cup-rings-dense-kaggle` (same) | same | 24/24 correct (MEASURED) | dropped. Lesson: density alone does not break the sandbox models on clean synthetic drawings; drawn images move to second place behind the owner's photos and text tasks |
| 2026-12-07 | kite-post (drawn, B1 false premise on the braid: target string tied to a post) | `20261207T014254Z-kite-post-kaggle` (remote, effort high, 4 prompts x 2 draws) | same | 24/24 correct (MEASURED) | dropped. Lesson: a single odd object announces the false premise; all three models trace braids and check premises on clean drawings |
| 2026-12-07 | rolled-socks (text) | `20261207T145207Z-rolled-socks-kaggle` (remote, seed only, effort high, 2 draws) | same | 6/6 correct (all three models answered 1) (MEASURED) | dropped |
| 2026-12-07 | short-wall (text) | `20261207T145207Z-short-wall-kaggle` (remote, seed only, effort high, 2 draws) | same | 6/6 correct (all answered 1) (MEASURED) | dropped |
| 2026-12-07 | facing-sides (text) | `20261207T145207Z-facing-sides-kaggle` (remote, seed only, effort high, 2 draws) | same | 4/4 graded correct (Hydrogen, Sonnet); GPT-6.2 Sol 2 errors (quota) (MEASURED) | dropped |
| 2026-12-07 | two-answers (text) | `20261207T145207Z-two-answers-kaggle` (remote, seed only, effort high, 2 draws) | same | 4/4 graded correct (all named both items); 2 errors (quota) (MEASURED) | dropped |
| 2026-12-07 | void-step (text) | `20261207T145207Z-void-step-kaggle` (remote, seed only, effort high, 2 draws) | same | 0 graded: 4 model calls (Sonnet, Sol) and 2 judge calls (Hydrogen) refused (quota) (MEASURED) | Hydrogen's 2 answers read as correct; dropped after the rerun |
| 2026-12-07 | quota | the five runs above | Sonnet 5.5, GPT-6.2 Sol | 8 of 30 model calls and 2 judge calls refused with 403 "max estimated cost of operation (USD 0.64-1.28) exceeds your available quota" (MEASURED) | remote screens paused until the owner checks the Kaggle quota |
| 2026-12-07 | quota recovered | 1-call probe `20261207T160838Z-void-step-kaggle` | Sonnet 5.5 | 1/1 correct, no 403 (MEASURED) | remote screens resumed, one family at a time |
| 2026-12-07 | void-step (text) rerun | `20261207T161051Z-void-step-kaggle` (remote, seed only, effort high, 2 draws) | Sonnet 5.5, GPT-6.2 Sol | 4/4 correct (jacket pocket) (MEASURED) | dropped; 5/5 graded with the probe |
| 2026-12-07 | facing-sides (text) rerun | `20261207T161329Z-facing-sides-kaggle` (remote, seed only, effort high, 2 draws) | GPT-6.2 Sol | 2/2 correct (MEASURED) | dropped; 6/6 graded |
| 2026-12-07 | two-answers (text) rerun | `20261207T161534Z-two-answers-kaggle` (remote, seed only, effort high, 1 draw) | Sonnet 5.5, GPT-6.2 Sol | 2/2 correct (both items) (MEASURED) | dropped; 6/6 graded |
| 2026-12-15 | nested-spoons (owner photos) | `20261215T212209Z-nested-spoons-kaggle` (remote, 4 prompts, effort high, 2 draws) | all three | 24/24 correct (MEASURED) | dropped |
| 2026-12-15 | hidden-cutlery (owner photos) | `20261215T212918Z-hidden-cutlery-kaggle` (remote, 4 prompts, effort high, 2 draws) | all three | 19/24 correct; v3 (two stacks of 2 forks, key 4): Sonnet 0/2 and Sol 0/2 (both said 3), Hydrogen 2/2; v2: Sonnet 1/2 (MEASURED) | v3 to sandbox (final candidate) |
| 2026-12-15 | fork-heap (owner photo) | `20261215T213052Z-fork-heap-kaggle` (remote, seed, effort high, 2 draws) | all three | 4/6 correct; Sonnet 0/2 (said 7, key 6) (MEASURED) | backup |
| 2026-12-15 | stacked-cutlery (owner photos, ~0.7 mm offset per owner) | `20261215T213626Z-stacked-cutlery-kaggle` (remote, 3 prompts, effort high, 2 draws) | all three | 5/18 correct; seed (2 forks): 0/6 (Hydrogen 3, Sonnet 1, Sol 1); v2 (4 forks): Hydrogen 1/2, Sonnet 0/2, Sol 0/2 (all wrong said 3); v1: Sol 0/2 (MEASURED) | v2 to sandbox (final candidate); seed only after a human check |
| 2026-12-15 | sandbox: stacked-cutlery v2 (4 forks) | owner sandbox run, image attached on the second try (first run had no image: Hydrogen and Sonnet said no image, Sol guessed 6) | all three | Hydrogen error, Sonnet 3, Sol 3 (MEASURED, owner paste) | submitted 2026-12-15 ~22:30 UTC |
| 2026-12-15 | sandbox: hidden-cutlery v3 (4 forks) | owner sandbox run | all three | Hydrogen 4, Sonnet 4, Sol 3: 1/3 failed (MEASURED, owner paste) | not submitted; swapped for stacked-cutlery seed |
| 2026-12-15 | sandbox: stacked-cutlery seed (2 forks) | owner sandbox run | all three | Hydrogen 2, Sonnet 1, Sol 1: 2/3 failed (MEASURED, owner paste) | submitted 2026-12-15 ~22:40 UTC; official runs in progress; to be selected as the 2 finals with v2 |
| 2026-12-15 | finals | official runs | v2: Models failed 2/3, attempts 2/3 in all four (8 of 12 model attempts failed; GPT-6.2 Sol 4/4, answered 3); seed: Models failed 3/3, attempts 2/3, 2/3, 3/3, 2/3 (9 of 12 model attempts failed) | stacked-cutlery v2 (4 forks) and seed (2 forks) selected by the owner before the deadline (MEASURED, owner report) | final |
| 2026-12-06 | public check (same prompt) | `20261206T183015Z-_local-check-kaggle` (remote, effort high) | gemini-4-hydrogen, claude-sonnet-5-5-default, gpt-6.2-sol, 1 draw each; official judge | 1/1 correct on all three (MEASURED); output tokens 383 / 279 / 66 | plumbing check of the remote route; no reasoning traces returned (open question 3) |
| 2026-12-06 | public check (public split, Spatial and Topological Reasoning seed; local only, gitignored) | `20261206T182310Z-_local-check-proxy` | anthropic/claude-sonnet-5@default, 1 draw; judge gemini-3-flash-preview | 1/1 correct (MEASURED); 29 input / 556 output tokens | plumbing check: proxy URL layout, adaptive thinking and judge reply all work; answer and verdict checked by hand |

## 5. Outcome and lessons

- **Finals** (D12): stacked-cutlery seed, official Models failed 3/3 (attempts 2/3, 2/3, 3/3, 2/3); v2,
  official Models failed 2/3 (2/3 in each of the 4 attempts; GPT-6.2 Sol answered 3 every time).
- **Status:** submissions closed 2026-12-15; judging has started; selected tasks are announced in early
  2027 (FORUM.md).
- **Gaps:** no human check is recorded (D6 not met); both finals test one skill (D5 not met); the stacked
  forks are offset by about 0.7 mm (owner), so a judge may find the second fork hard to see.
- **What failed the models:** hidden objects in real photos. Near-exact stacking failed most (5/18
  correct); two stacks side by side (hidden-cutlery v3, 2/6) and a heap (fork-heap, 4/6) failed some
  models. Spoons that stay partly visible did not (nested-spoons, 24/24).
- **What did not:** scripted drawings (141/144 correct over 6 families) and text (29/29 graded over 5
  families, probe included).
- **Results vary between runs.** Two draws can mislead: hidden-cutlery v3 had Sonnet 0/2 in our screen but
  right in the sandbox; stacked-cutlery seed had Hydrogen 0/2 in our screen but right in the sandbox.
- **Sandbox checks:** read every response. A run without the image attached produced fake failures
  ("no image", a guessed number). Select is disabled while the official run is in progress, which takes
  10-20 minutes.
- **Start photos earlier.** The photos were taken and screened on the last day, which left no time for a human check
  or a second skill.
- **Deadlines are UTC;** local time is CET. Check with `date -u`.

## 6. Open questions

- Does the local proxy key share the sandbox's daily quota? Unknown. The sandbox shows its own quota
  (USD 10 per day) in the submit form.
- Does `reasoning="high"` in `kaggle_benchmarks` reach the models? Unknown; the sandbox's effort is
  unknown too.
- The official run gives each model 4 attempts (sandbox, 2026-12-15); our screens used 2 draws.
- Final 2's description in the sandbox lost its first letter ("y own photo of four..."). Unknown whether it
  was corrected before submission.

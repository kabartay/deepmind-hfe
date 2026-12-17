# Forum notes

Benchmark forum `deepmind/hfe`, newest first. Read with `kaggle benchmarks topics list deepmind/hfe --sort-by
recent` and `kaggle benchmarks topics show deepmind/hfe <id>` (`--format json` gives full comment text);
copies in `refs/forum/` (not committed), or pasted by the owner. Organiser statements are binding;
participants' posts are claims. Quote only what is needed.

## Organisers

| Date | Thread | What it settles | Where we use it |
|---|---|---|---|
| read 2026-12-17 | **Thank You & Results Announcement Timeline** (pasted by the owner; post date and thread id not recorded) | Submissions are closed and judging has started. "Selected tasks will be announced in early 2027 and eligible for Swag." | README.md status |
| 2026-12-04 | **Award Clarification** (764953, Ashley Oldacre) | "swag (up to $50k in total) for all authors of winning submissions AND will cite them by name in an upcoming Google Blog Post. Winning submissions may also be included in a future HFE dataset on Kaggle." | COMPETITION.md prize row |
| 2026-12-04 | **Silent change to HFE landing page** (764798), staff reply | The landing page moved from "cited on the upcoming research paper" to "contributor acknowledgment on Kaggle"; staff point to the award post above | Prize expectations: no paper credit |
| ~2026-12-02 | **Target publication venue** (762818), Beat Weichsler for the HFE team | "we plan to acknowledge contributors whose tasks are selected for a future version of HFE. We currently have no plans for a new publication ... the existing technical paper remains the main reference." Format of acknowledgement not finalised | Same |
| 2026-11-30 | **Final selection limit** (763387), Yuting | "The judges will review your two selected final tasks"; Rules B.2 corrected to two | COMPETITION.md; SUBMISSION.md |
| 2026-11-30 | **Does submitting more 3/3 tasks affect the reward?** (762531), Yuting | "The judge will only review your two selected final tasks." A 3/3 score "is not the sole criterion": also relatability, reproducibility, uniqueness. "Curate and submit the two tasks that best satisfy this complete set of criteria." | DESIGN D5 (selection) |
| 2026-11-25 | **Interpreting the submission score** (761747), Yuting | Each submission runs on Gemini Hydrogen, Claude Sonnet 5.5, GPT-6.2 Sol. 3/3 = all failed (hard, or broken: missing image, ambiguity, wrong reference). 1-2/3 = close. 0/3 = too easy. "Click into each row and read the model responses." "The failure count is meant to help you iterate. It's not the final selection criterion." | SUBMISSION.md step 4; DESIGN D2 |
| 2026-11-25 | **Introducing HFE** (761649), Ijemma Onwuzulike reply | Sandbox has a daily spend limit and a rate limit; the rate limit was raised | CLAUDE.md model-call rule: local screening first |
| 2026-11-24 | **Introducing HFE** (761649), Ashley Oldacre | Format and links. "Please don't post your exact candidate prompts, images, or answers publicly." Background: 544 prompts, 18 models; top 5 reach 96-98% pass@1 but 85.6% average family pass^4; visual perception drives 74% of errors | CLAUDE.md confidentiality; IDEAS.md (images first) |
| 2026-11-24 | **How to get started + Discord** (761622) | Submission open through 2026-12-15. Discord and the forum are public: discuss failure patterns and general ideas only. Staff do not monitor Discord | CLAUDE.md |

## Participants (claims, not rulings)

| Date | Thread | Claim | Our reading |
|---|---|---|---|
| 2026-12-06 | **Final selection criteria: programmatic diagrams, 3/3 vs 2/3** (765448, M. Mudassar; no answer yet) | Draws visual tasks with Python so the answer key is exact and free of AI-image artefacts; asks whether reviewers favour them, whether the 2 finals should differ in category, and why 3/3 tasks get rejected | Supports D7 (own photos or scripted drawings). Category question open; our default is two different skills (D5). Watch for an answer |
| 2026-12-03 | **Is trying to trick the LLM a good test?** (764448) | Questions trick-style tasks | Matches the organisers' "riddles and gotchas" rejection |
| 2026-12-01 | **The LLM judge is very weak?** (763783; no answer) | The judge sometimes fails basic conditions, so the game becomes "fool the judge" | A 3/3 may be a judge error: read every response and check the judge was right before counting a failure (SUBMISSION.md step 4) |
| 2026-12-01 | **BadRequestError from Claude Sonnet** (763862); 2026-11-29 **OneShotOutputTruncatedError (Sonnet 5.5)** (762843) | Sandbox errors counted as failures | An error is not a failure: rerun or drop. Our screen counts errors separately |
| 2026-11-30 | **Task type uniqueness in selections** (763467; no answer) | Asks whether two tasks probing the same failure type are worth it | Our default: two different skills (D5) |

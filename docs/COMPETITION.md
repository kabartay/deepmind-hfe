# Competition

Source: Kaggle pages of `hfe-competition` (Overview, Evaluation, Examples, What gets rejected, Tips for the
answer field, Prizes, Rules), read through the API on 2026-12-06; copies in `refs/competition/` (not
committed). Forum rulings: [FORUM.md](FORUM.md).

## Facts

| Item | Value | Source |
|---|---|---|
| Title | Humanity's First Exam Tasks | Rules B |
| Sponsor | Google LLC (Google DeepMind); hosted by Kaggle | Rules B |
| Format | Crowdsourcing hackathon: participants write tasks; no code or prediction file | Overview |
| Where | "Submit a task" on https://www.kaggle.com/benchmarks/deepmind/hfe (interactive sandbox) | announcement 761649 |
| Sandbox models | Gemini 4 Hydrogen, Claude Sonnet 5.5, GPT-6.2 Sol; result shown as "models failed k/3" | announcement 761649; reply in 761747 |
| Deadline | 2026-12-15 23:59 (Kaggle lists 23:59:00; read as UTC) | `kaggle competitions list` |
| Entrants | 413 teams on 2026-12-06 | `kaggle competitions list` |
| Team size | 1 | Rules B.1 |
| Selections | 2 final tasks per participant ("Each team may submit two (2) submission only", corrected from one) | Rules B.2; reply in 763387 |
| Judging | Human review of the 2 selected tasks on the four criteria below; no leaderboard | Evaluation; Rules C.7 |
| Prize | USD 50,000 in swag in total for authors of winning submissions; named credit in a Google blog post; winning tasks may enter a future HFE dataset | Prizes; post 764953 |
| Licence of winning work | Apache 2.0 for code, CC BY 4.0 for documentation | Rules B.5 |
| Data | Competition data CC-BY-4.0, but use is limited to the competition and Kaggle forums; no redistribution | Rules B.4 |
| Originality | Submission must be own original work, infringing nothing | Rules C.14 |

**Account status:** joined 2026-12-06; 2 tasks submitted and selected as finals 2026-12-15. Submissions are
closed, judging has started, and selected tasks are announced in early 2027 ([FORUM.md](FORUM.md)).

## The four criteria (every submission must meet all four)

| # | Criterion | Meaning | Check |
|---|---|---|---|
| 1 | Relatability | A child or non-technical adult answers easily with pen and paper, in about 1-2 minutes | Would at least 3 of 4 random adults get it right without tools? No specialist knowledge, trivia, competition maths or niche wordplay |
| 2 | Fundamental logic | The model's mistake shows a basic reasoning or perception failure, not a riddle that also fools people | One basic skill, one clearly correct answer checkable at a glance |
| 3 | Reproducibility | The failure survives re-runs and rewording | Re-run; change names, objects, numbers, the image; the model still fails |
| 4 | Uniqueness | Not a viral post, existing benchmark or near-duplicate of other submissions | Scored after the deadline against all selections; near-duplicates down-weighted |

## What gets rejected (organisers' list)

Needs tools or heavy bookkeeping; niche wordplay or knowledge; riddles and gotchas; ambiguous or wrong
answer key; image problems (AI-generated images with misspellings, warped details, hard-to-see objects);
anything that triggers a refusal (weapons, drugs, medical advice); copied or famous prompts; off-limits
topics (recent events, questions about the model itself, safety or jailbreak prompts, opinions, trivia,
false claims about private individuals).

## Answer field

- Exact value for one short answer, with the format stated in the prompt ("answer with the number only",
  "separated by semicolons").
- Rubric when several phrasings are right: say what must be in the answer and what counts as wrong.
- At most one image per task, legible at normal size, answer determinable from the image alone.

## Organisers' examples (lessons only; never reuse)

- False premise with an image (jars of buttons, boxes of keys, bowls of oranges): models accept the
  premise. The failure holds across rewordings, which is the reproducibility the organisers want.
- Perception plus indexing (letter colours in a neon sign): exact format, nothing to interpret.
- Planned-but-not-done actions (light bulbs): classic text traps "are getting solved"; "the strongest
  submissions tend to use images, or a genuinely fresh twist on an everyday situation".

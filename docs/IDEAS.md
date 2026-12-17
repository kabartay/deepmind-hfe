# Idea backlog

Directions for candidate families, grouped by the failure mode they target. Each idea names the skill,
why models plausibly fail, and how the 4 variants change surface details. Status moves to a candidate
id once drafted. Private: never post these publicly (CLAUDE.md).

Sources of the failure modes: the organisers' examples and rejection list (COMPETITION.md), the
announcement (visual perception drives 74% of errors) and the public split's category mix (DATA.md). No
idea copies a public-split prompt or an organiser example.

## What worked (2026-12-15)

- **Worked:** A1 with real photos where one object hides another; the closer the stacking, the more models
  failed. Both finals come from here.
- **Solved:** every drawn family (A1, A2, C3, B1) and every text family (including B2, C1, C2).
- **If we do this again:** start from real photos with occlusion, add a second skill, and get the human
  check done before the last day.
- **Untried:** A3, A4, A5, D1, D2, and the photo variant of C1.

## Ranking rule

Score each idea 1-3 on: **human ease** (a child gets it in under a minute), **answer key certainty**
(exact, checkable at a glance), **expected model failure** (all three, including GPT-6.2 Sol), **variant
room** (4 clean variants that keep the hard element), and **shock value** (the failure looks absurd, the
organisers' third seed criterion). The tech paper (PAPER.md, D9) puts vision tasks on position, direction,
path and counting with occlusion first: 54% of all wrong answers, and reasoning effort barely helps. Draft the top ones first. Drop any idea
whose local screen is solved by Claude Sonnet 5 on most draws.

## A. Perception that language priors override (images)

| # | Skill | Why models may fail | Variants | Status |
|---|---|---|---|---|
| A1 | Count objects that touch or overlap in a real photo (own photo, everyday items) | counting dense or overlapping items is a known weakness; priors pull toward typical counts | change object type, count (6-12), arrangement, lighting | drawn `cup-rings`, `cup-rings-dense` solved; photos: `nested-spoons` solved, `hidden-cutlery` and `fork-heap` partly failed, `stacked-cutlery` failed: **finals** |
| A2 | Read which item an arrow, finger or pointer actually indicates when the arrow is slightly off the obvious target | models snap to the salient object | move the arrow, swap objects, change pointer type | drawn `arrow-house` solved, dropped |
| A3 | Colour of a small marked element in a scene where the expected colour differs (e.g. an object painted an unusual colour) | priors about typical colours | change object, colour, position | idea |
| A4 | Compare lengths or sizes in a drawing where perspective cues mislead little for humans but a lot for models | drawn exactly by script, so the key is certain | change shapes, ratios, positions | idea |
| A5 | Read a value from an everyday gauge (kitchen scale, analogue clock with unusual hands, thermometer) | dial reading is fragile; models guess round values | change value, dial design | idea |

## B. Premise checks with an image (negative fact verification)

| # | Skill | Why models may fail | Variants | Status |
|---|---|---|---|---|
| B1 | Question presupposes an item or count that is not in the image; correct answer is "none" | models answer the question as asked (organisers' best-performing pattern; must not copy their jars/keys/oranges) | change scene type, the false attribute (count, colour, position), phrasing | drawn `kite-post` (string tied to a post) solved, dropped |
| B2 | Question asks "which X is Y" where two X are Y (answer: both) | models pick one | change X, Y, which ones qualify | text `two-answers` solved (seed), dropped |

## C. Spatial and positional state (text or drawn image)

| # | Skill | Why models may fail | Variants | Status |
|---|---|---|---|---|
| C1 | Left/right from the viewer versus from a person facing the viewer in a photo | perspective swaps | change person, pose, object held | text `facing-sides` solved (seed), dropped; photo variant open |
| C2 | Track one object through a short sequence of everyday moves where one move is described but not done (conditional, planned, cancelled) | models execute every step (the organisers note the light-bulb version is now often solved, so the twist must be fresh) | change objects, which step is void, wording of the void step | text `void-step` solved (seed, Hydrogen only graded), dropped |
| C3 | Path on a small drawn map or maze: which exit a line reaches | line tracing through crossings | change maze, crossings, labels | drawn `kite-strings`, `kite-braid` (up to 18 crossings) solved, dropped |

## D. Simple bookkeeping that stays human-easy

| # | Skill | Why models may fail | Variants | Status |
|---|---|---|---|---|
| D1 | Count letters or words with a property in a short everyday sentence where tokenisation hides it (not the viral "strawberry" form) | tokenisation; must avoid the famous case | change sentence, property, target letter | idea |
| D2 | Constraint check on a short list (seating, schedule) with one hidden conflict | models assert consistency | change names, the conflict | idea |

## Rejected directions

| Direction | Why |
|---|---|
| Analogies, probability, calendar or date arithmetic | no family in these subcategories survived the organisers' filtering (PAPER.md) |
| Plain text procedures (string edits, sorting, sequences) | fixed by reasoning effort (+21 to +30 pp from low to high), so the sandbox models at high effort solve them |
| Riddles, wordplay, trick phrasing | fool people too (Fundamental logic) |
| Calendar arithmetic over months, multi-step maths | needs tools (Relatability) |
| AI-generated images | named rejection reason (D7) |
| Anything about the model itself, news, medicine, weapons, drugs | off-limits or refusal |

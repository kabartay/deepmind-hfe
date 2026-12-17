# The HFE tech paper: what it tells us about writing tasks

Kelly et al., "Humanity's First Exam: Measuring the Reliability Floor of LLMs", Google DeepMind,
2026-11-24 (https://storage.googleapis.com/deepmind-media/papers/hfe_tech_paper.pdf; local copy
`refs/paper/`, not committed). All numbers below are quoted from it, with section or table.

## How the organisers built and filtered tasks (our checklist)

| Stage | Their rule | Section | What we do |
|---|---|---|---|
| Taxonomy | 23 single-skill sub-abilities from 500 viral or reported failures; 3 had no surviving families (analogical reasoning, inductive and probabilistic reasoning, temporal arithmetic) | 2.1, Table 1 | Avoid those three: they did not survive the organisers' own filtering |
| Seed | One isolated skill; at least one error in 4 rollouts on at least one calibration model; passes **Simplicity, Relatability, Shock Value** ("a frontier model failure appears logically absurd") | 2.2 | Add "shock value" to the idea ranking (IDEAS.md) |
| Variants | Surface edits only (rename, reorder, change layout or attributes); same skill, same difficulty; answer may change; each variant must also cause a failure | 2.3 | Our families: seed + 3 variants, each screened |
| Human baseline | 4 raters who never saw the task, pen and paper or plain scratchpad, no tools, timed; an independent reviewer grades them | 2.4 | DESIGN D6 follows this exactly |
| Filter 1 | Seed solved by at least 3 of 4 raters: 251 of 315 families survive | 2.5, Table 2 | Same bar |
| Filter 2 (QA audit) | Whole family removed for ambiguity, autorater issues, unfaithful variants or wrong ground truth: **115 of 251 families removed (46%)** | 2.5, Table 2 | The biggest risk is ambiguity, not model success. Every candidate gets an ambiguity review by someone who did not write it |

Median human solve time on retained seeds: 1.0 minute (2.4). Single-rater accuracy on retained seeds
90.8%.

## Where models fail (what to target)

- **Visual perception causes 73% of wrong answers** (4.6, Figure 9A). The largest causes are
  "position, direction or path in an image" (31%) and "counting objects in an image" (23%), followed by
  answering the familiar version of a question (8%), reading text or values in an image (7%) and colour
  (7%).
- **Occlusion** (objects partly hidden, overlapping or drawn over) is involved in 16% of failed pairs
  (4.6).
- **Near misses**: 40% of failed pairs are off by one or one element (4.6). A count answer is cheap to
  verify and a near miss still fails.
- **Familiar-version bias**: models solve the well-known puzzle or accept a false premise instead of
  reading the changed detail (8%, 4.6).
- **Thinking barely helps vision.** Mean gain from high over low effort across 18 models: Object Counting
  +1.9 pp, Arrows/pointers +2.0 pp, Colour +4.9 pp, Text & Symbol +5.7 pp, against +26 to +30 pp on
  Logical Deduction, Constraint Satisfaction, Algorithmic Execution and Sequence Manipulation (Table A3).
  Text tasks are fixed by more reasoning; vision tasks are not.
- **Humans and models disagree on what is hard** (Spearman rho = -0.64 across subcategories, 4.5).
  Humans are most accurate on Vision seeds (84%) and least on Math & Algorithmic (76%). Object counting and
  reading text in images are among the easiest for humans and hardest for models.
- **Failures concentrate on one prompt** of a family, often the same prompt across providers (4.4). A
  family needs all four prompts to fail, which is harder than one: variants must keep the hard element.

## The three sandbox models (Table 4, Table 5; highest effort)

| Model | Effort | pass@1 | family pass^4 | Math & Alg. | Reas. & Lang. | Spatial & Pos. | Vision |
|---|---|---|---|---|---|---|---|
| GPT-6.2 Sol | xhigh | 97.3% | 86.9% | 96.0% | 83.7% | 85.6% | 81.7% |
| Gemini 4 Hydrogen | xhigh | 92.5% | 68.9% | 93.3% | 83.7% | 62.4% | **47.9%** |
| Claude Sonnet 5.5 | max | 91.7% | 67.6% | 85.3% | 78.1% | 56.8% | 55.7% |

- GPT-6.2 Sol is the model to beat in every category; its weakest are Vision (81.7%) and Reasoning &
  Language (83.7%). Its multimodal drop is among the smaller ones (4.2).
- Hydrogen's multimodal drop is one of the largest (45.5 pp, 4.2); it is weak on Vision and Spatial.
- Sonnet 5.5 is the most effort-sensitive (35.3% at low vs 67.6% at max, Table A2) and the only one of the
  three that refuses (0.28% of rollouts, Table 6). If the sandbox runs it at a lower effort, text tasks
  fail it more easily; we do not know the sandbox's effort setting.
- GPT-6.2 Sol at low effort drops to 68.7% (Table A2), but on Vision it barely changes (84.3% low vs
  81.7% xhigh): vision failures do not depend on effort.

## Consequences for our entry (adopted as DESIGN D9)

1. Target **vision tasks on position, direction, path or counting with occlusion**: the largest failure
   share, the smallest benefit from thinking, and the highest human accuracy.
2. The answer should be checkable at a glance (a count, a label, a colour), so ambiguity cannot be
   argued; this is what removed 46% of the organisers' own families.
3. Variants must keep the hard element (the occlusion, the crossing path, the off-centre pointer);
   changing it to an easy case makes a variant that every model solves.
4. Text ideas only if they exploit the familiar-version bias in a fresh way; plain procedures are fixed
   by reasoning effort.
5. The organisers' images are mostly Gemini-generated (6.2), but their rejection list names
   AI-generated artefacts. Ours stay photos or scripted drawings (D7) so that no artefact can explain a
   failure.

## How our result matches the paper (2026-12-15)

- **Counting with occlusion was the only thing that worked**, as section 4.6 predicts: counting is 23%
  of wrong answers and occlusion is involved in 16% of failed pairs. Our finals are photos of forks
  stacked almost exactly on top of each other (DESIGN D12).
- **Text and clean drawings were solved.** This fits Table A3: reasoning effort fixes text tasks,
  and clean drawings leave nothing hidden.
- **Errors were near misses** (4.6): the models answered 3 for 4 forks, and 1 or 3
  for 2 forks.
- **Gap against the paper's method:** the organisers ran 4 human raters per seed (2.4). We recorded none, so
  Relatability rests on the photos alone.
- **Evaluation:** the paper samples 6 rollouts per prompt (3.3). The competition's official run gives
  each model 4 attempts.

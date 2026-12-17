# Benchmark facts

Sources: the public split `deepmind/hfe-public` (CC-BY-4.0, downloaded 2026-12-06 to `data/hfe-public/`,
not committed), its README, `agent/agent.py` and `tasks/*/tests/grade.py`; the leaderboard
(`kaggle benchmarks leaderboard deepmind/hfe -s`, 2026-12-06). Statistics below are MEASURED on that copy.

## Benchmark

- 544 prompts in 136 four-prompt families (1 seed + 3 controlled variants) across 20 subcategories. The
  public split holds 112 prompts (28 families: 48 text-only, 64 multimodal); 432 prompts (108 families)
  are a private holdout used for the leaderboard.
- Our tasks are judged by humans on the four criteria (COMPETITION.md), not by this metric, but the
  metric explains what the organisers value: consistency across variants.

## Evaluation protocol (official)

| Step | Setting |
|---|---|
| Draws | n = 6 independent single-turn completions per prompt |
| Sampling | temperature 1.0 (GenAI); reasoning effort `high` by default (`KAGGLE_AGENT_LLM_REASONING_EFFORT`) |
| Images | sent as-is; for Anthropic, re-encoded to JPEG when over 3.6 MB, over 8,000 px or not RGB |
| Judge | `gemini-3.1-pro-preview`, temperature 0, seed 0, fixed "equivalence" prompt; Yes/No from the first paragraph; empty answers score 0; missing target becomes "Unanswerable" |
| Per prompt | pass@1 = c/6; reliability@4 = C(c, 4)/C(6, 4) (0 when c < 4) |
| Headline | family pass^4 = product of reliability@4 over the family's 4 prompts, averaged over families |

So a model needs at least 4 of 6 correct draws on **every** variant to score anything on a family. One
shaky variant zeroes the family.

## Public split, MEASURED

| Macro category | Subcategory | Text | Image |
|---|---|---|---|
| Math & Algorithmic | Algorithmic and Symbolic Execution | 8 | |
| | Constraint Satisfaction | 8 | |
| | General Arithmetic and Calculation | 4 | |
| | Mathematical and Quantitative Reasoning | | 4 |
| | Sequence Manipulation | 4 | |
| | Sorting and Ordering | | 4 |
| Reasoning & Language | Causal and Counterfactual Reasoning | | 4 |
| | Commonsense and Physical Reasoning | 4 | 4 |
| | Generalization and Pattern Recognition | | 4 |
| | Logical Deduction | 4 | |
| | Negative Fact Verification | | 4 |
| | Pragmatic Reasoning | 4 | |
| Spatial & Positional | Positional Tracking | 4 | |
| | Spatial Reasoning | 4 | 8 |
| | Spatial and Topological Reasoning | 4 | |
| Vision | Arrows, pointers, or indicators | | 8 |
| | Color Identification (Vision) | | 8 |
| | Graph & Chart Understanding | | 4 |
| | Object Counting (Vision) | | 8 |
| | Text & Symbol Recognition (Vision) | | 4 |

- Prompt length: text-only median 47 words (13-113); image prompts median 19 words (5-193).
- Answers: median 6 words; 35 of 112 run past 12 words (rubric-style).
- Images: 65 files, median longest side 1,408 px. **No family reuses one image across its four prompts**:
  each image variant has its own image, so an image candidate needs 4 images.

## Leaderboard (family pass^4, 2026-12-06)

| Model | pass^4 | | Model | pass^4 |
|---|---|---|---|---|
| GPT-6.2 Astra | 0.907 | | Gemini 4 Hydrogen | 0.705 |
| GPT-6.2 Sol | 0.875 | | Claude Opus 5.5 | 0.700 |
| Gemini 4 Neon | 0.856 | | Claude Sonnet 5.5 | 0.656 |
| GPT-6 Astra | 0.840 | | GPT-5.6 Sol | 0.565 |
| GPT-6.1 Sol | 0.817 | | Gemini 3.8 Flash | 0.561 |
| Gemini 4 Carbon | 0.792 | | Claude Haiku 5.5 | 0.425 |
| GPT-6.1 Terra | 0.781 | | Gemini 3 Flash Preview | 0.334 |
| Gemini 4 Argon | 0.766 | | Gemini 3.1 Flash-Lite Preview | 0.185 |

Of the sandbox's three models, GPT-6.2 Sol (0.875) is the hardest to fail, then Hydrogen (0.705), then
Sonnet 5.5 (0.656). A 3/3 task must beat GPT-6.2 Sol.

Rechecked 2026-12-16 (page dated 2026-11-24): unchanged. The page lists effort per model: GPT-6.2 Sol
xhigh, Hydrogen high (the paper uses xhigh), Sonnet 5.5 max.

The tech paper's Table 4 (PAPER.md) gives family pass^4 at highest effort: GPT-6.2 Sol 86.9%, Hydrogen
68.9%, Sonnet 5.5 67.6%; the live leaderboard above differs slightly. The Overview's figures differ from the leaderboard ("15 models ... top model solving just 83.4% of task
families consistently"; the announcement says 18 models, top-5 average 85.6%). The leaderboard has been
updated since; we quote each figure with its source.

## Licences and citation

- Benchmark (https://www.kaggle.com/benchmarks/deepmind/hfe): Apache 2.0.
- Public split (deepmind/hfe-public): CC-BY-4.0. It is the source of the judge prompt and request
  code we adapted (NOTICE).
- Cite as: Google DeepMind. Humanity's First Exam: Measuring the Reliability Floor of LLMs.
  https://www.kaggle.com/benchmarks/deepmind/hfe, 2026.

## Official evaluation (benchmark page, read 2026-12-16)

Details not covered above or in PAPER.md:

- **Container:** Harbor, 2 CPUs, 8 GB RAM, no GPU, network only to the Kaggle Model Proxy. Up to
  3,600 s per 6-draw task, 1,200 s per API call, 900 s for grading.
- **Sampling:** 6 draws per prompt at temperature 1.0, up to 128,000 output tokens per draw (65,536 on
  Gemini 3.x). Effort: max on Claude 5.5 and GPT-5.6 Sol, xhigh on GPT-6.x, high on all Gemini models.
- **Scoring one prompt (pass^4 from 6 draws):** 6/6 correct scores 1.0, 5/6 scores 0.333, 4/6 scores
  0.067, 3/6 or fewer scores 0. A refusal, an empty answer or a truncated answer counts as wrong, with
  no retry.
- **Images:** Gemini and OpenAI get the raw bytes; Anthropic gets a Lanczos resize only above 3.6 MB or
  8,000 px. Our `hfe26/adapters/images.py` does the same. 2 of the 316 image prompts use two images.
- **Agreement with the paper:** Spearman 0.98 across the 16 leaderboard models. Claude Opus 5.5 scores
  70.0% here against 63.0% in the paper, from fewer refusals (0.18% against 1.62%) and sampling
  variance.
- **Humans:** lowest subcategory accuracy is Logical Deduction (59.4%), across 315 candidate seeds.

## Model access from this machine (2026-12-06)

`kaggle benchmarks tasks models` lists 38 models, the sandbox three among them, for remote benchmark task
runs. The local proxy key from `kaggle benchmarks init` reaches only 8: `anthropic/claude-sonnet-5@default`,
`deepseek-ai/deepseek-r1-0528`, `google/gemini-3-flash-preview`, `google/gemini-3.1-flash-lite-preview`,
`ibm/granite-4.0-h-small`, `openai/gpt-5.4-nano-2026-03-17`, `openai/gpt-oss-120b`,
`qwen/qwen3-next-80b-a3b-instruct`. Default local model and judge: `google/gemini-3-flash-preview`. The
key expires 1 hour after `init`.

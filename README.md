<p align="center">
  <img src="docs/assets/banner.svg" alt="How many forks? Simple photos that frontier models miscount" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.12-a87a30" alt="Python 3.12">
  <img src="https://img.shields.io/badge/typed-mypy%20strict-a87a30" alt="Typed: mypy strict">
  <img src="https://img.shields.io/badge/lint-ruff-a87a30" alt="Lint: ruff">
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-Apache%202.0-a87a30" alt="Code licence: Apache 2.0"></a>
</p>

My entry to the Kaggle hackathon
[Humanity's First Exam Tasks](https://www.kaggle.com/competitions/hfe-competition) by Google DeepMind, and
the tools I used to build it.

[Humanity's First Exam](https://www.kaggle.com/benchmarks/deepmind/hfe) (HFE) asks AI models simple questions
that most adults answer in a minute or two. Participants add new questions that people get right and models
get wrong.

## Try it yourself

| How many forks are in this photo? | How many forks are on the table? | Whose balloon is the yellow one? |
|:---:|:---:|:---:|
| <img src="candidates/stacked-cutlery/seed.jpg" alt="Photo of stacked forks on a wooden table" height="280"> | <img src="candidates/stacked-cutlery/v2.jpg" alt="Photo of a pile of stacked forks on a wooden table" height="280"> | <img src="candidates/kite-braid/v2.png" alt="Drawing of six children holding balloons on tangled strings" height="280"> |

<details>
<summary><b>Answers, and what the models said</b></summary>

| Task | Answer | Gemini 4 Hydrogen | Claude Sonnet 5.5 | GPT-6.2 Sol |
|:---|:---:|:---:|:---:|:---:|
| Forks, first photo | **2** | 0 of 2 correct | 0 of 2 correct | 0 of 2 correct |
| Forks, second photo | **4** | 1 of 2 correct | 0 of 2 correct | 0 of 2 correct |
| Yellow balloon | **Owen** | 2 of 2 correct | 0 of 2 correct | 2 of 2 correct |

Our own screens, two tries per model. The two fork photos are the tasks I submitted.

</details>

## Result

| Submitted task | Models that failed, official score | Wrong answers, official run |
|:---|:---:|:---:|
| 2 stacked forks | **3 of 3** | 9 of 12 |
| 4 stacked forks | **2 of 3** | 8 of 12 |

Judging is under way. Selected tasks are announced in early 2027.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/results-dark.svg">
  <img src="docs/assets/results-light.svg" alt="Correct answers per task family: drawings 92 to 100%, text 100%, photos from 100% down to 28% for stacked cutlery" width="100%">
</picture>

- **Photos with hidden objects worked.** The closer the forks were stacked, the more often models miscounted.
- **Clean drawings and text did not.** Models solved 141 of 144 drawing tries and all 29 text tries.
- **Known gaps:** no check with human volunteers is recorded, both submitted tasks test the same skill, and
  each screen used only a few tries per model.

Full record, failures included: [docs/DESIGN.md](docs/DESIGN.md).

## How a task gets made

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#f7efe0", "primaryBorderColor": "#a87a30", "primaryTextColor": "#1f1a14", "lineColor": "#8b96a3", "edgeLabelBackground": "#f7efe0", "tertiaryTextColor": "#1f1a14"}}}%%
flowchart LR
    A["Idea<br/>one weak spot"] --> B["Task family<br/>photos, drawings or text"]
    B --> C["Lint<br/>contest rules"]
    C --> D{"Screen on<br/>3 models"}
    D -- "mostly solved" --> X["Dropped<br/>12 families"]
    D -- "some fail" --> E["Kaggle sandbox<br/>2 families"]
    D -. "backup" .-> H["Not submitted<br/>1 family"]
    E --> F(["2 final tasks<br/>1 family"])
    F ~~~ Z["&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"]

    classDef final fill:#cf9d45,stroke:#7d5a24,color:#1f1a14
    classDef drop fill:#8b96a3,stroke:#665f55,color:#1f1a14
    class F final
    class X,H drop
    style Z fill:none,stroke:none
```

1. **Idea:** start from a known weak spot ([docs/IDEAS.md](docs/IDEAS.md)) and write up to four versions.
2. **Lint:** check the task against the organisers' criteria and rejection list.
3. **Screen:** ask the three contest models several times, and let the official judge model grade the answers.
   If they solve almost all of it, drop it.
4. **Sandbox:** submit on Kaggle and read every answer, to make sure a failure is real.

## Quick start

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt

.venv/bin/python -m hfe26 list                     # every task family
.venv/bin/python -m hfe26 lint                     # check them against the contest rules
.venv/bin/python -m hfe26 remote <id> --dry-run    # plan a screen and count its model calls
.venv/bin/python -m pytest -q                      # tests
```

Running a screen needs a Kaggle account and uses its model quota. All commands:
[docs/PIPELINES.md](docs/PIPELINES.md).

## Code

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#f7efe0", "primaryBorderColor": "#a87a30", "primaryTextColor": "#1f1a14", "lineColor": "#8b96a3", "edgeLabelBackground": "#f7efe0", "tertiaryTextColor": "#1f1a14"}}}%%
flowchart LR
    I["<b>interfaces</b><br/>command line, wiring"] --> A["<b>adapters</b><br/>Kaggle, model proxy, judge, files"]
    A --> P["<b>application</b><br/>screening, ports"]
    P --> D["<b>domain</b><br/>tasks, metrics, lint rules"]
    D ~~~ Z["&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"]
    style Z fill:none,stroke:none
```

Each layer imports only inward, and a test enforces it ([docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)).

| Folder | What is inside |
|:---|:---|
| [`candidates/`](candidates/) | all 15 task families, with images, answers and results |
| [`hfe26/`](hfe26/) | lint, screening and reports |
| [`scripts/`](scripts/) | drawing generators, photo import, README images |
| [`docs/`](docs/) | [decisions and results](docs/DESIGN.md), [ideas](docs/IDEAS.md), [contest rules](docs/COMPETITION.md), [benchmark facts](docs/DATA.md), [paper notes](docs/PAPER.md) |

## Please do not train on these tasks

The repository was private during the competition and became public on 2026-12-17, after submissions closed. It
holds every task with its answer. Please keep it out of training data, so the tasks stay useful as a test.

## Credits

The judge prompt and request formats come from the HFE public dataset (Google DeepMind, CC-BY-4.0); see
[NOTICE](NOTICE). This is a personal project, not affiliated with Google DeepMind or Kaggle. The logo is
an original drawing, not an official HFE or Google mark.

<p align="center"><img src="docs/assets/logo.svg" alt="hfe26 logo: a fork with a second fork hidden beneath it" width="72"></p>

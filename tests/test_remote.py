import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

from hfe26.adapters.kaggle_runs import KaggleTaskBackend, parse_run, read_runs
from hfe26.adapters.kaggle_task import render_task, task_slug
from hfe26.application.ports import ConfigError
from hfe26.application.screen import BatchScreenService, make_plan
from hfe26.domain.candidate import Answer, AnswerKind, Prompt
from hfe26.domain.report import Outcome
from tests.test_application import MemorySink
from tests.test_domain import family

FIXTURES = Path(__file__).parent / "fixtures"


def run_file(
    model: str, rows: list[dict[str, Any]], state: str = "BENCHMARK_TASK_RUN_STATE_COMPLETED"
) -> dict[str, Any]:
    return {"modelVersion": {"slug": model}, "state": state, "results": [{"dictResult": {"draws": rows}}]}


ROWS = [
    {
        "prompt": "p0",
        "index": 0,
        "outcome": "correct",
        "response": "3",
        "detail": "judge: Yes",
        "input_tokens": 5,
        "output_tokens": 7,
    },
    {"prompt": "p0", "index": 1, "outcome": "error", "response": "", "detail": "boom"},
]


class TestRender:
    def test_slug(self) -> None:
        assert task_slug("_Local check") == "hfe26-local-check"

    def test_source_compiles_and_embeds_image(self) -> None:
        image_prompt = Prompt(
            "seed", "Count. Answer with the number only.", Answer(AnswerKind.EXACT, "3"), FIXTURES / "tiny.png"
        )
        slug, src = render_task(family(prompts=(image_prompt,)), (image_prompt,), 6)
        compile(src, slug, "exec")
        assert "DRAWS = 6" in src and "EFFORT = 'high'" in src
        assert "google/gemini-3.1-pro-preview" in src
        assert '"image_format": "png"' in src
        assert "screen.run(kbench.llm)" in src

    def test_default_effort_and_bad_values(self) -> None:
        c = family()
        _, src = render_task(c, c.prompts, 1, effort=None)
        assert "EFFORT = None" in src
        with pytest.raises(ValueError):
            render_task(c, c.prompts, 1, effort="xhigh")
        with pytest.raises(ValueError):
            render_task(c, c.prompts, 0)


class TestParse:
    def test_rows_become_draws(self) -> None:
        draws = parse_run(run_file("openai/gpt-x", ROWS))
        assert [d.outcome for d in draws] == [Outcome.CORRECT, Outcome.ERROR]
        assert (draws[0].model, draws[0].input_tokens, draws[0].output_tokens) == ("openai/gpt-x", 5, 7)

    def test_errored_run(self) -> None:
        with pytest.raises(ConfigError, match="ended"):
            parse_run(run_file("m", ROWS, state="BENCHMARK_TASK_RUN_STATE_ERRORED"))

    def test_missing_result(self) -> None:
        with pytest.raises(ConfigError):
            parse_run({"modelVersion": {"slug": "m"}, "state": "COMPLETED", "results": []})

    def test_newest_version_and_run(self, tmp_path: Path) -> None:
        def put(version: str, model: str, run_id: str, rows: list[dict[str, Any]]) -> None:
            folder = tmp_path / version / model / run_id
            folder.mkdir(parents=True)
            (folder / "t-run_id_x.run.json").write_text(json.dumps(run_file(model, rows)))

        put("1", "m", "10", ROWS)
        put("2", "m", "11", ROWS[:1])
        put("2", "m", "12", ROWS)
        assert len(read_runs(tmp_path, ["m"])) == 2  # version 2, run 12
        with pytest.raises(ConfigError):
            read_runs(tmp_path, ["other"])


class FakeCli:
    def __init__(self, download_root: Path) -> None:
        self.calls: list[list[str]] = []
        self.download_root = download_root

    def __call__(self, args: Sequence[str]) -> str:
        self.calls.append(list(args))
        if args[2] == "download":
            slug = args[3]
            folder = Path(args[5]) / slug / "1" / "gpt-x" / "7"
            folder.mkdir(parents=True)
            (folder / "r.run.json").write_text(json.dumps(run_file("openai/gpt-x", ROWS)))
        return ""


def test_backend_pushes_runs_downloads(tmp_path: Path) -> None:
    cli = FakeCli(tmp_path)
    c = family(id="cups")
    draws = KaggleTaskBackend(tmp_path, runner=cli).screen(c, c.prompts[:1], ["gpt-x"], 2, "high")
    assert [call[2] for call in cli.calls] == ["push", "run", "download"]
    assert cli.calls[1][3:6] == ["hfe26-cups", "-m", "gpt-x"]
    assert (tmp_path / "hfe26-cups.py").is_file()
    assert len(draws) == 2


def test_batch_service_records_every_draw() -> None:
    class Backend:
        def screen(self, candidate: object, prompts: object, models: object, draws: int, effort: object) -> tuple:
            return tuple(parse_run(run_file("m", ROWS)))

    sink = MemorySink()
    c = family()
    report, _ = BatchScreenService(Backend(), sink, "kaggle").run(c, make_plan(c, ["m"], 1), "high")
    assert len(sink.draws) == 2
    assert report.tally("m", "p0").correct == 1

from collections.abc import Iterable
from pathlib import Path

import pytest

from hfe26.application.ports import Completion, ModelCallError, RefusalError
from hfe26.application.screen import ScreenService
from hfe26.domain.candidate import Candidate
from hfe26.domain.report import Draw, Outcome, ScreenReport
from tests.test_domain import family


class FakeClient:
    """Model 'good' answers 3, 'bad' answers 5, 'shy' refuses, 'down' errors, 'mute' says nothing."""

    def complete(self, model: str, prompt: str, image: Path | None) -> Completion:
        if model == "shy":
            raise RefusalError("no")
        if model == "down":
            raise ModelCallError("503")
        return Completion({"good": "3", "bad": "5", "mute": ""}[model], input_tokens=1, output_tokens=2)


class FakeJudge:
    def __init__(self) -> None:
        self.calls = 0

    def equivalent(self, prompt: str, response: str, target: str) -> bool:
        self.calls += 1
        return response == target


class MemorySink:
    def __init__(self) -> None:
        self.draws: list[Draw] = []

    def start(self, candidate: Candidate, backend: str, models: Iterable[str], draws: int) -> str:
        return "run"

    def record(self, draw: Draw) -> None:
        self.draws.append(draw)

    def finish(self, report: ScreenReport) -> Path:
        return Path("runs/run")


def test_plan_counts_calls() -> None:
    service = ScreenService(FakeClient(), FakeJudge(), MemorySink(), "fake")
    plan = service.plan(family(), ["good", "bad"], 6, 2, frozenset({"p0", "p1"}))
    assert plan.calls == 24


def test_plan_rejects_nonsense() -> None:
    service = ScreenService(FakeClient(), FakeJudge(), MemorySink(), "fake")
    with pytest.raises(ValueError):
        service.plan(family(), [], 6, 1)


def test_run_outcomes() -> None:
    judge, sink = FakeJudge(), MemorySink()
    service = ScreenService(FakeClient(), judge, sink, "fake")
    models = ["good", "bad", "shy", "down", "mute"]
    report, _ = service.run(family(n=1), service.plan(family(n=1), models, 2, 3))
    outcomes = {d.model: d.outcome for d in report.draws}
    assert outcomes == {
        "good": Outcome.CORRECT,
        "bad": Outcome.WRONG,
        "shy": Outcome.REFUSED,
        "down": Outcome.ERROR,
        "mute": Outcome.WRONG,
    }
    assert judge.calls == 4  # good and bad only; refusals, errors and empty answers skip the judge
    assert len(sink.draws) == 10
    assert report.verdict() == "p0 3/5"  # bad, shy, mute fail; down has nothing graded

# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Screen a candidate family: sample every (model, prompt) n times, judge each draw, tally.

This mirrors the official protocol (n independent single-turn draws, an LLM equivalence judge) so a
family that fails here is likely to fail in the Kaggle sandbox, without spending sandbox quota on
ideas that the models already solve. The models reachable locally are not the sandbox's (docs/DESIGN.md
D4), so a local pass is a filter, never the final evidence.
"""

from __future__ import annotations

from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from hfe26.application.ports import Judge, ModelCallError, ModelClient, RefusalError, RunSink
from hfe26.domain.candidate import Candidate, Prompt
from hfe26.domain.report import Draw, Outcome, ScreenReport


@dataclass(frozen=True)
class ScreenPlan:
    """What one run will do.

    Attributes:
        models: Model slugs under test.
        prompts: Prompts of the family to screen.
        draws: Samples per (model, prompt).
        workers: Concurrent calls.
    """

    models: tuple[str, ...]
    prompts: tuple[Prompt, ...]
    draws: int
    workers: int

    @property
    def calls(self) -> int:
        """Model calls the run makes (the judge makes as many again, minus refusals and errors)."""
        return len(self.models) * len(self.prompts) * self.draws


class ScreenService:
    """Runs a plan against a model client and a judge, recording each draw as it lands."""

    def __init__(self, client: ModelClient, judge: Judge, sink: RunSink, backend: str) -> None:
        self._client = client
        self._judge = judge
        self._sink = sink
        self._backend = backend

    def plan(
        self,
        candidate: Candidate,
        models: Sequence[str],
        draws: int,
        workers: int,
        prompt_names: frozenset[str] | None = None,
    ) -> ScreenPlan:
        """Build a plan without calling anything.

        Args:
            candidate: The family.
            models: Model slugs.
            draws: Samples per cell (>= 1).
            workers: Concurrent calls (>= 1).
            prompt_names: Subset of prompts, or None for the whole family.

        Returns:
            The plan.

        Raises:
            ValueError: On an empty model list, a bad count or an unknown prompt name.
        """
        if not models or draws < 1 or workers < 1:
            raise ValueError("need at least one model, one draw and one worker")
        return ScreenPlan(tuple(models), candidate.select(prompt_names), draws, workers)

    def run(self, candidate: Candidate, plan: ScreenPlan) -> tuple[ScreenReport, Path]:
        """Execute a plan.

        Args:
            candidate: The family the plan was built from.
            plan: What to run.

        Returns:
            The report and the run directory.
        """
        self._sink.start(candidate, self._backend, plan.models, plan.draws)
        jobs = [(m, p, i) for m in plan.models for p in plan.prompts for i in range(plan.draws)]
        with ThreadPoolExecutor(max_workers=plan.workers) as pool:
            results = list(pool.map(lambda job: self._one(*job), jobs))
        report = ScreenReport(candidate.id, self._backend, tuple(results))
        return report, self._sink.finish(report)

    def _one(self, model: str, prompt: Prompt, index: int) -> Draw:
        try:
            completion = self._client.complete(model, prompt.text, prompt.image)
        except RefusalError as exc:
            draw = Draw(model, prompt.name, index, Outcome.REFUSED, detail=str(exc))
        except ModelCallError as exc:
            draw = Draw(model, prompt.name, index, Outcome.ERROR, detail=str(exc))
        else:
            draw = self._judged(
                model, prompt, index, completion.text, completion.input_tokens, completion.output_tokens
            )
        self._sink.record(draw)
        return draw

    def _judged(self, model: str, prompt: Prompt, index: int, text: str, tin: int, tout: int) -> Draw:
        if not text.strip():
            return Draw(model, prompt.name, index, Outcome.WRONG, text, "empty answer", tin, tout)
        try:
            ok = self._judge.equivalent(prompt.text, text, prompt.answer.text)
        except ModelCallError as exc:
            return Draw(model, prompt.name, index, Outcome.ERROR, text, f"judge: {exc}", tin, tout)
        return Draw(model, prompt.name, index, Outcome.CORRECT if ok else Outcome.WRONG, text, "", tin, tout)

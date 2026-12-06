# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Results of one screening run: graded draws, per-model tallies and the family verdict."""

from __future__ import annotations

import enum
from collections.abc import Iterable
from dataclasses import dataclass

from hfe26.domain.metrics import fails, family_pass_hat, reliability_at_k


class Outcome(enum.StrEnum):
    """What happened to one draw."""

    CORRECT = "correct"
    WRONG = "wrong"
    REFUSED = "refused"
    ERROR = "error"


@dataclass(frozen=True)
class Draw:
    """One model response to one prompt, after judging.

    A refusal counts as wrong in the tallies (the official grader scores an empty answer 0) but is
    reported separately, because "Triggers a refusal" is a rejection reason. Errors are excluded.
    """

    model: str
    prompt: str
    index: int
    outcome: Outcome
    response: str = ""
    detail: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass(frozen=True)
class Tally:
    """Counts for one (model, prompt) cell."""

    model: str
    prompt: str
    correct: int
    graded: int
    refused: int
    errors: int

    @property
    def pass_at_1(self) -> float:
        """Share of graded draws that were correct (0.0 when nothing was graded)."""
        return self.correct / self.graded if self.graded else 0.0

    @property
    def reliability(self) -> float:
        """reliability@4 when 6 draws were graded; otherwise the same estimator on what exists."""
        return reliability_at_k(self.correct, self.graded) if self.graded >= 4 else float("nan")

    @property
    def failed(self) -> bool:
        """Our failure rule (domain.metrics.fails)."""
        return fails(self.correct, self.graded)


@dataclass(frozen=True)
class ScreenReport:
    """Every draw of a run, with the views the docs and the CLI need."""

    candidate: str
    backend: str
    draws: tuple[Draw, ...]

    def models(self) -> list[str]:
        """Models in first-seen order."""
        return list(dict.fromkeys(d.model for d in self.draws))

    def prompts(self) -> list[str]:
        """Prompt names in first-seen order."""
        return list(dict.fromkeys(d.prompt for d in self.draws))

    def tally(self, model: str, prompt: str) -> Tally:
        """Counts for one cell.

        Args:
            model: Model slug.
            prompt: Prompt name.

        Returns:
            The cell's tally (all zeros when the cell is empty).
        """
        return _tally(model, prompt, (d for d in self.draws if d.model == model and d.prompt == prompt))

    def family_pass4(self, model: str) -> float:
        """Family pass^4 of one model over the screened prompts (NaN if any prompt has < 4 graded draws)."""
        cells = [self.tally(model, p) for p in self.prompts()]
        if any(c.graded < 4 for c in cells):
            return float("nan")
        return family_pass_hat([(c.correct, c.graded) for c in cells])

    def models_failing(self, prompt: str) -> list[str]:
        """Models that fail one prompt under our rule."""
        return [m for m in self.models() if self.tally(m, prompt).failed]

    def verdict(self) -> str:
        """One line: how many models fail each prompt, e.g. `seed 3/3, v1 2/3`."""
        n = len(self.models())
        return ", ".join(f"{p} {len(self.models_failing(p))}/{n}" for p in self.prompts())


def _tally(model: str, prompt: str, draws: Iterable[Draw]) -> Tally:
    correct = graded = refused = errors = 0
    for d in draws:
        if d.outcome is Outcome.ERROR:
            errors += 1
            continue
        graded += 1
        correct += d.outcome is Outcome.CORRECT
        refused += d.outcome is Outcome.REFUSED
    return Tally(model, prompt, correct, graded, refused, errors)

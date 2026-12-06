# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Ports: what the screening service needs from the outside world, and its error hierarchy."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from hfe26.domain.candidate import Candidate, Prompt
from hfe26.domain.report import Draw, ScreenReport


class HfeError(Exception):
    """Base of every error the application reports to the user."""


class ConfigError(HfeError):
    """Missing or invalid settings (credentials, model names, candidate files)."""


class ModelCallError(HfeError):
    """A model or judge call failed after retries; the draw is recorded as an error."""


class RefusalError(ModelCallError):
    """The provider blocked or refused the prompt (content filter, safety stop)."""


@dataclass(frozen=True)
class Completion:
    """A model's final answer text with token usage; reasoning is kept for reading failures."""

    text: str
    reasoning: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


class ModelClient(Protocol):
    """Sends one single-turn prompt (with at most one image) to a model."""

    def complete(self, model: str, prompt: str, image: Path | None) -> Completion:
        """Return one sampled answer.

        Raises:
            RefusalError: The provider refused or filtered the prompt.
            ModelCallError: The call failed after retries.
        """
        ...


class Judge(Protocol):
    """Decides semantic equivalence of a response and the answer field."""

    def equivalent(self, prompt: str, response: str, target: str) -> bool:
        """True when the response's final answer matches the target.

        Raises:
            ModelCallError: The judge call failed after retries.
        """
        ...


class BatchScreener(Protocol):
    """Screens a whole family on several models in one remote job (e.g. a Kaggle benchmark task)."""

    def screen(
        self, candidate: Candidate, prompts: tuple[Prompt, ...], models: Sequence[str], draws: int, effort: str | None
    ) -> tuple[Draw, ...]:
        """Return every judged draw.

        Raises:
            ModelCallError: The remote job failed.
            ConfigError: Its results could not be read.
        """
        ...


class CandidateRepository(Protocol):
    """Loads candidate families."""

    def ids(self) -> list[str]:
        """All candidate ids, sorted."""
        ...

    def load(self, candidate_id: str) -> Candidate:
        """Load one candidate.

        Raises:
            ConfigError: The candidate does not exist or is malformed.
        """
        ...


class RunSink(Protocol):
    """Persists a screening run as it happens."""

    def start(self, candidate: Candidate, backend: str, models: Iterable[str], draws: int) -> str:
        """Open a run and return its name."""
        ...

    def record(self, draw: Draw) -> None:
        """Append one judged draw."""
        ...

    def finish(self, report: ScreenReport) -> Path:
        """Write the summary and return the run directory."""
        ...

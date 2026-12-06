# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""A candidate HFE task: one everyday skill, written as a family of prompts.

HFE scores models on four-prompt families (one seed plus three controlled variants), and the
organisers' Reproducibility criterion asks that a failure survive rewording and changed surface
details. So a candidate is a family even though only the seed (or any two members) is submitted
on Kaggle: the variants are our evidence that the failure follows the skill, not one phrasing.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from pathlib import Path

#: The 20 capability subcategories of the public split (docs/DATA.md), as Kaggle spells them.
CATEGORIES: frozenset[str] = frozenset(
    {
        "Algorithmic and Symbolic Execution",
        "Constraint Satisfaction",
        "General Arithmetic and Calculation",
        "Mathematical and Quantitative Reasoning",
        "Sequence Manipulation",
        "Sorting and Ordering",
        "Causal and Counterfactual Reasoning",
        "Commonsense and Physical Reasoning",
        "Generalization and Pattern Recognition",
        "Logical Deduction",
        "Negative Fact Verification",
        "Pragmatic Reasoning",
        "Positional Tracking",
        "Spatial Reasoning",
        "Spatial and Topological Reasoning",
        "Arrows, pointers, or indicators",
        "Color Identification (Vision)",
        "Graph & Chart Understanding",
        "Object Counting (Vision)",
        "Text & Symbol Recognition (Vision)",
    }
)


class AnswerKind(enum.StrEnum):
    """How the judge compares a response with the answer field (Kaggle "Tips for the answer field")."""

    EXACT = "exact"
    RUBRIC = "rubric"


class Status(enum.StrEnum):
    """Where a candidate stands; only `final` ones are selected on Kaggle (at most 2)."""

    DRAFT = "draft"
    SCREENED = "screened"
    SUBMITTED = "submitted"
    FINAL = "final"
    DROPPED = "dropped"


@dataclass(frozen=True)
class Answer:
    """The ground truth given to the judge: an exact value or a rubric."""

    kind: AnswerKind
    text: str


@dataclass(frozen=True)
class Prompt:
    """One member of a family: text, its own answer and at most one image (a Kaggle limit)."""

    name: str
    text: str
    answer: Answer
    image: Path | None = None


@dataclass(frozen=True)
class Candidate:
    """A task family under development.

    Attributes:
        id: Folder name under `candidates/`, also the run-directory prefix.
        category: One of `CATEGORIES`.
        skill: The single basic skill the family tests, in one sentence.
        prompts: Seed first, then variants that change surface details only.
        status: Lifecycle state.
        human_check: Who solved it without tools, how long it took (Relatability evidence).
        notes: Free text: origin of the idea, why models fail, image provenance.
    """

    id: str
    category: str
    skill: str
    prompts: tuple[Prompt, ...]
    status: Status = Status.DRAFT
    human_check: str = ""
    notes: str = ""
    tags: tuple[str, ...] = field(default_factory=tuple)

    @property
    def seed(self) -> Prompt:
        """The prompt that would be submitted first.

        Raises:
            ValueError: If the family has no prompts.
        """
        if not self.prompts:
            raise ValueError(f"candidate {self.id} has no prompts")
        return self.prompts[0]

    def select(self, names: frozenset[str] | None) -> tuple[Prompt, ...]:
        """Prompts to screen: all of them, or only the named ones in family order.

        Args:
            names: Prompt names to keep, or None for all.

        Returns:
            The selected prompts.

        Raises:
            ValueError: If a name does not exist in the family.
        """
        if names is None:
            return self.prompts
        unknown = names - {p.name for p in self.prompts}
        if unknown:
            raise ValueError(f"candidate {self.id} has no prompts named {sorted(unknown)}")
        return tuple(p for p in self.prompts if p.name in names)

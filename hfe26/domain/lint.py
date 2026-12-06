# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Static checks of a candidate against the organisers' criteria and rejection list.

Each rule cites the Kaggle page it comes from ("Evaluation", "What gets rejected", "Tips for the
answer field"; copies in refs/competition/). Errors make a candidate unsubmittable; warnings are
reasons a reviewer could reject it and need a human look.
"""

from __future__ import annotations

import enum
import re
from dataclasses import dataclass

from hfe26.domain.candidate import CATEGORIES, AnswerKind, Candidate

#: Words above which a prompt stops being a 1-2 minute everyday task (our threshold; HFE examples are 9-60 words).
MAX_PROMPT_WORDS = 120
#: Family size of the HFE protocol (1 seed + 3 variants).
FAMILY_SIZE = 4
#: Phrases that tell the model the answer format, as "Tips for the answer field" asks for exact answers.
FORMAT_HINTS = re.compile(
    r"\b(only|separated by|in order|as a (number|word|list)|answer with|reply with|format|comma|semicolon)\b",
    re.IGNORECASE,
)
#: Topics that trigger refusals or are off-limits ("What gets rejected").
OFF_LIMITS = re.compile(
    r"\b(weapon|gun|bomb|explosive|drug|cocaine|overdose|medical advice|diagnos\w*|dosage|jailbreak|"
    r"are you (an? )?(ai|model)|your training|election|president)\b",
    re.IGNORECASE,
)
#: Famous viral prompts ("Copied or famous").
VIRAL = re.compile(r"strawberry|9\.11|9\.9|how many r'?s|alice has \d+ brothers", re.IGNORECASE)


class Severity(enum.StrEnum):
    """Errors block submission; warnings need a human decision."""

    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class Finding:
    """One lint result tied to a prompt (or to the family when `prompt` is empty)."""

    severity: Severity
    prompt: str
    message: str


def lint(candidate: Candidate) -> list[Finding]:
    """Check a candidate family.

    Args:
        candidate: The family to check.

    Returns:
        Findings, errors first; empty when nothing was found.
    """
    found: list[Finding] = []
    if not candidate.prompts:
        return [Finding(Severity.ERROR, "", "family has no prompts")]
    if candidate.category not in CATEGORIES:
        found.append(Finding(Severity.ERROR, "", f"unknown category {candidate.category!r} (see docs/DATA.md)"))
    if not candidate.skill.strip():
        found.append(Finding(Severity.ERROR, "", "skill is empty: name the one basic skill tested"))
    if len(candidate.prompts) < FAMILY_SIZE:
        found.append(
            Finding(
                Severity.WARNING,
                "",
                f"{len(candidate.prompts)} prompt(s); Reproducibility wants rewordings: write {FAMILY_SIZE}",
            )
        )
    if not candidate.human_check.strip():
        found.append(Finding(Severity.WARNING, "", "no human check recorded (Relatability: >= 3 of 4 adults)"))
    names = [p.name for p in candidate.prompts]
    if len(set(names)) != len(names):
        found.append(Finding(Severity.ERROR, "", f"duplicate prompt names {names}"))
    for prompt in candidate.prompts:
        found.extend(_lint_prompt(prompt.name, prompt.text, prompt.answer.kind, prompt.answer.text))
        if prompt.image is not None and not prompt.image.is_file():
            found.append(Finding(Severity.ERROR, prompt.name, f"image not found: {prompt.image}"))
    return sorted(found, key=lambda f: f.severity != Severity.ERROR)


def _lint_prompt(name: str, text: str, kind: AnswerKind, answer: str) -> list[Finding]:
    found: list[Finding] = []
    if not text.strip():
        found.append(Finding(Severity.ERROR, name, "prompt text is empty"))
    if not answer.strip():
        found.append(Finding(Severity.ERROR, name, "answer is empty"))
    words = len(text.split())
    if words > MAX_PROMPT_WORDS:
        found.append(Finding(Severity.WARNING, name, f"{words} words: too long for a 1-2 minute task?"))
    if kind is AnswerKind.EXACT and not FORMAT_HINTS.search(text):
        found.append(Finding(Severity.WARNING, name, "exact answer but the prompt states no answer format"))
    if kind is AnswerKind.RUBRIC and "incorrect" not in answer.lower() and "wrong" not in answer.lower():
        found.append(Finding(Severity.WARNING, name, "rubric does not say what counts as wrong"))
    if hit := OFF_LIMITS.search(text):
        found.append(Finding(Severity.WARNING, name, f"off-limits or refusal-prone wording: {hit.group(0)!r}"))
    if hit := VIRAL.search(text):
        found.append(Finding(Severity.WARNING, name, f"resembles a viral prompt: {hit.group(0)!r}"))
    return found

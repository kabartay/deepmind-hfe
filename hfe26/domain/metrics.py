# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""HFE's reliability metrics and our screening verdict.

The official protocol (public dataset README and each task's `tests/grade.py`) draws n = 6 responses
per prompt and counts c correct ones. Per prompt it reports pass@1 = c/n and the unbiased
reliability@4 = C(c, 4) / C(6, 4); a family's headline score, family pass^4, is the product of
reliability@4 over its four prompts.

The verdict below is ours, not the sandbox's: the sandbox only shows "models failed k/3" and the
organisers say it is not the selection criterion (docs/FORUM.md).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

#: Draws per prompt in the official protocol.
OFFICIAL_DRAWS = 6
#: The k of reliability@k and family pass^k.
OFFICIAL_K = 4
#: A model "fails" a prompt in our screen when at most this share of its draws is correct.
FAIL_SHARE = 0.5


def reliability_at_k(correct: int, draws: int = OFFICIAL_DRAWS, k: int = OFFICIAL_K) -> float:
    """Unbiased probability that k draws without replacement are all correct.

    Args:
        correct: Correct draws c.
        draws: Total draws n.
        k: Draws that must all be correct.

    Returns:
        C(c, k) / C(n, k), or 0.0 when c < k.

    Raises:
        ValueError: If the counts are impossible.
    """
    _check(correct, draws, k)
    return math.comb(correct, k) / math.comb(draws, k) if correct >= k else 0.0


def pass_at_k(correct: int, draws: int = OFFICIAL_DRAWS, k: int = OFFICIAL_K) -> float:
    """Unbiased probability that at least one of k draws is correct.

    Args:
        correct: Correct draws c.
        draws: Total draws n.
        k: Draws taken.

    Returns:
        1 - C(n - c, k) / C(n, k), or 1.0 when n - c < k.

    Raises:
        ValueError: If the counts are impossible.
    """
    _check(correct, draws, k)
    wrong = draws - correct
    return 1.0 - math.comb(wrong, k) / math.comb(draws, k) if wrong >= k else 1.0


def family_pass_hat(counts: Sequence[tuple[int, int]], k: int = OFFICIAL_K) -> float:
    """Family pass^k: product of reliability@k over the family's prompts.

    Args:
        counts: (correct, draws) per prompt.
        k: Draws that must all be correct on every prompt.

    Returns:
        The product; 1.0 for an empty family.
    """
    return math.prod(reliability_at_k(c, n, k) for c, n in counts)


def fails(correct: int, draws: int) -> bool:
    """Our per-prompt failure rule: at most `FAIL_SHARE` of the draws are correct.

    Args:
        correct: Correct draws.
        draws: Graded draws (errors excluded).

    Returns:
        True when the model fails the prompt; False when nothing was graded.
    """
    return draws > 0 and correct <= FAIL_SHARE * draws


def _check(correct: int, draws: int, k: int) -> None:
    if not 0 <= correct <= draws or draws < k or k < 1:
        raise ValueError(f"impossible counts: correct={correct}, draws={draws}, k={k}")

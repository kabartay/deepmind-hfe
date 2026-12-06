# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
# JUDGE_TEMPLATE is copied verbatim from `tasks/*/tests/grade.py` of the HFE public dataset
# (deepmind/hfe-public, CC-BY-4.0, Google DeepMind); see NOTICE.
"""The official equivalence judge: a GenAI model at temperature 0, seed 0, answering Yes or No."""

from __future__ import annotations

from collections.abc import Callable

from hfe26.adapters.proxy import TransientError, http_transport, strip_suffix
from hfe26.application.ports import ModelCallError

#: Judge model of the official grader.
OFFICIAL_JUDGE = "google/gemini-3.1-pro-preview"
#: Attempts per judgement.
ATTEMPTS = 5

JUDGE_TEMPLATE = """
[Task]: You are an expert tasked with grading a puzzle solution.
You will be provided with:
1. A question that was used as a prompt for the model.
2. A model's response
3. A reference answer (ground truth).

Your role is to determine whether the final answer in the model's response is equivalent to the reference answer. Respond only with Yes or No.


[Guidelines for Equivalence]:
1) Answer Choices and Values: If the reference answer is a choice (e.g., B), and model's response is enclosed in brackets (e.g., (B), [B], or $\\boxed[B]$, consider the answer to be correct (Yes).
2) Numerics: If the reference answer is a numeric value (e.g., 10), and the model's response is the same numeric value spelled out in words (e.g., ten), or vice-versa, consider the answer to be correct (Yes).
3) Temporal quantities: If the reference answer is a temporal quantity at a certain resolution (e.g., 3 hours), and the model's response is at a different resolution (e.g., 180 minutes) but the two are equivalent (e.g., 3 hours is 180 minutes), consider the answer to be correct (Yes).
4) Rubrics: If the ground truth is a rubric (e.g., the response must contain exactly 10 words) and the model's response satisfies all the criteria in the rubric, consider the answer to be correct (Yes).

[Input]:

Question:

{prompt}

-------------------

Model response:

{response}

-------------------

Ground truth:

{target}


[Output]:
Is the final answer in the model's response equivalent to the reference answer, answer Yes or No: """  # noqa: E501


def verdict(text: str) -> bool:
    """Read the judge's reply the way the official grader does: first paragraph starts with "yes"."""
    return text.split("\n\n")[0].lower().strip().startswith("yes")


class ProxyJudge:
    """`Judge` that calls a GenAI model through the Kaggle model proxy (non-streaming).

    Args:
        base_url: Proxy root.
        api_key: Proxy key.
        model: `google/<slug>`; the official judge by default.
        transport: Injected for tests.
    """

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str = OFFICIAL_JUDGE,
        transport: Callable[..., list[dict[str, object]]] = http_transport,
    ) -> None:
        if not model.startswith("google/"):
            raise ValueError(f"the judge must be a google/ model, got {model}")
        slug = model.removeprefix("google/")
        self._url = f"{strip_suffix(base_url)}/genai/v1beta/models/{slug}:generateContent"
        self._headers = {"Authorization": f"Bearer {api_key}", "x-goog-api-key": api_key}
        self._transport = transport

    def equivalent(self, prompt: str, response: str, target: str) -> bool:
        """Ask the judge once (with retries on transient failures).

        Raises:
            ModelCallError: Every attempt failed.
        """
        text = JUDGE_TEMPLATE.format(prompt=prompt, response=response, target=target or "Unanswerable")
        payload = {
            "contents": [{"role": "user", "parts": [{"text": text}]}],
            "generationConfig": {"temperature": 0.0, "seed": 0},
        }
        last: Exception | None = None
        for _ in range(ATTEMPTS):
            try:
                events = self._transport(self._url, payload, self._headers)
            except TransientError as exc:
                last = exc
                continue
            reply = ""
            for chunk in events:
                for cand in chunk.get("candidates") or []:  # type: ignore[attr-defined]
                    for part in (cand.get("content") or {}).get("parts") or []:
                        if not part.get("thought"):
                            reply += str(part.get("text") or "")
            return verdict(reply)
        raise ModelCallError(f"judge failed after {ATTEMPTS} attempts: {last}")

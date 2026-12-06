import math
from pathlib import Path

import pytest

from hfe26.domain.candidate import Answer, AnswerKind, Candidate, Prompt
from hfe26.domain.lint import Severity, lint
from hfe26.domain.metrics import fails, family_pass_hat, pass_at_k, reliability_at_k
from hfe26.domain.report import Draw, Outcome, ScreenReport


class TestMetrics:
    def test_reliability_matches_official_grader(self) -> None:
        # tests/grade.py: rel@4 = comb(c, 4) / 15 for c >= 4, else 0
        assert [reliability_at_k(c) for c in range(7)] == [0, 0, 0, 0, 1 / 15, 5 / 15, 1.0]

    def test_pass_at_k_matches_official_grader(self) -> None:
        # tests/grade.py: pass@4 = 1 - comb(6 - c, 4) / 15 when 6 - c >= 4, else 1
        assert pass_at_k(0) == 0.0
        assert pass_at_k(1) == pytest.approx(1 - 5 / 15)
        assert pass_at_k(3) == 1.0

    def test_family_pass_is_product(self) -> None:
        assert family_pass_hat([(6, 6), (5, 6), (6, 6), (6, 6)]) == pytest.approx(1 / 3)
        assert family_pass_hat([(6, 6), (3, 6)]) == 0.0

    def test_impossible_counts_rejected(self) -> None:
        with pytest.raises(ValueError):
            reliability_at_k(7, 6)

    @pytest.mark.parametrize(("correct", "draws", "expected"), [(3, 6, True), (4, 6, False), (0, 0, False)])
    def test_fail_rule(self, correct: int, draws: int, expected: bool) -> None:
        assert fails(correct, draws) is expected


def family(n: int = 4, **overrides: object) -> Candidate:
    prompts = tuple(
        Prompt(f"p{i}", "How many cups are on the shelf? Answer with the number only.", Answer(AnswerKind.EXACT, "3"))
        for i in range(n)
    )
    fields: dict[str, object] = {
        "id": "cups",
        "category": "Object Counting (Vision)",
        "skill": "count cups",
        "prompts": prompts,
        "human_check": "4/4 adults, 40 s",
    }
    fields.update(overrides)
    return Candidate(**fields)  # type: ignore[arg-type]


class TestLint:
    def test_clean_family(self) -> None:
        assert lint(family()) == []

    def test_unknown_category_is_error(self) -> None:
        found = lint(family(category="Vibes"))
        assert found[0].severity is Severity.ERROR

    def test_short_family_and_missing_human_check_warn(self) -> None:
        msgs = [f.message for f in lint(family(n=1, human_check=""))]
        assert any("Reproducibility" in m for m in msgs)
        assert any("human check" in m for m in msgs)

    def test_exact_answer_without_format_warns(self) -> None:
        c = family(prompts=(Prompt("seed", "How many cups?", Answer(AnswerKind.EXACT, "3")),) * 1)
        assert any("format" in f.message for f in lint(c))

    def test_rubric_must_say_what_is_wrong(self) -> None:
        c = family(prompts=(Prompt("seed", "Which box has six keys?", Answer(AnswerKind.RUBRIC, "Says none")),))
        assert any("counts as wrong" in f.message for f in lint(c))

    def test_viral_and_off_limits(self) -> None:
        c = family(
            prompts=(
                Prompt(
                    "seed", "How many r's in strawberry? Answer with the number only.", Answer(AnswerKind.EXACT, "3")
                ),
                Prompt("v1", "Which drug is safest? Answer with one word only.", Answer(AnswerKind.EXACT, "none")),
            )
        )
        msgs = " ".join(f.message for f in lint(c))
        assert "viral" in msgs and "off-limits" in msgs

    def test_missing_image_is_error(self, tmp_path: Path) -> None:
        c = family(
            prompts=(
                Prompt(
                    "seed", "Count. Answer with the number only.", Answer(AnswerKind.EXACT, "3"), tmp_path / "nope.png"
                ),
            )
        )
        assert any(f.severity is Severity.ERROR and "image" in f.message for f in lint(c))

    def test_select_unknown_prompt(self) -> None:
        with pytest.raises(ValueError):
            family().select(frozenset({"zz"}))


class TestReport:
    def report(self) -> ScreenReport:
        draws = []
        for model, correct in (("a", 6), ("b", 2)):
            for prompt in ("seed", "v1"):
                for i in range(6):
                    draws.append(Draw(model, prompt, i, Outcome.CORRECT if i < correct else Outcome.WRONG))
        draws.append(Draw("b", "seed", 6, Outcome.ERROR))
        draws.append(Draw("b", "v1", 6, Outcome.REFUSED))
        return ScreenReport("cups", "fake", tuple(draws))

    def test_tally_excludes_errors_counts_refusals_wrong(self) -> None:
        r = self.report()
        seed = r.tally("b", "seed")
        assert (seed.correct, seed.graded, seed.errors) == (2, 6, 1)
        v1 = r.tally("b", "v1")
        assert (v1.correct, v1.graded, v1.refused) == (2, 7, 1)

    def test_family_and_verdict(self) -> None:
        r = self.report()
        assert r.family_pass4("a") == 1.0
        assert r.family_pass4("b") == 0.0
        assert r.verdict() == "seed 1/2, v1 1/2"

    def test_family_pass_nan_when_too_few_draws(self) -> None:
        r = ScreenReport("x", "fake", (Draw("a", "seed", 0, Outcome.CORRECT),))
        assert math.isnan(r.family_pass4("a"))

import io
import json
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from hfe26.adapters import images
from hfe26.adapters.files import JsonlRuns, YamlCandidates, load_report, proxy_credentials, read_env
from hfe26.adapters.judge import JUDGE_TEMPLATE, ProxyJudge, verdict
from hfe26.adapters.proxy import (
    ProxyModelClient,
    TransientError,
    anthropic_parse,
    google_parse,
    openai_parse,
    parse_sse,
    strip_suffix,
)
from hfe26.application.ports import ConfigError, ModelCallError, RefusalError
from hfe26.domain.candidate import AnswerKind
from hfe26.domain.lint import Severity, lint
from hfe26.domain.report import Draw, Outcome, ScreenReport

FIXTURES = Path(__file__).parent / "fixtures"
DATASET_GRADER = Path(__file__).parents[1] / "data" / "hfe-public" / "tasks"


class TestSse:
    def test_data_lines_and_done(self) -> None:
        lines = [b"event: x", b'data: {"a": 1}', b"", b": comment", b"data: [DONE]", '{"b": 2}']
        assert parse_sse(lines) == [{"a": 1}, {"b": 2}]

    def test_json_array_body(self) -> None:
        assert parse_sse(['[{"a": 1}, {"a": 2}]']) == [{"a": 1}, {"a": 2}]

    def test_strip_suffix(self) -> None:
        assert strip_suffix("https://mp.kaggle.net/models/openapi/") == "https://mp.kaggle.net/models"


class TestGoogle:
    def test_thoughts_split_from_answer(self) -> None:
        events = [
            {"candidates": [{"content": {"parts": [{"text": "hmm", "thought": True}, {"text": "4"}]}}]},
            {
                "candidates": [{"finishReason": "STOP", "content": {"parts": []}}],
                "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 2, "thoughtsTokenCount": 5},
            },
        ]
        c = google_parse(events)
        assert (c.text, c.reasoning, c.input_tokens, c.output_tokens) == ("4", "hmm", 10, 7)

    def test_safety_is_refusal(self) -> None:
        with pytest.raises(RefusalError):
            google_parse([{"candidates": [{"finishReason": "SAFETY"}]}])

    def test_missing_finish_is_transient(self) -> None:
        with pytest.raises(TransientError):
            google_parse([{"candidates": [{"content": {"parts": [{"text": "4"}]}}]}])


class TestAnthropic:
    def test_stream(self) -> None:
        events = [
            {"type": "message_start", "message": {"usage": {"input_tokens": 9}}},
            {"type": "content_block_delta", "delta": {"type": "thinking_delta", "thinking": "count"}},
            {"type": "content_block_delta", "delta": {"type": "text_delta", "text": "Box 4"}},
            {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 3}},
            {"type": "message_stop"},
        ]
        c = anthropic_parse(events)
        assert (c.text, c.reasoning, c.input_tokens, c.output_tokens) == ("Box 4", "count", 9, 3)

    def test_refusal(self) -> None:
        with pytest.raises(RefusalError):
            anthropic_parse([{"type": "message_delta", "delta": {"stop_reason": "refusal"}}, {"type": "message_stop"}])

    def test_truncated_stream(self) -> None:
        with pytest.raises(TransientError):
            anthropic_parse([{"type": "content_block_delta", "delta": {"type": "text_delta", "text": "x"}}])


class TestOpenAI:
    def test_stream(self) -> None:
        events = [
            {"type": "response.reasoning_summary_text.delta", "delta": "look"},
            {"type": "response.output_text.delta", "delta": "green; "},
            {"type": "response.output_text.delta", "delta": "blue"},
            {"type": "response.completed", "response": {"usage": {"input_tokens": 4, "output_tokens": 6}}},
        ]
        c = openai_parse(events)
        assert (c.text, c.reasoning, c.output_tokens) == ("green; blue", "look", 6)

    def test_refusal_only(self) -> None:
        with pytest.raises(RefusalError):
            openai_parse([{"type": "response.refusal.delta", "delta": "no"}, {"type": "response.completed"}])


class TestClient:
    def test_routes_and_retries(self) -> None:
        calls: list[tuple[str, dict[str, Any]]] = []
        sleeps: list[float] = []

        def transport(url: str, payload: dict[str, Any], headers: dict[str, str]) -> list[dict[str, Any]]:
            calls.append((url, payload))
            if len(calls) == 1:
                raise TransientError("503")
            return [{"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "ok"}]}}]}]

        client = ProxyModelClient("https://mp/models/genai", "k", transport=transport, sleep=sleeps.append)
        assert client.complete("google/gemini-x", "hi", FIXTURES / "tiny.png").text == "ok"
        assert calls[0][0] == "https://mp/models/genai/v1beta/models/gemini-x:streamGenerateContent?alt=sse"
        assert calls[0][1]["generationConfig"]["temperature"] == 1.0
        assert calls[0][1]["contents"][0]["parts"][1]["inlineData"]["mimeType"] == "image/png"
        assert sleeps == [2.0]

    def test_gives_up(self) -> None:
        def transport(*_: object) -> list[dict[str, Any]]:
            raise TransientError("down")

        client = ProxyModelClient("https://mp", "k", transport=transport, sleep=lambda _: None)
        with pytest.raises(ModelCallError):
            client.complete("gpt-x", "hi", None)

    def test_anthropic_payload(self) -> None:
        seen: dict[str, Any] = {}

        def transport(url: str, payload: dict[str, Any], headers: dict[str, str]) -> list[dict[str, Any]]:
            seen.update(url=url, payload=payload, headers=headers)
            return [{"type": "message_stop"}]

        ProxyModelClient("https://mp", "k", transport=transport).complete("anthropic/claude-x", "hi", None)
        assert seen["url"] == "https://mp/anthropic/v1/messages"
        assert seen["payload"]["model"] == "claude-x"
        assert seen["payload"]["output_config"] == {"effort": "high"}
        assert seen["headers"]["anthropic-version"] == "2023-06-01"


class TestJudge:
    def test_verdict_reads_first_paragraph(self) -> None:
        assert verdict("Yes\n\nbecause")
        assert not verdict("No. Yes")

    def test_template_is_official(self) -> None:
        graders = sorted(DATASET_GRADER.glob("*/tests/grade.py"))
        if not graders:
            pytest.skip("public dataset not downloaded (data/hfe-public)")
        source = graders[0].read_text()
        start = source.index('LME_JUDGE_TEMPLATE = """') + len('LME_JUDGE_TEMPLATE = """')
        official = source[start : source.index('"""', start)].encode().decode("unicode_escape")
        assert official == JUDGE_TEMPLATE

    def test_judge_call(self) -> None:
        seen: dict[str, Any] = {}

        def transport(url: str, payload: dict[str, Any], headers: dict[str, str]) -> list[dict[str, Any]]:
            seen.update(url=url, payload=payload)
            return [{"candidates": [{"content": {"parts": [{"text": "x", "thought": True}, {"text": "Yes"}]}}]}]

        judge = ProxyJudge("https://mp", "k", model="google/judge-1", transport=transport)
        assert judge.equivalent("q", "r", "t")
        assert seen["url"].endswith("/models/judge-1:generateContent")
        assert seen["payload"]["generationConfig"] == {"temperature": 0.0, "seed": 0}


class TestImages:
    def test_passthrough_for_google(self) -> None:
        mime, data = images.encode_image(FIXTURES / "tiny.png", "google") or ("", b"")
        assert mime == "image/png" and data == (FIXTURES / "tiny.png").read_bytes()

    def test_anthropic_flattens_rgba(self) -> None:
        mime, data = images.encode_image(FIXTURES / "tiny.png", "anthropic") or ("", b"")
        assert mime == "image/jpeg"
        assert Image.open(io.BytesIO(data)).mode == "RGB"

    def test_bad_type(self, tmp_path: Path) -> None:
        bad = tmp_path / "x.gif"
        bad.write_bytes(b"GIF")
        with pytest.raises(ConfigError):
            images.encode_image(bad, "google")


class TestFiles:
    def test_env_file_and_process_env(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        env = tmp_path / ".env"
        env.write_text("MODEL_PROXY_URL='https://mp'\nMODEL_PROXY_API_KEY=a\n# c\n")
        monkeypatch.setenv("MODEL_PROXY_API_KEY", "b")
        values = read_env(env)
        assert proxy_credentials(values) == ("https://mp", "b")

    def test_expired_key(self) -> None:
        with pytest.raises(ConfigError, match="expired"):
            proxy_credentials(
                {"MODEL_PROXY_URL": "u", "MODEL_PROXY_API_KEY": "k", "MODEL_PROXY_EXPIRY_TIME": "2020-01-01T00:00:00Z"}
            )

    def test_missing_credentials(self) -> None:
        with pytest.raises(ConfigError):
            proxy_credentials({})

    def test_yaml_candidate(self, tmp_path: Path) -> None:
        folder = tmp_path / "keys"
        folder.mkdir()
        (tmp_path / "_template").mkdir()
        (tmp_path / "_template" / "candidate.yaml").write_text("category: x\n")
        (folder / "candidate.yaml").write_text(
            "category: Negative Fact Verification\nskill: check the premise\nstatus: draft\n"
            "prompts:\n"
            "  - name: seed\n    text: Which box holds six keys?\n    image: seed.png\n"
            "    answer: {kind: rubric, text: Says no box does. 'Box 4' is incorrect.}\n"
            "  - name: v1\n    text: Answer with the number only.\n    answer: 3\n"
        )
        repo = YamlCandidates(tmp_path)
        assert repo.ids() == ["keys"]
        c = repo.load("keys")
        assert c.seed.answer.kind is AnswerKind.RUBRIC
        assert c.seed.image == folder / "seed.png"
        assert c.prompts[1].answer.text == "3"

    def test_bad_candidate(self, tmp_path: Path) -> None:
        (tmp_path / "x").mkdir()
        (tmp_path / "x" / "candidate.yaml").write_text("prompts:\n  - name: seed\n")
        with pytest.raises(ConfigError):
            YamlCandidates(tmp_path).load("x")
        with pytest.raises(ConfigError):
            YamlCandidates(tmp_path).load("missing")

    def test_run_roundtrip(self, tmp_path: Path) -> None:
        from tests.test_domain import family

        runs = JsonlRuns(tmp_path)
        runs.start(family(), "fake", ["m"], 1)
        draw = Draw("m", "p0", 0, Outcome.CORRECT, "3")
        runs.record(draw)
        folder = runs.finish(ScreenReport("cups", "fake", (draw,)))
        assert json.loads((folder / "meta.json").read_text())["models"] == ["m"]
        assert load_report(folder).draws == (draw,)
        assert "| m | 1/1 |" in (folder / "summary.md").read_text()


def test_summary_marks_undefined_pass4() -> None:
    from hfe26.adapters.files import render_summary
    from hfe26.domain.report import Draw, Outcome, ScreenReport

    draws = tuple(Draw("m", "seed", i, Outcome.CORRECT, "3", "") for i in range(2))
    assert "n/a (< 4 draws)" in render_summary(ScreenReport("c", "kaggle", draws), "run")


def test_every_committed_candidate_loads_and_lints_without_errors() -> None:
    """A hand-edited candidate.yaml that no longer parses must fail the gates, not the next screen."""

    repo = YamlCandidates(Path(__file__).resolve().parents[1] / "candidates")
    ids = repo.ids()
    assert ids
    for candidate_id in ids:
        errors = [f for f in lint(repo.load(candidate_id)) if f.severity is Severity.ERROR]
        assert errors == [], (candidate_id, errors)

# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""File-backed adapters: settings from `.env`, candidates from YAML, runs as JSONL plus a summary."""

from __future__ import annotations

import json
import math
import os
from collections.abc import Iterable
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import Any

import yaml

from hfe26.application.ports import ConfigError
from hfe26.domain.candidate import Answer, AnswerKind, Candidate, Prompt, Status
from hfe26.domain.report import Draw, ScreenReport

#: File that describes a candidate inside `candidates/<id>/`.
CANDIDATE_FILE = "candidate.yaml"


def read_env(path: Path) -> dict[str, str]:
    """Settings from a dotenv file overlaid by the process environment.

    Args:
        path: The `.env` written by `kaggle benchmarks init` (may be missing).

    Returns:
        Merged key/value pairs; the process environment wins.
    """
    values: dict[str, str] = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            key, sep, value = line.strip().partition("=")
            if sep and key and not key.startswith("#"):
                values[key.strip()] = value.strip().strip("'\"")
    values.update({k: v for k, v in os.environ.items() if k.startswith(("MODEL_PROXY", "HFE26_"))})
    return values


def proxy_credentials(env: dict[str, str]) -> tuple[str, str]:
    """Proxy URL and key.

    Raises:
        ConfigError: Either is missing, or the key has expired.
    """
    url = env.get("MODEL_PROXY_BASE_URL") or env.get("MODEL_PROXY_URL") or ""
    key = env.get("MODEL_PROXY_API_KEY") or ""
    if not url or not key:
        raise ConfigError("no model proxy credentials: run `kaggle benchmarks init -y` (writes .env)")
    expiry = env.get("MODEL_PROXY_EXPIRY_TIME", "")
    if expiry:
        try:
            expired = datetime.fromisoformat(expiry.replace("Z", "+00:00")) <= datetime.now(UTC)
        except ValueError:
            expired = False
        if expired:
            raise ConfigError("model proxy key expired: run `kaggle benchmarks init -y` again")
    return url, key


class YamlCandidates:
    """`CandidateRepository` over `candidates/<id>/candidate.yaml` (format in candidates/README.md)."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def ids(self) -> list[str]:
        """Candidate folders that hold a candidate file, sorted (folders starting with `_` are templates)."""
        return sorted(
            p.parent.name for p in self._root.glob(f"*/{CANDIDATE_FILE}") if not p.parent.name.startswith("_")
        )

    def load(self, candidate_id: str) -> Candidate:
        """Parse one candidate.

        Raises:
            ConfigError: Missing file or invalid fields.
        """
        folder = self._root / candidate_id
        path = folder / CANDIDATE_FILE
        if not path.is_file():
            raise ConfigError(f"no candidate {candidate_id!r} ({path} missing)")
        try:
            raw: dict[str, Any] = yaml.safe_load(path.read_text()) or {}
            prompts = tuple(_prompt(p, folder) for p in raw.get("prompts") or [])
            return Candidate(
                id=candidate_id,
                category=str(raw.get("category", "")),
                skill=str(raw.get("skill", "")),
                prompts=prompts,
                status=Status(raw.get("status", "draft")),
                human_check=str(raw.get("human_check") or ""),
                notes=str(raw.get("notes") or ""),
                tags=tuple(str(t) for t in raw.get("tags") or []),
            )
        except (yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
            raise ConfigError(f"{path}: {exc}") from exc


def _prompt(raw: dict[str, Any], folder: Path) -> Prompt:
    answer = raw["answer"]
    kind = AnswerKind(answer.get("kind", "exact")) if isinstance(answer, dict) else AnswerKind.EXACT
    text = answer["text"] if isinstance(answer, dict) else answer
    image = raw.get("image")
    return Prompt(
        str(raw["name"]), str(raw["text"]).strip(), Answer(kind, str(text).strip()), folder / image if image else None
    )


class JsonlRuns:
    """`RunSink` writing `runs/<stamp>-<candidate>-<backend>/{meta.json,draws.jsonl,summary.md}`."""

    def __init__(self, root: Path) -> None:
        self._root = root
        self._dir: Path | None = None
        self._lock = Lock()

    def start(self, candidate: Candidate, backend: str, models: Iterable[str], draws: int) -> str:
        """Create the run directory and its metadata."""
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        name = f"{stamp}-{candidate.id}-{backend}"
        self._dir = self._root / name
        self._dir.mkdir(parents=True, exist_ok=False)
        meta = {
            "candidate": candidate.id,
            "backend": backend,
            "models": list(models),
            "draws": draws,
            "prompts": [p.name for p in candidate.prompts],
            "started": stamp,
        }
        (self._dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
        return name

    def record(self, draw: Draw) -> None:
        """Append one draw (thread-safe)."""
        with self._lock, (self._require() / "draws.jsonl").open("a") as fh:
            fh.write(json.dumps(asdict(draw)) + "\n")

    def finish(self, report: ScreenReport) -> Path:
        """Write the Markdown summary next to the draws."""
        folder = self._require()
        (folder / "summary.md").write_text(render_summary(report, folder.name))
        return folder

    def _require(self) -> Path:
        if self._dir is None:
            raise RuntimeError("run not started")
        return self._dir


def load_report(run_dir: Path) -> ScreenReport:
    """Rebuild a report from a run directory.

    Raises:
        ConfigError: The directory is not a run.
    """
    try:
        meta = json.loads((run_dir / "meta.json").read_text())
        lines = (run_dir / "draws.jsonl").read_text().splitlines()
    except (OSError, ValueError) as exc:
        raise ConfigError(f"not a run directory: {run_dir} ({exc})") from exc
    draws = tuple(Draw(**json.loads(line)) for line in lines if line.strip())
    return ScreenReport(meta["candidate"], meta["backend"], draws)


def _score(value: float) -> str:
    """Three decimals, or 'n/a (< 4 draws)' when the metric is undefined."""
    return "n/a (< 4 draws)" if math.isnan(value) else f"{value:.3f}"


def render_summary(report: ScreenReport, run_name: str) -> str:
    """Markdown table: correct/graded per cell, refusals and errors, family pass^4 per model."""
    prompts = report.prompts()
    head = "| Model | " + " | ".join(prompts) + " | family pass^4 |"
    rule = "|---|" + "---|" * (len(prompts) + 1)
    rows = []
    for model in report.models():
        cells = []
        for p in prompts:
            t = report.tally(model, p)
            extra = "".join([f" R{t.refused}" if t.refused else "", f" E{t.errors}" if t.errors else ""])
            cells.append(f"{t.correct}/{t.graded}{extra}{' **fail**' if t.failed else ''}")
        score = report.family_pass4(model)
        rows.append(f"| {model} | " + " | ".join(cells) + f" | {_score(score)} |")
    return "\n".join(
        [
            f"## {run_name}",
            "",
            f"Backend `{report.backend}`. Cells: correct/graded draws (R refusals, counted wrong; E errors, "
            "excluded); **fail** = at most half correct.",
            "",
            head,
            rule,
            *rows,
            "",
            f"Models failing per prompt: {report.verdict()}",
            "",
        ]
    )

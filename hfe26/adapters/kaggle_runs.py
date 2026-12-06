# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Remote screening through the Kaggle CLI: push a private task, run it on models, read the results.

Layout written by `kaggle benchmarks tasks download -o <dir>`:
`<dir>/<task>/<version>/<model>/<run id>/<task>-run_id_...run.json`. Each run file holds the task's
dict result (`results[0].dictResult.draws`, written by the rendered task) and the conversations with
token metrics. We read the newest version and, per model, the newest run.
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from hfe26.adapters.kaggle_task import render_task
from hfe26.application.ports import ConfigError, ModelCallError
from hfe26.domain.candidate import Candidate, Prompt
from hfe26.domain.report import Draw, Outcome

#: Seconds to wait for task creation and for runs (the CLI polls).
WAIT_S = 3600
#: Seconds between status polls.
POLL_S = 30

Runner = Callable[[Sequence[str]], str]


def cli_runner(args: Sequence[str]) -> str:
    """Run the kaggle CLI and return stdout.

    Raises:
        ModelCallError: Non-zero exit.
    """
    proc = subprocess.run(["kaggle", *args], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise ModelCallError(f"kaggle {' '.join(args[:3])} failed: {(proc.stderr or proc.stdout)[-800:]}")
    return proc.stdout


class KaggleTaskBackend:
    """Push, run and read a private benchmark task for one candidate.

    Args:
        work_dir: Where task sources and downloads go (gitignored `runs/remote`).
        runner: Kaggle CLI runner, injected for tests.
    """

    def __init__(self, work_dir: Path, runner: Runner = cli_runner) -> None:
        self._dir = work_dir
        self._run = runner

    def screen(
        self, candidate: Candidate, prompts: tuple[Prompt, ...], models: Sequence[str], draws: int, effort: str | None
    ) -> tuple[Draw, ...]:
        """Render, push (private), run on the models, download and parse.

        Raises:
            ModelCallError: A CLI step failed.
            ConfigError: The downloaded results are missing or malformed.
        """
        self._dir.mkdir(parents=True, exist_ok=True)
        slug, source = render_task(candidate, prompts, draws, effort)
        task_file = self._dir / f"{slug}.py"
        task_file.write_text(source)
        wait = ["--wait", str(WAIT_S), "--poll-interval", str(POLL_S)]
        self._run(["benchmarks", "tasks", "push", slug, "-f", str(task_file), *wait])
        model_args = [a for m in models for a in ("-m", m)]
        self._run(["benchmarks", "tasks", "run", slug, *model_args, *wait])
        download = self._dir / "download"
        self._run(["benchmarks", "tasks", "download", slug, "-o", str(download)])
        return read_runs(download / slug, models)


def read_runs(task_dir: Path, models: Sequence[str]) -> tuple[Draw, ...]:
    """Draws of the newest task version for the given models (newest run per model).

    Args:
        task_dir: `<download>/<task slug>`.
        models: Model slugs as passed to `tasks run` (the folder names).

    Raises:
        ConfigError: No version folder, or a model has no run file.
    """
    versions = sorted((p for p in task_dir.glob("*") if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name))
    if not versions:
        raise ConfigError(f"no downloaded versions under {task_dir}")
    latest = versions[-1]
    draws: list[Draw] = []
    for model in models:
        runs = sorted((latest / model).glob("*/*.run.json"), key=lambda p: int(p.parent.name))
        if not runs:
            raise ConfigError(f"no run for {model} in {latest}")
        draws.extend(parse_run(json.loads(runs[-1].read_text())))
    return tuple(draws)


def parse_run(run: dict[str, Any]) -> list[Draw]:
    """Turn one run file into draws (token counts are recorded by the task per draw).

    Raises:
        ConfigError: The run errored or has no draws result.
    """
    model = str((run.get("modelVersion") or {}).get("slug", "?"))
    if "COMPLETED" not in str(run.get("state", "")):
        raise ConfigError(f"run for {model} ended {run.get('state')}: {run.get('errorMessage', '')}")
    try:
        rows = run["results"][0]["dictResult"]["draws"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ConfigError(f"run for {model} has no draws result") from exc
    return [
        Draw(
            model,
            str(row["prompt"]),
            int(row["index"]),
            Outcome(row["outcome"]),
            str(row.get("response", "")),
            str(row.get("detail", "")),
            int(row.get("input_tokens", 0)),
            int(row.get("output_tokens", 0)),
        )
        for row in rows
    ]

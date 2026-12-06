# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Wiring: the only place that picks concrete adapters for the ports."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from hfe26.adapters.files import JsonlRuns, YamlCandidates, proxy_credentials, read_env
from hfe26.adapters.judge import ProxyJudge
from hfe26.adapters.kaggle_runs import KaggleTaskBackend
from hfe26.adapters.proxy import ProxyModelClient
from hfe26.application.ports import ConfigError
from hfe26.application.screen import BatchScreenService, ScreenService

#: Repository root (this file is hfe26/interfaces/compose.py).
ROOT = Path(__file__).resolve().parents[2]
#: Backend name written into run names and reports.
LOCAL_BACKEND = "proxy"
#: Backend name of remote screens (private Kaggle benchmark tasks).
REMOTE_BACKEND = "kaggle"


@dataclass(frozen=True)
class ModelSets:
    """Model lists from configs/models.yaml."""

    sets: dict[str, tuple[str, ...]]
    judge: str

    def resolve(self, spec: str) -> tuple[str, ...]:
        """A set name (`local`, `sandbox`, ...) or a comma-separated list of slugs."""
        if spec in self.sets:
            return self.sets[spec]
        return tuple(s.strip() for s in spec.split(",") if s.strip())


def model_sets(path: Path = ROOT / "configs" / "models.yaml") -> ModelSets:
    """Load model sets.

    Raises:
        ConfigError: Missing or malformed file.
    """
    try:
        raw = yaml.safe_load(path.read_text())
        sets = {str(k): tuple(str(m) for m in v) for k, v in raw["sets"].items()}
        return ModelSets(sets, str(raw["judge"]))
    except (OSError, yaml.YAMLError, KeyError, TypeError, AttributeError) as exc:
        raise ConfigError(f"{path}: {exc}") from exc


def candidates(root: Path = ROOT) -> YamlCandidates:
    """Candidate repository under `candidates/`."""
    return YamlCandidates(root / "candidates")


def screen_service(judge_model: str, effort: str, root: Path = ROOT) -> ScreenService:
    """Screening service on the Kaggle model proxy, recording into `runs/`.

    Raises:
        ConfigError: No or expired proxy credentials.
    """
    url, key = proxy_credentials(read_env(root / ".env"))
    client = ProxyModelClient(url, key, effort=effort)
    judge = ProxyJudge(url, key, model=judge_model)
    return ScreenService(client, judge, JsonlRuns(root / "runs"), LOCAL_BACKEND)


def remote_service(root: Path = ROOT) -> BatchScreenService:
    """Remote screening through private Kaggle benchmark tasks, recording into `runs/`."""
    return BatchScreenService(KaggleTaskBackend(root / "runs" / "remote"), JsonlRuns(root / "runs"), REMOTE_BACKEND)

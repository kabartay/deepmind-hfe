# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Command line: `python -m hfe26 list|lint|models|screen|remote|report` (docs/PIPELINES.md)."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from hfe26.adapters.files import load_report, render_summary
from hfe26.application.ports import HfeError
from hfe26.application.screen import make_plan
from hfe26.domain.candidate import Candidate
from hfe26.domain.lint import Severity, lint
from hfe26.domain.metrics import OFFICIAL_DRAWS
from hfe26.interfaces import compose


def main(argv: Sequence[str] | None = None) -> int:
    """Run one command.

    Args:
        argv: Arguments without the program name (defaults to `sys.argv[1:]`).

    Returns:
        Exit status: 0 ok, 1 lint errors, 2 user or configuration error.
    """
    args = _parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (HfeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hfe26", description="Develop and screen HFE candidate tasks.")
    sub = parser.add_subparsers(required=True)

    p = sub.add_parser("list", help="candidates with status and category")
    p.set_defaults(func=_list)

    p = sub.add_parser("lint", help="check candidates against the organisers' criteria")
    p.add_argument("ids", nargs="*", help="candidate ids (default: all)")
    p.set_defaults(func=_lint)

    p = sub.add_parser("models", help="configured model sets and judge")
    p.set_defaults(func=_models)

    p = sub.add_parser("screen", help="sample a candidate family on models and judge every draw")
    p.add_argument("id")
    p.add_argument("--models", default="local", help="set name from configs/models.yaml or comma-separated slugs")
    p.add_argument("--draws", type=int, default=OFFICIAL_DRAWS, help="samples per (model, prompt)")
    p.add_argument("--prompts", default="", help="comma-separated prompt names (default: whole family)")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--effort", default="high", help="reasoning effort (official default: high)")
    p.add_argument("--judge", default="", help="judge model (default: configs/models.yaml)")
    p.add_argument("--dry-run", action="store_true", help="print the plan and call count only")
    p.set_defaults(func=_screen)

    p = sub.add_parser("remote", help="screen on any Kaggle benchmark model via a private benchmark task")
    p.add_argument("id")
    p.add_argument(
        "--models", default="sandbox", help="set name from configs/models.yaml or comma-separated Kaggle slugs"
    )
    p.add_argument("--draws", type=int, default=OFFICIAL_DRAWS, help="samples per (model, prompt)")
    p.add_argument("--prompts", default="", help="comma-separated prompt names (default: whole family)")
    p.add_argument("--effort", default="high", help="none|low|medium|high|default (provider default)")
    p.add_argument("--dry-run", action="store_true", help="print the plan and call count only")
    p.set_defaults(func=_remote)

    p = sub.add_parser("report", help="print the summary of a run directory")
    p.add_argument("run_dir", type=Path)
    p.set_defaults(func=_report)
    return parser


def _list(_: argparse.Namespace) -> int:
    repo = compose.candidates()
    for cid in repo.ids():
        c = repo.load(cid)
        print(f"{c.id:32} {c.status:10} {c.category}  ({len(c.prompts)} prompts)")
    return 0


def _lint(args: argparse.Namespace) -> int:
    repo = compose.candidates()
    errors = 0
    for cid in args.ids or repo.ids():
        findings = lint(repo.load(cid))
        print(f"{cid}: {'ok' if not findings else f'{len(findings)} finding(s)'}")
        for f in findings:
            print(f"  {f.severity:7} {f.prompt or '(family)':8} {f.message}")
            errors += f.severity is Severity.ERROR
    return 1 if errors else 0


def _models(_: argparse.Namespace) -> int:
    sets = compose.model_sets()
    for name, models in sets.sets.items():
        print(f"{name:8} {', '.join(models)}")
    print(f"judge    {sets.judge}")
    return 0


def _screen(args: argparse.Namespace) -> int:
    sets = compose.model_sets()
    candidate = compose.candidates().load(args.id)
    names = frozenset(n.strip() for n in args.prompts.split(",") if n.strip()) or None
    models = sets.resolve(args.models)
    judge = args.judge or sets.judge
    _require_clean(candidate)
    if args.dry_run:
        prompts = candidate.select(names)
        calls = len(models) * len(prompts) * args.draws
        print(
            f"{candidate.id}: {len(prompts)} prompt(s) x {len(models)} model(s) x {args.draws} draws "
            f"= {calls} model calls + up to {calls} judge calls ({judge})"
        )
        print(f"models: {', '.join(models)}")
        return 0
    service = compose.screen_service(judge, args.effort)
    plan = service.plan(candidate, models, args.draws, args.workers, names)
    print(f"screening {candidate.id}: {plan.calls} model calls on {', '.join(plan.models)}", flush=True)
    report, run_dir = service.run(candidate, plan)
    print(render_summary(report, run_dir.name))
    print(f"draws: {run_dir / 'draws.jsonl'}")
    return 0


def _remote(args: argparse.Namespace) -> int:
    sets = compose.model_sets()
    candidate = compose.candidates().load(args.id)
    _require_clean(candidate)
    names = frozenset(n.strip() for n in args.prompts.split(",") if n.strip()) or None
    plan = make_plan(candidate, sets.resolve(args.models), args.draws, 1, names)
    effort = None if args.effort == "default" else args.effort
    print(
        f"{candidate.id}: {len(plan.prompts)} prompt(s) x {len(plan.models)} model(s) x {plan.draws} draws "
        f"= {plan.calls} model calls + up to {plan.calls} judge calls on Kaggle (private task), effort {args.effort}"
    )
    print(f"models: {', '.join(plan.models)}", flush=True)
    if args.dry_run:
        return 0
    report, run_dir = compose.remote_service().run(candidate, plan, effort)
    print(render_summary(report, run_dir.name))
    print(f"draws: {run_dir / 'draws.jsonl'}")
    return 0


def _require_clean(candidate: Candidate) -> None:
    if any(f.severity is Severity.ERROR for f in lint(candidate)):
        raise ValueError(f"{candidate.id} has lint errors; run `python -m hfe26 lint {candidate.id}`")


def _report(args: argparse.Namespace) -> int:
    print(render_summary(load_report(args.run_dir), args.run_dir.name))
    return 0

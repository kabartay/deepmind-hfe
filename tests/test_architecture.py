"""The layer rule (docs/ARCHITECTURE.md), checked on imports.

domain <- application <- adapters <- interfaces; the domain uses the standard library only; the
package imports only the standard library and requirements.txt.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYERS = ["domain", "application", "adapters", "interfaces"]
RUNTIME_THIRD_PARTY = {"yaml", "PIL"}


def imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text())
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module)
    return found


def files(package: str) -> list[Path]:
    return sorted((ROOT / package).rglob("*.py"))


def test_layers_only_import_inward() -> None:
    for i, layer in enumerate(LAYERS):
        outer = {f"hfe26.{name}" for name in LAYERS[i + 1 :]}
        for path in files(f"hfe26/{layer}"):
            bad = {m for m in imports(path) if any(m == o or m.startswith(o + ".") for o in outer)}
            assert not bad, f"{path.relative_to(ROOT)} imports outer layers {bad}"


def test_domain_is_pure() -> None:
    for path in files("hfe26/domain"):
        third = {m.split(".")[0] for m in imports(path)} - set(sys.stdlib_module_names) - {"hfe26"}
        assert not third, f"{path.relative_to(ROOT)} imports {third}"


def test_package_imports_only_runtime_dependencies() -> None:
    allowed = set(sys.stdlib_module_names) | RUNTIME_THIRD_PARTY | {"hfe26"}
    for path in files("hfe26"):
        top = {m.split(".")[0] for m in imports(path)}
        assert top <= allowed, f"{path.relative_to(ROOT)} imports {top - allowed} (not in requirements.txt)"


def test_every_source_file_has_spdx_header() -> None:
    for path in files("hfe26"):
        assert path.read_text().startswith("# SPDX-License-Identifier: Apache-2.0"), path

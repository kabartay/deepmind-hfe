# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""README images: valid SVG, current on disk, and counts that match the recorded totals."""

from pathlib import Path
from xml.etree import ElementTree

import pytest

from scripts import readme_assets

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", sorted(readme_assets.render()))
def test_committed_image_is_current_and_parses(name: str) -> None:
    text = readme_assets.render()[name]
    ElementTree.fromstring(text)
    assert (ROOT / readme_assets.OUT_DIR / name).read_text(encoding="utf-8") == text


def test_counts_match_design_totals() -> None:
    totals = {
        title: (sum(f.correct for f in families), sum(f.graded for f in families))
        for title, families in readme_assets.GROUPS
    }
    assert totals == {"Scripted drawings": (141, 144), "Text": (29, 29), "Real photos": (52, 72)}


def test_every_family_has_a_candidate_folder() -> None:
    names = {f.name for _, families in readme_assets.GROUPS for f in families}
    folders = {p.parent.name for p in (ROOT / "candidates").glob("*/candidate.yaml")} - {"_template"}
    assert names - {"_local-check"} == folders - {"_local-check"}


def test_main_writes_all_images(tmp_path: Path) -> None:
    assert readme_assets.main(["--out", str(tmp_path)]) == 0
    assert {p.name for p in tmp_path.iterdir()} == set(readme_assets.render())

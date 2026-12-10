import hashlib
import io
import json
import math
from pathlib import Path

import pytest

from scripts import draw as cli
from scripts.drawings import geometry, pointer, rings, strings

KITES = strings.StringsSpec(
    strings.Scene.KITES, ("Anna", "Ben", "Mia", "Leo"), ("red", "blue", "green", "yellow"), "red"
)


def digest(image: object) -> str:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")  # type: ignore[attr-defined]
    return hashlib.sha256(buffer.getvalue()).hexdigest()


class TestGeometry:
    def test_crossing_of_an_x(self) -> None:
        a = [(0.0, float(i)) for i in range(11)]
        assert geometry.crossings([(-5.0, 0.0), (5.0, 10.0)], [(5.0, 0.0), (-5.0, 10.0)]) == [(0.0, 5.0)]
        assert len(geometry.crossings(a, [(-5.0, 2.5), (5.0, 2.5)])) == 1
        assert geometry.crossings(a, [(1.0, 0.0), (1.0, 10.0)]) == []

    def test_close_run_and_angle(self) -> None:
        a = [(0.0, float(i)) for i in range(101)]
        parallel = [(3.0, float(i)) for i in range(101)]
        assert geometry.longest_close_run(a, parallel, 5) == pytest.approx(100)
        assert geometry.longest_close_run(a, [(50.0, float(i)) for i in range(101)], 5) == 0
        assert geometry.crossing_angle(
            [(0.0, 0.0), (0.0, 10.0)], [(-5.0, 5.0), (5.0, 5.0)], (0.0, 5.0)
        ) == pytest.approx(90)

    def test_nearest_with_radius(self) -> None:
        line = [(0.0, float(i)) for i in range(10)]
        assert geometry.nearest((3.0, 4.0), line) == pytest.approx(3)
        assert math.isinf(geometry.nearest((3.0, 40.0), line, radius=5))


class TestStrings:
    def test_reproducible_and_key_matches_permutation(self) -> None:
        a, b = strings.draw(KITES, 1), strings.draw(KITES, 1)
        assert digest(a.image) == digest(b.image) and a.answer == b.answer and a.seed == b.seed
        tied, lines, anchors, _, _ = strings.layout(KITES, a.seed)
        holder = tied.index(KITES.colours.index("red"))
        assert a.answer == KITES.names[holder]
        assert lines[holder][-1] == pytest.approx(anchors[KITES.colours.index("red")])
        assert abs(holder - KITES.colours.index("red")) >= 2

    def test_checks_hold(self) -> None:
        d = strings.draw(KITES, 5)
        assert d.checks["crossings_on_target"] >= 3
        assert d.checks["min_crossing_deg"] >= strings.MIN_CROSSING_DEG
        assert d.checks["longest_side_by_side_px"] <= strings.MAX_CLOSE_RUN_PX

    def test_bad_spec(self) -> None:
        with pytest.raises(ValueError):
            strings.StringsSpec(strings.Scene.KITES, ("A", "B", "C"), ("red", "blue", "green"), "pink")


class TestRings:
    def test_count_is_answer_and_pairs_legible(self) -> None:
        spec = rings.RingsSpec(9, min_overlapping=6)
        d = rings.draw(spec, 3)
        circles, _, _ = rings.layout(spec, d.seed)
        assert d.answer == "9" and len(circles) == 9
        assert all(rings._pair_ok(a, b)[0] for i, a in enumerate(circles) for b in circles[i + 1 :])
        assert d.checks["rings_crossing_another"] >= 6
        assert digest(d.image) == digest(rings.draw(spec, 3).image)


class TestPointer:
    def test_arrow_ends_on_target_inside_row(self) -> None:
        spec = pointer.PointerSpec(("2", "4", "6", "8", "10", "12", "14"))
        d = pointer.draw(spec, 4)
        target, note, curve, checks, _ = pointer.layout(spec, d.seed)
        xs = pointer._house_x(len(spec.numbers))
        assert d.answer == spec.numbers[target] and 0 < target < len(xs) - 1
        assert curve[-1][0] == pytest.approx(xs[target])
        assert checks["arrow_hangs_over"] != d.answer and abs(target - note) >= 2


def test_cli_writes_image_and_prints_key(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "x.png"
    assert cli.main(["rings", "--count", "5", "--seed", "2", "--out", str(out)]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert out.is_file() and printed["answer"] == "5" and "--count 5" in printed["command"]
    assert cli.main(["rings", "--count", "50", "--out", str(out)]) == 2


class TestBraid:
    SPEC = strings.StringsSpec(
        strings.Scene.KITES,
        ("Anna", "Ben", "Mia", "Leo", "Sara", "Tom"),
        ("red", "blue", "green", "yellow", "purple", "orange"),
        "blue",
        min_crossings=5,
        min_total=12,
        braid_levels=8,
    )

    def test_key_from_lanes_and_dense(self) -> None:
        d = strings.draw(self.SPEC, 2000)
        tied, lines, anchors, checks, _ = strings.layout(self.SPEC, d.seed)
        holder = tied.index(1)
        assert d.answer == self.SPEC.names[holder] and abs(holder - 1) >= 2
        assert lines[holder][-1] == pytest.approx(anchors[1])
        assert sorted(tied) == list(range(6))
        assert checks["crossings_total"] >= 12 and checks["crossings_on_target"] >= 5
        assert checks["min_crossing_deg"] >= strings.MIN_CROSSING_DEG
        assert checks["longest_side_by_side_px"] <= strings.BRAID_MAX_CLOSE_RUN_PX


class TestPost:
    SPEC = strings.StringsSpec(
        strings.Scene.KITES,
        ("Anna", "Ben", "Mia", "Leo", "Sara"),
        ("red", "blue", "green", "yellow", "purple", "orange"),
        "blue",
        min_crossings=4,
        min_total=10,
        braid_levels=7,
        post=True,
    )

    def test_target_string_ends_at_the_post(self) -> None:
        d = strings.draw(self.SPEC, 1000)
        tied, _, _, _, _ = strings.layout(self.SPEC, d.seed)
        held_by = d.checks["held_by"]
        assert d.answer == strings.NOBODY
        assert isinstance(held_by, list) and held_by[1] == strings.NOBODY
        assert [n for n in held_by if n != strings.NOBODY] != [] and sorted(tied) == list(range(6))
        assert sorted(n for n in held_by if n != strings.NOBODY) == sorted(self.SPEC.names)

    def test_post_needs_one_name_fewer(self) -> None:
        with pytest.raises(ValueError):
            strings.StringsSpec(strings.Scene.KITES, ("A", "B", "C"), ("red", "blue", "green"), "red", post=True)


def test_committed_balloon_image_rebuilds_byte_for_byte(tmp_path: Path) -> None:
    """Generator changes must not silently alter images already screened (candidates/kite-strings/v2.png)."""
    committed = Path(__file__).resolve().parents[1] / "candidates" / "kite-strings" / "v2.png"
    out = tmp_path / "v2.png"
    args = ["strings", "--scene", "balloons", "--names", "Lily,Sam,Nora,Jack", "--colours", "yellow,red,blue,green"]
    assert cli.main([*args, "--target", "blue", "--seed", "3000", "--out", str(out)]) == 0
    assert out.read_bytes() == committed.read_bytes()


class TestImportPhoto:
    def test_strips_metadata_turns_upright_and_caps_size(self, tmp_path: Path) -> None:
        from PIL import Image

        from scripts.import_photo import import_photo

        src = tmp_path / "IMG.jpg"
        exif = Image.Exif()
        exif[0x0112] = 6  # orientation: rotate 90 degrees clockwise to view
        exif[0x010F] = "PhoneMaker"
        Image.new("RGB", (3000, 1000), (200, 50, 50)).save(src, exif=exif.tobytes())
        out = tmp_path / "cand" / "seed.jpg"
        assert import_photo(src, out) == (800, 2400)
        with Image.open(out) as img:
            assert img.size == (800, 2400)
            assert not img.getexif()
            assert "exif" not in img.info

    def test_rejects_non_jpeg_output(self, tmp_path: Path) -> None:
        from scripts.import_photo import import_photo

        with pytest.raises(ValueError, match=r"\.jpg"):
            import_photo(tmp_path / "a.jpg", tmp_path / "a.png")

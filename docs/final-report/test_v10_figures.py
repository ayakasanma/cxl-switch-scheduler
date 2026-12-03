"""Unit and integrity tests for v10 figure, LaTeX table, and manifest generation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from statistics import mean

import pytest

import generate_v10_figures as fig10


STEMS = (
    "request-delay-v10",
    "trained-bursts-v10",
    "matched-share-v10",
    "multihost-v10",
    "hardware-pareto-v10",
)
MANIFEST_STEMS = ("switch-datapath-v10", *STEMS)


@pytest.fixture(scope="module")
def evidence() -> dict:
    return fig10.collect()


def test_pinned_hashes_e4b_and_stage2_rtl_parity(evidence: dict) -> None:
    for rel, expected in fig10.PINS.items():
        assert fig10.sha(fig10.ROOT / rel) == expected

    summary = evidence["summary"]
    assert summary["e1"]["holdout_match"]["matched_rows"] == 300
    assert (
        summary["e1"]["holdout_match"]["sha256"]
        == fig10.PINS[".setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json"]
    )

    e4b_groups = evidence["e4b_groups"]
    assert len(e4b_groups) == 15
    assert [
        round(mean(r["sparse_p99"] for r in e4b_groups[("per-host", "random", pol)]), 2)
        for pol in fig10.E1B_POLICIES
    ] == [42.20, 29.10, 28.10, 27.55, 21.45]
    assert [
        round(mean(r["sparse_p99"] for r in e4b_groups[("per-host", "synchronized", pol)]), 2)
        for pol in fig10.E1B_POLICIES
    ] == [274.50, 142.45, 145.05, 145.00, 140.45]
    assert [
        round(mean(r["sparse_p99"] for r in e4b_groups[("fixed-total", "random", pol)]), 2)
        for pol in fig10.E1B_POLICIES
    ] == [13.55, 14.45, 5.75, 5.60, 4.30]


def test_hardware_matrix_e3a_and_e3b_stage1_stage2(evidence: dict) -> None:
    hw = evidence["hw"]
    assert set(hw) == set(fig10.HW_TABLE_ORDER)

    assert round(hw["RR1 (E3a)"]["area"][4], 3) == 78993.040
    assert round(hw["RR1 (E3a)"]["area"][8], 3) == 158196.256
    assert round(hw["RR1 (E3a)"]["area"][16], 3) == 316550.844
    assert round(hw["RR1 (E3a)"]["setup"][16], 6) == 18.763906

    assert round(hw["CGOF (2:1, RR) Stg. 1"]["area"][4], 3) == 108744.408
    assert round(hw["CGOF (2:1, RR) Stg. 1"]["area"][16], 3) == 431816.841
    assert round(hw["CGOF (2:1, RR) Stg. 1"]["setup"][16], 6) == 12.648627

    assert round(hw["CGOF (2:1, RR) Stg. 2"]["area"][4], 3) == 84627.666
    assert round(hw["CGOF (2:1, RR) Stg. 2"]["area"][8], 3) == 168456.812
    assert round(hw["CGOF (2:1, RR) Stg. 2"]["area"][16], 3) == 336313.336
    assert round(hw["CGOF (2:1, RR) Stg. 2"]["setup"][4], 6) == 17.470480
    assert round(hw["CGOF (2:1, RR) Stg. 2"]["setup"][8], 6) == 15.166534
    assert round(hw["CGOF (2:1, RR) Stg. 2"]["setup"][16], 6) == 12.647971

    for n in (4, 8, 16):
        pct = 100.0 * (hw["CGOF (2:1, RR) Stg. 2"]["area"][n] - hw["CGOF (2:1, RR) Stg. 1"]["area"][n]) / hw["CGOF (2:1, RR) Stg. 1"]["area"][n]
        assert -22.25 < pct < -22.05

    assert hw["RR1 (E3a)"]["power"] is None
    assert hw["CGOF (2:1, RR) Stg. 2"]["power"] is None
    assert hw["CGOF (2:1, OF)"]["power"] == (3.461, 3.463)
    assert hw["RR10"]["power"] == (2.559, 2.561)


def test_generated_tex_matches_and_has_no_middle_dot(evidence: dict) -> None:
    tex_generated = fig10.make_tex(evidence)
    tex_disk = fig10.TEX.read_text(encoding="utf-8")
    assert tex_generated == tex_disk
    assert "\u00b7" not in tex_disk
    assert "\r" not in tex_disk
    assert r"\newcommand{\VTenEtwoTable}" in tex_disk
    assert r"\newcommand{\VTenMultihostTable}" in tex_disk
    assert r"\newcommand{\VTenHardwareTable}" in tex_disk
    assert r"CGOF (2:1, RR) & 12.30 / 6.05$^\dagger$ & 27.00 / 7.00 & -- \\" in tex_disk
    assert r"Arrival pattern per 1{,}024-cycle block & Main & RR10 & RR1 & CGOF (1:1, OF) & CGOF (2:1, OF) \\" in tex_disk
    assert "42.20 / 15.10" in tex_disk
    assert "21.45 / 9.75" in tex_disk
    assert r"\multicolumn{3}{c}{Worst setup slack (ns)}" in tex_disk


def test_v10_outputs_and_manifest_on_disk() -> None:
    manifest = json.loads(fig10.MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "cxl-v10-figures/1"
    assert manifest["status"] == "PASS"
    assert manifest["generator"]["sha256"] == fig10.sha(Path(fig10.__file__))
    assert manifest["inputs"] == fig10.PINS
    assert "\u00b7" not in json.dumps(manifest)

    expected_outputs = {
        *[f"docs/final-report/generated/figures/v10/{stem}.{ext}" for stem in MANIFEST_STEMS for ext in ("pdf", "png")],
        "docs/final-report/generated/v10_results.tex",
    }
    assert set(manifest["outputs"]) == expected_outputs
    for rel, recorded_sha in manifest["outputs"].items():
        path = fig10.ROOT / rel
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == recorded_sha
        if rel.endswith(".pdf"):
            assert path.read_bytes().startswith(b"%PDF-")
        elif rel.endswith(".png"):
            assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_render_to_isolated_tmp_path(evidence: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fig10, "OUT", tmp_path)
    fig10.style()
    fig10.plot_request_delay(evidence)
    fig10.plot_trained_bursts(evidence)
    fig10.plot_matched_share(evidence)
    fig10.plot_multihost(evidence)
    fig10.plot_hardware_pareto(evidence)

    pdfs = sorted(tmp_path.glob("*.pdf"))
    pngs = sorted(tmp_path.glob("*.png"))
    assert [p.stem for p in pdfs] == sorted(STEMS)
    assert [p.stem for p in pngs] == sorted(STEMS)
    assert all(p.read_bytes().startswith(b"%PDF-") for p in pdfs)
    assert all(p.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for p in pngs)

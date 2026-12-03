"""Unit and integrity tests for v9 figure, LaTeX table, and manifest generation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import generate_v9_figures as fig9


STEMS = ("request-delay-v9", "trained-bursts-v9", "matched-share-v9", "multihost-v9")


@pytest.fixture(scope="module")
def evidence() -> dict:
    return fig9.collect()


def test_pinned_hashes_calibration_and_holdout(evidence: dict) -> None:
    for rel, expected in fig9.PINS.items():
        assert fig9.sha(fig9.ROOT / rel) == expected

    summary = evidence["summary"]
    assert summary["e1"]["holdout_match"]["matched_rows"] == 300
    assert (
        summary["e1"]["holdout_match"]["sha256"]
        == fig9.PINS[".setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json"]
    )
    cal = summary["e2"]["saturated_calibration"]
    assert set(cal) == set(fig9.CALIBRATED_POLICIES)
    for pol in fig9.CALIBRATED_POLICIES:
        assert cal[pol]["active_fires"] == [3000, 6000, 6000, 6000]
        assert cal[pol]["total"] == 21000


def test_seed529_and_trained_metrics(evidence: dict) -> None:
    ex = evidence["latency_example"]
    for stage, (exp_mean, exp_p99) in zip(fig9.DELAY_STAGES, ((3.50, 7), (2.54, 4), (6.04, 11))):
        assert ex[stage]["count"] == 2400
        assert ex[stage]["mean"] == exp_mean
        assert ex[stage]["p99"] == exp_p99

    trained = evidence["trained"]
    means = {
        pol: (sum(r[0] for r in rows) / len(rows), sum(r[1] for r in rows) / len(rows))
        for pol, rows in trained.items()
    }
    assert means == {
        "Main": (21.05, 11.00),
        "RR10": (17.70, 17.00),
        "RR1": (16.65, 3.05),
        "CGOF (2:1)": (12.35, 5.10),
    }


def test_p1_sparse_e1_and_e2_metrics(evidence: dict) -> None:
    p1 = evidence["p1_sparse"]
    assert p1["Main_10_10"] == (13.00, 13.50)
    assert p1["Class_6_1"] == (3.25, 9.65)
    assert p1["WRR_1_2_2_2"] == (5.50, 8.20)
    assert p1["IWRR_1_2_2_2"] == (5.45, 8.20)
    assert p1["CGOF_1_2_2_2_OF"] == (3.45, 9.20)
    assert p1["CGOF_1_2_2_2_RR"] == (3.70, 9.40)
    assert p1["CGOF_2_4_4_4_OF"] == (4.35, 11.00)
    assert p1["CGOF_5_10_10_10_OF"] == (7.90, 12.00)

    deltas = evidence["e1a_deltas"]
    assert sum(deltas[("per-host", "random")]) / 20 == -7.65
    assert sum(deltas[("per-host", "synchronized")]) / 20 == -2.00
    assert sum(deltas[("fixed-total", "random")]) / 20 == -10.15

    sweep = evidence["e1b_sweep"]
    assert [sweep[str(s)]["policies"]["CGOF (2:1)"]["sparse_p99"]["mean"] for s in (1, 4, 8, 15)] == [
        21.45, 43.20, 80.65, 140.45
    ]
    assert [sweep[str(s)]["policies"]["Main"]["sparse_p99"]["mean"] for s in (1, 4, 8, 15)] == [
        42.20, 80.00, 154.15, 274.50
    ]


def test_generated_tex_matches_summary_and_has_no_middle_dot(evidence: dict) -> None:
    tex_generated = fig9.make_tex(evidence)
    tex_disk = fig9.TEX.read_text(encoding="utf-8")
    assert tex_generated == tex_disk
    assert "\u00b7" not in tex_disk
    assert r"\newcommand{\VNineEtwoTable}" in tex_disk
    assert r"\newcommand{\VNineMultihostTable}" in tex_disk

    # Verify every row in both LaTeX tables against summary.json
    e2_arms = evidence["e2_arms"]
    for label, key in fig9.E2_TABLE_ROWS:
        cells = [label]
        for arm_name in ("independent_bursts", "synchronized_bursts", "independent_bursts_ready090"):
            pols = e2_arms[arm_name]["policies"]
            if key not in pols:
                cells.append("--")
            else:
                m = pols[key]
                cells.append(f"{m['sparse_p99']['mean']:.2f} / {m['heavy_max_wall_gap']['mean']:.2f}")
        expected_row = " & ".join(cells) + r" \\"
        assert expected_row in tex_disk

    e1a = evidence["summary"]["e1"]["e1a_drain_sensitivity"]
    for label, wk_key in fig9.MULTIHOST_TABLE_ROWS:
        pols = e1a[wk_key]["continued_p090"]["policies"]
        cells = [label]
        for pol in fig9.E1B_POLICIES:
            m = pols[pol]
            cells.append(f"{m['sparse_p99']['mean']:.2f} ({m['heavy_max_gap']['mean']:.2f})")
        expected_row = " & ".join(cells) + r" \\"
        assert expected_row in tex_disk


def test_v9_outputs_and_manifest_on_disk() -> None:
    manifest = json.loads(fig9.MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "cxl-v9-figures/1"
    assert manifest["status"] == "PASS"
    assert manifest["generator"]["sha256"] == fig9.sha(Path(fig9.__file__))
    assert manifest["inputs"] == fig9.PINS
    assert "\u00b7" not in json.dumps(manifest)

    expected_outputs = {
        *[f"docs/final-report/generated/figures/v9/{stem}.{ext}" for stem in STEMS for ext in ("pdf", "png")],
        "docs/final-report/generated/v9_results.tex",
    }
    assert set(manifest["outputs"]) == expected_outputs
    for rel, recorded_sha in manifest["outputs"].items():
        path = fig9.ROOT / rel
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == recorded_sha
        if rel.endswith(".pdf"):
            assert path.read_bytes().startswith(b"%PDF-")
        elif rel.endswith(".png"):
            assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_render_to_isolated_tmp_path(evidence: dict, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fig9, "OUT", tmp_path)
    fig9.style()
    fig9.plot_request_delay(evidence)
    fig9.plot_trained_bursts(evidence)
    fig9.plot_matched_share(evidence)
    fig9.plot_multihost(evidence)

    pdfs = sorted(tmp_path.glob("*.pdf"))
    pngs = sorted(tmp_path.glob("*.png"))
    assert [p.stem for p in pdfs] == sorted(STEMS)
    assert [p.stem for p in pngs] == sorted(STEMS)
    assert all(p.read_bytes().startswith(b"%PDF-") for p in pdfs)
    assert all(p.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for p in pngs)

#!/usr/bin/env python3
"""Unit and reproducibility checks for V11 N=16 reference benchmarks and Stage A outputs."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import run_v11_n16_benchmarks_model as m  # noqa: E402

ARTIFACT_DIR = ROOT / "artifacts/implementation/v11-n16-rtl-20261129"


def _row_map(summary_rows: list[dict]) -> dict[tuple[str, str], dict]:
    return {(r["config_id"], r["policy"]): r for r in summary_rows}


def test_spec_inventory() -> None:
    specs = m.build_specs()
    assert len(specs) == 21
    assert sum(1 for s in specs if s.benchmark == "B1") == 4
    assert sum(1 for s in specs if s.benchmark == "B2") == 5
    assert sum(1 for s in specs if s.benchmark == "B3") == 12
    assert len(m.RTL_POLICIES) == 5
    assert len(m.FULL_SEEDS) == 20


def test_deterministic_session_repeatability() -> None:
    spec_b2 = m.SPECS_BY_ID["B2_H4_T300"]
    r1 = m.run_single_model(spec_b2, "CGOF (2:1, OF)", 101)
    r2 = m.run_single_model(spec_b2, "CGOF (2:1, OF)", 101)
    assert r1 == r2
    assert r1["ws"] > 0.0

    spec_b1 = m.SPECS_BY_ID["B1_H8"]
    b1_res = m.run_single_model(spec_b1, "CGOF (2:1, OF)", 101)
    assert b1_res["cls_consistent"] is True


def test_repro_6seeds_matches_exploration_anchors() -> None:
    repro_path = ARTIFACT_DIR / "repro-6seeds-model.json"
    assert repro_path.exists(), f"Missing {repro_path}"
    data = json.loads(repro_path.read_text(encoding="utf-8"))
    assert data["n_runs"] == 21 * 6 * 6
    rows = _row_map(data["summary"])

    # Bench 1 anchor values (6 seeds 101..106)
    expected_b1_fct = {
        ("B1_H1", "RR1"): 18.01,
        ("B1_H2", "RR1"): 26.00,
        ("B1_H4", "RR1"): 42.09,
        ("B1_H8", "RR1"): 73.25,
        ("B1_H1", "CGOF (2:1, OF)"): 13.44,
        ("B1_H2", "CGOF (2:1, OF)"): 16.80,
        ("B1_H4", "CGOF (2:1, OF)"): 24.24,
        ("B1_H8", "CGOF (2:1, OF)"): 38.48,
        ("B1_H8", "CGOF (2:1, RR)"): 38.87,
        ("B1_H8", "Main"): 15.26,
        ("B1_H8", "RR10"): 52.59,
    }
    for key, exp in expected_b1_fct.items():
        assert round(rows[key]["fct_mean"], 2) == exp, (key, rows[key]["fct_mean"], exp)
        assert rows[key]["cls_consistent_all"] is True

    # Bench 2 T_comp=300 Stage 2 OF vs RR divergence anchor
    b2_of = rows[("B2_H4_T300", "CGOF (2:1, OF)")]
    b2_rr = rows[("B2_H4_T300", "CGOF (2:1, RR)")]
    assert round(b2_of["fct_mean"], 2) == 35.83
    assert round(b2_rr["fct_mean"], 2) == 55.21
    assert round(b2_of["sp_bursts"], 1) == 713.8
    assert round(b2_rr["sp_bursts"], 1) == 673.5
    assert round(b2_of["ws"], 3) == 11.707
    assert round(b2_rr["ws"], 3) == 11.102

    # Bench 3 SLO threshold anchors (Sp P99 <= 40.0, FCT P99 <= 48.0)
    rr1_040 = rows[("B3_L040", "RR1")]
    rr1_045 = rows[("B3_L045", "RR1")]
    of_085 = rows[("B3_L085", "CGOF (2:1, OF)")]
    rr_085 = rows[("B3_L085", "CGOF (2:1, RR)")]
    assert (round(rr1_040["sp_p99"], 2), round(rr1_040["fct_p99"], 2)) == (36.83, 46.17)
    assert rr1_040["slo_mean_pass"] is True
    assert (round(rr1_045["sp_p99"], 2), round(rr1_045["fct_p99"], 2)) == (40.00, 51.50)
    assert rr1_045["slo_mean_pass"] is False
    assert (round(of_085["sp_p99"], 2), round(of_085["fct_p99"], 2)) == (36.50, 42.83)
    assert of_085["slo_mean_pass"] is True
    assert (round(rr_085["sp_p99"], 2), round(rr_085["fct_p99"], 2)) == (36.83, 44.83)
    assert rr_085["slo_mean_pass"] is True


def test_full_20seeds_artifacts_and_scaling() -> None:
    model_path = ARTIFACT_DIR / "model-20seeds.json"
    summary_path = ARTIFACT_DIR / "model-summary.json"
    csv_path = ARTIFACT_DIR / "model-summary.csv"
    traces_path = ARTIFACT_DIR / "model-traces.json"
    for p in (model_path, summary_path, csv_path, traces_path):
        assert p.exists(), f"Missing {p}"

    full = json.loads(model_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    traces = json.loads(traces_path.read_text(encoding="utf-8"))
    assert full["n_runs"] == 21 * 6 * 20
    assert len(full["records"]) == 2520
    assert len(summary["summary"]) == 21 * 6
    assert len(traces["traces"]) == 11

    rows = _row_map(summary["summary"])
    assert rows[("B1_H8", "RR1")]["fct_mean"] > rows[("B1_H8", "CGOF (2:1, OF)")]["fct_mean"]
    assert rows[("B1_H8", "CGOF (2:1, OF)")]["fct_speedup_vs_rr1"] > 1.75
    assert rows[("B2_H8_T300", "CGOF (2:1, OF)")]["sp_bursts"] > rows[("B2_H8_T300", "RR1")]["sp_bursts"]


def test_full_20seeds_rtl_manifest_and_bit_exact_parity() -> None:
    manifest_path = ARTIFACT_DIR / "rtl-20seeds-manifest.json"
    rtl_summary_path = ARTIFACT_DIR / "rtl-summary.json"
    rtl_csv_path = ARTIFACT_DIR / "rtl-summary.csv"
    rtl_traces_path = ARTIFACT_DIR / "rtl-traces.json"
    comp_md_path = ARTIFACT_DIR / "rtl-vs-model-comparison.md"
    model_summary_path = ARTIFACT_DIR / "model-summary.json"
    model_traces_path = ARTIFACT_DIR / "model-traces.json"
    for p in (
        manifest_path,
        rtl_summary_path,
        rtl_csv_path,
        rtl_traces_path,
        comp_md_path,
        model_summary_path,
        model_traces_path,
    ):
        assert p.exists(), f"Missing {p}"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sm = manifest["summary"]
    assert manifest["status"] == "PASS"
    assert manifest["evidence_kind"] == "RTL_SIM"
    assert (sm["lint_passed"], sm["lint_total"]) == (5, 5)
    assert (sm["builds_passed"], sm["builds_total"]) == (5, 5)
    assert (sm["runs_passed"], sm["runs_total"]) == (2100, 2100)
    assert sm["bit_exact_holdout_matches"] == 2100
    assert (sm["trace_exact_matches"], sm["trace_total"]) == (11, 11)
    assert (sm["stage2_runs_passed"], sm["stage2_runs_total"]) == (420, 420)
    assert sm["stage2_zero_ts_checks_total"] == 4152381

    rtl_rows = _row_map(json.loads(rtl_summary_path.read_text(encoding="utf-8"))["summary"])
    model_rows = _row_map(json.loads(model_summary_path.read_text(encoding="utf-8"))["summary"])
    assert len(rtl_rows) == 21 * 5
    for key, r_row in rtl_rows.items():
        m_row = model_rows[key]
        for field, val in r_row.items():
            if isinstance(val, (int, bool)) or val is None:
                assert m_row[field] == val, (key, field, val, m_row[field])
            elif isinstance(val, float):
                assert abs(val - float(m_row[field])) <= 1e-12, (key, field, val, m_row[field])

    rtl_traces = json.loads(rtl_traces_path.read_text(encoding="utf-8"))["traces"]
    model_traces = json.loads(model_traces_path.read_text(encoding="utf-8"))["traces"]
    assert len(rtl_traces) == len(model_traces) == 11
    rtl_tr_map = {(t["config_id"], t["policy"], t["seed"]): t["events"] for t in rtl_traces}
    model_tr_map = {(t["config_id"], t["policy"], t["seed"]): t["events"] for t in model_traces}
    assert rtl_tr_map == model_tr_map

    comp_raw = comp_md_path.read_bytes()
    assert comp_raw.count(b"\r") == 0
    assert "\u00b7" not in comp_raw.decode("utf-8")

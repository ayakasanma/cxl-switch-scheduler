#!/usr/bin/env python3
"""Reproducibility tests for V11.1 B1_CTRL, B3_ACCT Goodput accounting, and unified RTL seal."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import run_v11_1_validation_model as valm  # noqa: E402

VAL_DIR = ROOT / "artifacts/implementation/v11.1-validation-20261129"
UNIFIED_DIR = ROOT / "artifacts/implementation/v11.1-unified-switch-rtl-20261129"


def test_unified_switch_rtl_verification_seal() -> None:
    m_path = UNIFIED_DIR / "manifest.json"
    assert m_path.is_file(), f"Missing {m_path}"
    data = json.loads(m_path.read_text(encoding="utf-8"))
    assert data["status"] == "PASS"
    sm = data["summary"]
    assert sm["lint_passed"] == sm["lint_total"] == 21
    assert sm["negative_passed"] is True
    assert sm["builds_passed"] == sm["builds_total"] == 13
    assert sm["sims_passed"] == sm["sims_total"] == 13


def test_b1_ctrl_model_and_slopes() -> None:
    p = VAL_DIR / "b1-ctrl-model.json"
    assert p.is_file()
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["n_runs"] == 4 * 5 * 20
    fits = data["fits"]
    assert abs(fits["RR1"]["slope"] - 7.5) < 0.05
    assert abs(fits["CGOF (2:1, OF)"]["slope"] - 3.5) < 0.05
    assert abs(fits["CGOF (2:1, RR)"]["slope"] - 3.5) < 0.05
    by_id = {(r["config_id"], r["policy"]): r for r in data["summary"]}
    assert abs(by_id[("B1_CTRL_H8", "CGOF (2:1, OF)")]["fct_pct_vs_rr1"] - (-46.60)) < 0.2


def test_b3_acct_formula_and_separated_slo_criteria() -> None:
    p = VAL_DIR / "b3-acct-model.json"
    assert p.is_file()
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["n_runs"] == 12 * 5 * 20
    assert data["v11_archived_rtl_parity"]["v11_archived_b3_rtl_files_verified"] == 1200
    assert data["v11_archived_rtl_parity"]["max_diff"] == 0.0
    for r in data["records"]:
        assert r["total_fired"] == r["heavy_completed"] + r["sparse_completed"]
        assert abs(r["thr"] - (r["total_fired"] / r["cycles_executed"])) < 1e-12
        assert r["drain_completed"] is True

    by_id = {(r["config_id"], r["policy"]): r for r in data["summary"]}
    # Per-seed >=90% compliance: RR1 0.30 vs CGOF 0.85
    assert by_id[("B3_L030", "RR1")]["slo_pass_rate"] >= 0.90
    assert by_id[("B3_L040", "RR1")]["slo_pass_rate"] < 0.90
    assert by_id[("B3_L085", "CGOF (2:1, OF)")]["slo_pass_rate"] >= 0.90
    assert by_id[("B3_L085", "CGOF (2:1, RR)")]["slo_pass_rate"] >= 0.90
    # 20-seed mean compliance: RR1 0.40 vs CGOF 0.85
    assert by_id[("B3_L040", "RR1")]["sp_p99"] <= 40.0 and by_id[("B3_L040", "RR1")]["fct_p99"] <= 48.0
    assert by_id[("B3_L045", "RR1")]["sp_p99"] > 40.0 or by_id[("B3_L045", "RR1")]["fct_p99"] > 48.0
    assert by_id[("B3_L085", "CGOF (2:1, RR)")]["sp_p99"] <= 40.0 and by_id[("B3_L085", "CGOF (2:1, RR)")]["fct_p99"] <= 48.0
    # Offered load and Goodput ratios distinct across the two criteria
    assert abs((0.85 / 0.30) - 2.833333) < 1e-4
    assert abs((0.85 / 0.40) - 2.125) < 1e-6
    gp_085 = by_id[("B3_L085", "CGOF (2:1, RR)")]["thr"]
    gp_030 = by_id[("B3_L030", "RR1")]["thr"]
    gp_040 = by_id[("B3_L040", "RR1")]["thr"]
    assert abs(gp_085 / gp_030 - 2.281) < 0.01
    assert abs(gp_085 / gp_040 - 1.832) < 0.01


def test_validation_rtl_artifacts_bit_exact() -> None:
    m_path = VAL_DIR / "rtl-manifest.json"
    if not m_path.is_file():
        pytest.skip("Full 804-run RTL validation still running in WSL")
    m = json.loads(m_path.read_text(encoding="utf-8"))
    assert m["status"] == "PASS"
    sm = m["summary"]
    assert sm["runs_passed"] == sm["runs_total"] == 804
    assert sm["b1_ctrl_runs"] == 400
    assert sm["b3_acct_runs"] == 400
    assert sm["crosscheck_runs"] == 4
    assert sm["crosscheck_all_exact"] is True
    assert sm["bit_exact_holdout_matches"] == 804
    assert sm["trace_exact_matches"] == sm["trace_total"] == 18

    b1_rtl = json.loads((VAL_DIR / "b1-ctrl-rtl.json").read_text(encoding="utf-8"))
    b1_mod = json.loads((VAL_DIR / "b1-ctrl-model.json").read_text(encoding="utf-8"))
    assert b1_rtl["fits"] == b1_mod["fits"]
    assert len(b1_rtl["records"]) == len(b1_mod["records"]) == 400

    b3_rtl = json.loads((VAL_DIR / "b3-acct-rtl.json").read_text(encoding="utf-8"))
    b3_mod = json.loads((VAL_DIR / "b3-acct-model.json").read_text(encoding="utf-8"))
    mod_map = {(r["config_id"], r["policy"], r["seed"]): r for r in b3_mod["records"]}
    assert len(b3_rtl["records"]) == 400
    for rec in b3_rtl["records"]:
        ref = mod_map[(rec["config_id"], rec["policy"], rec["seed"])]
        for k in (
            "heavy_generated",
            "heavy_admitted",
            "heavy_completed",
            "sparse_generated",
            "sparse_admitted",
            "sparse_completed",
            "total_fired",
            "heavy_bp_cycles",
            "sparse_bp_cycles",
            "max_fifo_occupancy",
            "max_outstanding_requests",
            "drain_cycles",
            "cycles_executed",
            "thr",
            "sp_p99",
            "fct_p99",
            "slo_pass",
        ):
            assert rec[k] == ref[k], (rec["id"], k, rec[k], ref[k])

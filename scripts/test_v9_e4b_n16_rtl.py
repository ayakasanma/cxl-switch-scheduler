#!/usr/bin/env python3
"""Offline unit tests for Track 2 E4b N=16 RTL configuration and parity helpers."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_v9_e4b_n16_rtl as e4b  # noqa: E402


def test_e4b_rtl_configs_and_strict_lint():
    assert e4b.E4B_POLICIES == ("Main", "RR10", "RR1", "CGOF (1:1)", "CGOF (2:1)")
    assert e4b.E4B_ALL_SEEDS == tuple(range(18501, 18521))

    main_cfg = e4b.rtl_config_for_policy("Main")
    assert main_cfg["top"] == "switch_top"
    assert main_cfg["params"] == {"N_SRC": 16, "POLICY": 2, "RR_QUANTUM": 10, "FAI_W": 5_000_000}

    rr1_cfg = e4b.rtl_config_for_policy("RR1")
    assert rr1_cfg["top"] == "switch_top"
    assert rr1_cfg["params"] == {"N_SRC": 16, "POLICY": 1, "RR_QUANTUM": 1, "FAI_W": 5_000_000}

    cgof2_cfg = e4b.rtl_config_for_policy("CGOF (2:1)")
    assert cgof2_cfg["top"] == "cgof_unit_top"
    assert cgof2_cfg["params"] == {
        "N_SRC": 16,
        "DEPTH": 16,
        "FAI_W": 5_000_000,
        "HIGH_WEIGHT": 2,
        "ELIGIBLE_RR": 0,
    }

    for policy in e4b.E4B_POLICIES:
        cmd = e4b.lint_cmd(e4b.rtl_config_for_policy(policy))
        assert "--lint-only" in cmd
        assert "-Wall" in cmd and "-Wpedantic" in cmd and "-Werror-IMPLICIT" in cmd
        assert not any(tok.startswith("-Wno-") for tok in cmd)


def test_e4b_job_selection_validation():
    pilot_jobs = e4b.select_jobs(seeds=e4b.E4B_PILOT_SEEDS)
    assert len(pilot_jobs) == 15
    assert all(j["drain_mode"] == "continued_p090" for j in pilot_jobs)

    full_jobs = e4b.select_jobs(seeds=e4b.E4B_ALL_SEEDS)
    assert len(full_jobs) == 300

    with pytest.raises(ValueError):
        e4b.select_jobs(seeds=[18501, 18501])
    with pytest.raises(ValueError):
        e4b.select_jobs(seeds=[18501], policies=["Unknown"])


def test_e4b_holdout_bit_exact_and_fail_closed(tmp_path: Path):
    holdout_path = e4b.DEFAULT_HOLDOUT
    payload = json.loads(holdout_path.read_text(encoding="utf-8"))
    ref_row = next(
        r
        for r in payload["e1a_rows"]
        if r["seed"] == 18501 and r["drain_mode"] == "continued_p090" and r["policy"] == "RR1"
    )
    assert e4b.compare_with_holdout(dict(ref_row), holdout_path) == "BIT_EXACT"

    bad = dict(ref_row)
    bad["heavy_done"] = ref_row["heavy_done"] + 1
    with pytest.raises(AssertionError, match="heavy_done"):
        e4b.compare_with_holdout(bad, holdout_path)

    custom_holdout = tmp_path / "holdout.json"
    custom_holdout.write_text(json.dumps({"e1a_rows": []}), encoding="utf-8")
    assert e4b.compare_with_holdout(dict(ref_row), custom_holdout) == "NO_REFERENCE_ROW"


def test_e4b_rejects_carriage_return_in_paths(tmp_path: Path):
    with pytest.raises(SystemExit) as exc_info:
        e4b.main(["--pilot", "--out-dir", "bad\rdir"])
    assert exc_info.value.code == 2
    with pytest.raises(SystemExit) as exc_info2:
        e4b.main(["--pilot", "--out-dir", str(tmp_path), "--build-root", "bad\rbuild"])
    assert exc_info2.value.code == 2

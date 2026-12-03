#!/usr/bin/env python3
"""Offline unit tests for Track 2 E3b Stage 2 E2a burst RTL runner and holdout checks."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_v9_e3b_stage2_burst_rtl as e3b  # noqa: E402
import run_v9_e4b_n16_rtl as e4b  # noqa: E402


def test_e3b_stage2_rtl_config_and_strict_lint():
    cfg = e3b.rtl_config()
    assert cfg["top"] == "cgof_unit_top"
    assert cfg["params"] == {
        "N_SRC": 4,
        "DEPTH": 16,
        "FAI_W": 5_000_000,
        "HIGH_WEIGHT": 2,
        "ELIGIBLE_RR": 1,
    }
    cmd = e4b.lint_cmd(cfg)
    assert "--lint-only" in cmd
    assert "-Wall" in cmd and "-Wpedantic" in cmd and "-Werror-IMPLICIT" in cmd
    assert not any(tok.startswith("-Wno-") for tok in cmd)


def test_e3b_stage2_job_selection_and_crlf_guard(tmp_path: Path):
    jobs = e3b.select_jobs()
    assert len(jobs) == 20
    assert [j["seed"] for j in jobs] == list(range(529, 549))
    assert all(j["arm"] == "independent_bursts" and j["policy"] == "CGOF_1_2_2_2_RR" for j in jobs)

    with pytest.raises(ValueError):
        e3b.select_jobs(seeds=[529, 529])

    with pytest.raises(SystemExit) as exc1:
        e3b.main(["--out-dir", "bad\rdir"])
    assert exc1.value.code == 2
    with pytest.raises(SystemExit) as exc2:
        e3b.main(["--out-dir", str(tmp_path), "--build-root", "bad\rbuild"])
    assert exc2.value.code == 2


def test_e3b_stage2_holdout_bit_exact_and_fail_closed(tmp_path: Path):
    holdout_path = e3b.DEFAULT_HOLDOUT
    payload = json.loads(holdout_path.read_text(encoding="utf-8"))
    ref_row = next(
        r
        for r in payload["rows"]
        if r["arm"] == "independent_bursts" and r["seed"] == 529 and r["policy"] == "CGOF_1_2_2_2_RR"
    )
    assert e3b.compare_with_holdout(dict(ref_row), holdout_path) == "BIT_EXACT"

    bad = dict(ref_row)
    bad["sparse_p99"] = ref_row["sparse_p99"] + 1
    with pytest.raises(AssertionError, match="sparse_p99"):
        e3b.compare_with_holdout(bad, holdout_path)

    empty_holdout = tmp_path / "empty.json"
    empty_holdout.write_text(json.dumps({"rows": []}), encoding="utf-8")
    assert e3b.compare_with_holdout(dict(ref_row), empty_holdout) == "NO_REFERENCE_ROW"

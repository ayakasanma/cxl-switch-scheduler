#!/usr/bin/env python3
"""Unit and provenance tests for V9 MODEL_ONLY controls (E1 and E2)."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_v9_model_controls as v9  # noqa: E402


def test_saturated_calibration_exact_one_seventh_two_seventh():
    sat = v9.run_e2_saturated_calibration(horizon=21_001)
    expected_policies = {
        "Class_6_1",
        "Class_12_2",
        "WRR_1_2_2_2",
        "IWRR_1_2_2_2",
        "CGOF_1_2_2_2_OF",
        "CGOF_1_2_2_2_RR",
        "CGOF_2_4_4_4_OF",
    }
    assert set(sat) == expected_policies
    for pol, info in sat.items():
        assert info["active_fires"] == [3000, 6000, 6000, 6000], (pol, info)
        assert info["total"] == 21_000


def test_class_twelve_two_and_scaled_credit_mechanics():
    m12 = v9.new_e2_model("Class_12_2")
    assert m12.quota("High") == 12 and m12.quota("Low") == 2
    assert m12.classes() == ("L", "H", "H", "H")
    # Drive 12 High fires + 2 Low fires under full backlog
    observed = []
    for k in range(30):
        view = m12.view(True)
        m12.commit(True, [True] * 4, [k * 4 + h for h in range(4)])
        if view.fire:
            observed.append(view.out_source)
    # Cycle 0 fills (no fire). Then 12 High fires (sources 1,2,3 round-robin by oldest) + 2 Low (0)
    assert len(observed) == 29
    assert observed[:12].count(0) == 0
    assert observed[12:14] == [0, 0]
    assert observed[14:26].count(0) == 0
    assert observed[26:28] == [0, 0]

    mc = v9.new_e2_model("CGOF_2_4_4_4_OF")
    mc.commit(True, [True] * 4, [0, 1, 2, 3])
    assert mc.choice().credits == (2, 4, 4, 4)


def test_e1_readiness_prefix_and_drain_sharing():
    seed = 18501
    forced = [
        v9.run_e1_job((seed, "per-host", "synchronized", "forced_ready", None, pol))
        for pol in v9.E1_POLICIES
    ]
    cont = [
        v9.run_e1_job((seed, "per-host", "synchronized", "continued_p090", None, pol))
        for pol in v9.E1_POLICIES
    ]
    v9.verify_e1_readiness_sharing(forced + cont)
    assert len({r["trace"] for r in forced + cont}) == 1
    assert any(b == 0 for r in cont for b in r["drain_ready_bytes"])
    assert all(all(b == 1 for b in r["drain_ready_bytes"]) for r in forced)

    # Check exact match on smoke seed against holdout-results.json
    pinned = json.loads(v9.HOLDOUT_PATH.read_bytes())
    ref_map = {
        r["policy"]: r
        for r in pinned["rows"]
        if (r["demand"], r["timing"], r["seed"]) == ("per-host", "synchronized", seed)
    }
    for row in forced:
        ref = ref_map[row["policy"]]
        for key in ("sparse_p99", "sparse_mean", "sparse_max", "heavy_max_gap", "heavy_done", "trace"):
            assert row[key] == ref[key]


@pytest.mark.parametrize("arm", ("independent_bursts", "synchronized_bursts", "independent_bursts_ready090"))
def test_e2_smoke_conservation_and_classes(arm):
    for pol in ("Main_10_10", "Class_6_1", "CGOF_1_2_2_2_OF"):
        res = v9.run_e2_job((arm, 529, pol))
        assert res["sparse_p99"] >= 1
        assert res["heavy_max_wall_gap"] >= 1
        assert res["generated"][1:] == [800, 800, 800]


def test_generated_manifest_consistency():
    manifest_path = v9.OUT_DIR / "manifest.json"
    if not manifest_path.exists():
        assert not list(v9.OUT_DIR.glob("*.json")) if v9.OUT_DIR.exists() else True
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["evidence_kind"] == "MODEL_ONLY"
    for rel_path, expected_sha in manifest["output_sha256"].items():
        path = v9.ROOT / rel_path
        assert path.exists(), f"missing artifact {rel_path}"
        assert v9.sha256_file(path) == expected_sha
    for rel_path, expected_sha in manifest["source_sha256"].items():
        path = v9.ROOT / rel_path
        if path.exists():
            assert v9.sha256_file(path) == expected_sha

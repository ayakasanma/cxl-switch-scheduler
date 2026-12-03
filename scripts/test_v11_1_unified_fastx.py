#!/usr/bin/env python3
"""Offline tests for comparable FastX unified switch_top bundle preparation and audited results."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tarfile
import tempfile

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import prepare_ppa_run as base  # noqa: E402
import prepare_v11_1_unified_fastx as ufx  # noqa: E402

RESULTS_JSON = ROOT / "artifacts/fastx/v11.1-unified-switch-results-20261129.json"


def test_rtl_seal_verification_passes() -> None:
    manifest, sources = ufx.verify_rtl_seal(ufx.DEFAULT_RTL_DIR)
    assert manifest["status"] == "PASS"
    assert len(sources) == 8
    assert sources[-2:] == ["rtl/experimental/cxl_cgof_sched.sv", "rtl/top/switch_top.sv"]


def test_variant_parameters_consistency() -> None:
    for n in (4, 8, 16):
        rr1 = ufx.variant_params("rr1", n)
        s2 = ufx.variant_params("stage2", n)
        assert rr1["top_module"] == s2["top_module"] == "switch_top"
        assert rr1["POLICY"] == 1 and rr1["RR_QUANTUM"] == 1
        assert s2["POLICY"] == 4 and s2["RR_QUANTUM"] == 10
        assert rr1["expected"]["descriptor_storage_bits"] == s2["expected"]["descriptor_storage_bits"]
        assert rr1["expected"]["min_register_bits"] == n * 16 * 105
        assert s2["expected"]["min_register_bits"] == n * 16 * 105
        assert rr1["expected"]["max_register_bits_exclusive"] == n * 16 * (105 + 32)
        assert s2["expected"]["max_register_bits_exclusive"] == n * 16 * (105 + 32)
        assert "cxl_cgof_sched" in rr1["expected"]["forbidden_modules"]
        assert "cxl_rr_sched" in s2["expected"]["forbidden_modules"]


def test_prepare_all_temp_dir_payloads_valid() -> None:
    with tempfile.TemporaryDirectory(prefix="cxl-v11-1-ufx-") as tmp:
        out = Path(tmp) / "prep"
        manifest = ufx.prepare_all(out_dir=out)
        assert manifest["status"] == "PREPARED_NOT_RUN"
        assert len(manifest["runs"]) == 6
        assert manifest["profile_canonical_sha256"] == base.ALG2_PROFILE_SHA256
        for entry in manifest["runs"]:
            p_raw = Path(entry["payload_tar"])
            tar_path = p_raw if p_raw.is_absolute() else (ROOT / p_raw)
            assert tar_path.is_file()
            assert hashlib.sha256(tar_path.read_bytes()).hexdigest() == entry["payload_tar_sha256"]
            with tarfile.open(tar_path, "r") as tf:
                names = set(tf.getnames())
                prefix = entry["run_name"]
                for req in ("run.sh", "run-formal.sh", "equiv.tcl", "run_config.tcl", "manifest.json", "SHA256SUMS"):
                    assert f"{prefix}/{req}" in names
                for rel in manifest["rtl_filelist_order"]:
                    assert f"{prefix}/{rel}" in names
                for fname in ("run.sh", "run-formal.sh", "equiv.tcl", "run_config.tcl"):
                    raw = tf.extractfile(f"{prefix}/{fname}").read()
                    assert b"\r" not in raw, (entry["run_name"], fname)
                equiv_text = tf.extractfile(f"{prefix}/equiv.tcl").read().decode("ascii")
                assert "$PARAM_POLICY" in equiv_text and "$PARAM_RR_QUANTUM" in equiv_text
                info_run = tf.getmember(f"{prefix}/run.sh")
                info_fm = tf.getmember(f"{prefix}/run-formal.sh")
                assert (info_run.mode & 0o111) == 0o111
                assert (info_fm.mode & 0o111) == 0o111


def test_fastx_audited_results_when_present() -> None:
    if not RESULTS_JSON.is_file():
        pytest.skip("FastX unified results not yet downloaded/audited")
    data = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    assert len(data["cases"]) == 6
    for variant in ("rr1", "stage2"):
        for n in (4, 8, 16):
            c = data["cases"][f"{variant}-n{n}"]
            assert c["state"] == "AUDITED"
            assert all(c["audit_gates"].values())
            assert c["area"]["macro_black_box_count"] == 0
            assert c["structure"]["syn"]["latch_count"] == 0
            assert c["timing"]["setup"]["tns_ns"] == 0.0
            assert c["timing"]["hold"]["tns_ns"] == 0.0
            assert c["timing"]["unconstrained_endpoints"] == 0
            assert c["formal"]["verdict"] == "SUCCEEDED"
            assert c["formal"]["verify_return"] == 1
            assert c["formal"]["unread_registers_not_compared"] == 0
            assert c["timestamp_storage"]["netlist_ts_mem_ff_instances"] == 0
            assert c["timestamp_storage"]["netlist_arrival_counter_ff_instances"] == 0
